#!/usr/bin/env python3
"""On-demand access to the Brazilian legislation corpus (leoparreira21/ctresb-leis).

The corpus is ~4 GB, so nothing is cloned: each norm is downloaded when needed
and cached locally. Standard library only.

Environment:
    LEIS_CACHE       cache directory (default: ~/.cache/leis)
    LEIS_REPO_LOCAL  path to a local clone; when set, no network is used
    LEIS_REF         git ref to read from (default: HEAD)
    GITHUB_TOKEN     optional, raises the GitHub API rate limit for folder listings
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

REPO = "leoparreira21/ctresb-leis"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO}"
API_BASE = f"https://api.github.com/repos/{REPO}"
CATALOG_PATH = Path(__file__).resolve().parent.parent / "references" / "catalogo.json"

CACHE_TTL_SECONDS = 7 * 24 * 3600
MAX_BYTES = 20 * 1024 * 1024
MAX_SEARCH_FILES = 800
TIMEOUT_SECONDS = 60

# alias prefix -> (corpus folder, filename prefix)
FEDERAL_KINDS: dict[str, tuple[str, str]] = {
    "lei": ("federal/leis-ordinarias", "lei"),
    "lcp": ("federal/leis-complementares", "lcp"),
    "decreto": ("federal/decretos", "dec"),
    "del": ("federal/decretos-lei", "del"),
    "mpv": ("federal/medidas-provisorias", "mpv"),
}

REFERENCE_RE = re.compile(r"^(?P<kind>[a-z]+):(?P<number>\d[\d.]*)/(?P<year>\d{4})$")
SAFE_PATH_RE = re.compile(r"^[A-Za-z0-9_\-./]+$")
# Article headings of the norm itself. Quoted articles (amendments to other
# norms) start with a quotation mark and are deliberately not matched.
ARTICLE_RE = re.compile(
    r"^(?:\*\*|~~)*Art(?:igo|\.)?\s*(?P<number>\d+(?:\.\d{3})*)\s*(?:[º°]|o(?![a-z]))?"
    r"(?:\s*-\s*(?P<suffix>[A-Z]{1,2})(?![A-Za-z]))?",
    re.MULTILINE,
)


class LeisError(Exception):
    """Expected failure, reported to the user without a traceback."""


@dataclass(frozen=True)
class Norm:
    """A norm loaded from the corpus."""

    path: str
    metadata: dict[str, str]
    body: str
    local_file: Path

    @property
    def title(self) -> str:
        return self.metadata.get("titulo") or self.path

    @property
    def revoked(self) -> bool:
        return self.metadata.get("revogada", "").lower() == "true"


@dataclass(frozen=True)
class Article:
    number: str
    text: str


def normalize(text: str) -> str:
    """Lowercase and strip accents, for accent-insensitive matching."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).lower()


def validate_path(path: str) -> str:
    """Reject anything that could escape the cache directory or alter the URL."""
    path = path.strip().replace("\\", "/").strip("/")
    if not path or not SAFE_PATH_RE.match(path) or ".." in path.split("/"):
        raise LeisError(f"caminho inválido: {path!r}")
    return path


def parse_front_matter(text: str) -> tuple[dict[str, str], str]:
    """Split the flat YAML header used by the corpus from the body."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    metadata: dict[str, str] = {}
    for line in text[4:end].split("\n"):
        key, separator, value = line.partition(":")
        if separator and key.strip():
            metadata[key.strip()] = value.strip().strip('"')
    return metadata, text[end + 5 :]


def article_key(raw: str) -> str:
    """Canonical article number: '1º' -> '1', '55-a' -> '55-A', '1.238' -> '1238'."""
    match = re.match(r"^\s*(\d+(?:\.\d{3})*)\s*(?:[º°o])?\s*(?:-\s*([A-Za-z]{1,2}))?\s*$", raw)
    if not match:
        raise LeisError(f"número de artigo inválido: {raw!r}")
    number = match.group(1).replace(".", "")
    suffix = match.group(2)
    return f"{number}-{suffix.upper()}" if suffix else number


def split_articles(body: str) -> list[Article]:
    """Cut a norm body into articles. The same number may repeat (e.g. CF and ADCT)."""
    matches = list(ARTICLE_RE.finditer(body))
    articles: list[Article] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(body)
        number = match.group("number").replace(".", "")
        if match.group("suffix"):
            number = f"{number}-{match.group('suffix')}"
        articles.append(Article(number, body[match.start() : end].strip()))
    return articles


def load_catalog() -> list[dict[str, str]]:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["normas"]


class Corpus:
    """Reads files and folder listings from a local clone or from GitHub, with cache."""

    def __init__(self, force_refresh: bool = False) -> None:
        self.ref = os.environ.get("LEIS_REF", "HEAD")
        if not SAFE_PATH_RE.match(self.ref):
            raise LeisError("LEIS_REF inválida")
        local = os.environ.get("LEIS_REPO_LOCAL")
        self.local_repo = Path(local).expanduser().resolve() if local else None
        default_cache = Path.home() / ".cache" / "leis"
        self.cache = Path(os.environ.get("LEIS_CACHE", default_cache)).expanduser()
        self.force_refresh = force_refresh

    def _download(self, url: str, headers: dict[str, str] | None = None) -> bytes:
        request = urllib.request.Request(url, headers={"User-Agent": "leis-skill", **(headers or {})})
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise LeisError("arquivo excede o limite de tamanho")
        return data

    def _cached(self, target: Path, url: str, headers: dict[str, str] | None = None) -> Path:
        """Return the cached file, downloading it when missing or older than the TTL.

        An explicit refresh never falls back to the cache: the caller asked for
        current text and must know when it could not be obtained.
        """
        fresh = target.exists() and time.time() - target.stat().st_mtime < CACHE_TTL_SECONDS
        if fresh and not self.force_refresh:
            return target
        try:
            data = self._download(url, headers)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                raise LeisError(f"não encontrado no acervo: {url}") from error
            return self._stale(target, f"HTTP {error.code}")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            return self._stale(target, str(error))
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(f"{target.name}.{os.getpid()}.tmp")
        temporary.write_bytes(data)
        temporary.replace(target)
        return target

    def _stale(self, target: Path, reason: str) -> Path:
        if self.force_refresh or not target.exists():
            raise LeisError(f"falha ao baixar e sem cópia utilizável em cache: {reason}")
        age = int((time.time() - target.stat().st_mtime) / 86400)
        print(f"AVISO: usando cópia em cache com {age} dia(s); falha ao atualizar: {reason}", file=sys.stderr)
        return target

    def file(self, path: str) -> Path:
        path = validate_path(path)
        if self.local_repo:
            local = self.local_repo / path
            if not local.is_file():
                raise LeisError(f"não encontrado no clone local: {path}")
            return local
        url = f"{RAW_BASE}/{self.ref}/{urllib.parse.quote(path)}"
        return self._cached(self.cache / "files" / path, url)

    def listing(self, folder: str) -> list[tuple[str, bool]]:
        """Return (name, is_directory) pairs of a corpus folder."""
        folder = validate_path(folder)
        if self.local_repo:
            directory = self.local_repo / folder
            if not directory.is_dir():
                raise LeisError(f"pasta não encontrada no clone local: {folder}")
            return sorted((p.name, p.is_dir()) for p in directory.iterdir())
        headers = {"Accept": "application/vnd.github+json"}
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        url = f"{API_BASE}/git/trees/{self.ref}:{urllib.parse.quote(folder)}"
        data = json.loads(self._cached(self.cache / "trees" / f"{folder}.json", url, headers).read_text("utf-8"))
        if data.get("truncated"):
            print(f"AVISO: listagem de {folder} truncada pelo GitHub", file=sys.stderr)
        return [(item["path"], item["type"] == "tree") for item in data["tree"]]

    def resolve(self, reference: str) -> str:
        """Turn an alias, 'tipo:numero/ano' or corpus path into a corpus path."""
        reference = reference.strip()
        lowered = reference.lower()
        for entry in load_catalog():
            if entry["alias"] == lowered:
                return entry["caminho"]
        match = REFERENCE_RE.match(lowered)
        if match:
            kind = match.group("kind")
            if kind not in FEDERAL_KINDS:
                raise LeisError(f"tipo desconhecido: {kind}. Use: {', '.join(FEDERAL_KINDS)}")
            folder, prefix = FEDERAL_KINDS[kind]
            folder = f"{folder}/{match.group('year')}"
            number = match.group("number").replace(".", "")
            wanted = re.compile(rf"^{prefix}-{number}-\d{{4}}-\d{{2}}-\d{{2}}.*\.md$")
            found = [name for name, is_dir in self.listing(folder) if not is_dir and wanted.match(name)]
            if not found:
                raise LeisError(f"{reference} não encontrada em {folder}")
            if len(found) > 1:
                raise LeisError(f"referência ambígua, use o caminho: {', '.join(f'{folder}/{n}' for n in found)}")
            return f"{folder}/{found[0]}"
        if lowered.endswith(".md"):
            return validate_path(reference)
        raise LeisError(f"referência não reconhecida: {reference!r}. Use alias do catálogo, tipo:numero/ano ou caminho .md")

    def norm(self, reference: str) -> Norm:
        path = self.resolve(reference)
        local = self.file(path)
        metadata, body = parse_front_matter(local.read_text(encoding="utf-8", errors="replace"))
        return Norm(path, metadata, body, local)


def describe(norm: Norm) -> str:
    keys = ("situacao", "revogada", "versao_texto", "data", "fonte", "baixado_em")
    lines = [f"# {norm.title}", f"caminho: {norm.path}", f"arquivo_local: {norm.local_file}"]
    lines += [f"{key}: {norm.metadata[key]}" for key in keys if norm.metadata.get(key)]
    if norm.revoked:
        lines.append("ALERTA: o acervo marca esta norma como REVOGADA.")
    if not norm.metadata:
        lines.append("ALERTA: arquivo sem metadados de vigência. Confira a fonte oficial.")
    elif "compilad" not in normalize(norm.metadata.get("versao_texto", "")):
        lines.append("ALERTA: texto não compilado; pode não refletir alterações posteriores. Confira a fonte.")
    if not split_articles(norm.body):
        lines.append(
            "ALERTA: nenhum artigo no arquivo; o acervo pode ter só a retificação ou os vetos. "
            "Use a fonte oficial (Planalto)."
        )
    return "\n".join(lines)


def command_catalog(args: argparse.Namespace, corpus: Corpus) -> None:
    wanted = normalize(args.tema or "")
    for entry in load_catalog():
        if wanted in normalize(f"{entry['alias']} {entry['nome']} {entry['tema']}"):
            print(f"{entry['alias']:<14} {entry['nome']}  [{entry['tema']}]")


def command_get(args: argparse.Namespace, corpus: Corpus) -> None:
    for reference in args.referencias:
        print(describe(corpus.norm(reference)), end="\n\n")


def command_article(args: argparse.Namespace, corpus: Corpus) -> None:
    norm = corpus.norm(args.referencia)
    articles = split_articles(norm.body)
    print(describe(norm))
    missing = []
    for raw in args.artigos:
        key = article_key(raw)
        found = [article for article in articles if article.number == key]
        if not found:
            missing.append(raw)
        for article in found:
            print(f"\n--- art. {key} ---\n{article.text}")
    if missing:
        raise LeisError(f"artigo(s) não localizado(s): {', '.join(missing)}. Leia o arquivo_local diretamente.")


def command_list(args: argparse.Namespace, corpus: Corpus) -> None:
    wanted = normalize(args.filtro or "")
    entries = [(n, d) for n, d in corpus.listing(args.pasta) if wanted in normalize(n) and not n.startswith("_")]
    for name, is_dir in entries[: args.limite]:
        print(f"{name}/" if is_dir else name)
    if len(entries) > args.limite:
        print(f"... +{len(entries) - args.limite} itens (use --filtro ou --limite)")


def snippet(text: str, term: str, width: int = 260) -> str:
    flat = " ".join(text.split())
    position = max(normalize(flat).find(term), 0)
    start = max(position - width // 3, 0)
    return ("…" if start else "") + flat[start : start + width] + ("…" if start + width < len(flat) else "")


def command_search(args: argparse.Namespace, corpus: Corpus) -> None:
    """Search all terms inside a single article (or the header summary)."""
    terms = [normalize(term) for term in args.termos]
    if args.pasta:
        folder = validate_path(args.pasta)
        names = [n for n, is_dir in corpus.listing(folder) if not is_dir and n.endswith(".md")]
        if not names:
            raise LeisError(f"nenhuma norma .md diretamente em {folder}; use 'listar' e escolha uma subpasta")
        if len(names) > MAX_SEARCH_FILES:
            raise LeisError(f"{len(names)} arquivos em {folder}; o limite é {MAX_SEARCH_FILES}. Restrinja a pasta.")
        references = [f"{folder}/{name}" for name in names]
    else:
        references = args.lei or [entry["alias"] for entry in load_catalog()]

    def load(reference: str) -> Norm | str:
        try:
            return corpus.norm(reference)
        except LeisError as error:
            return f"{reference}: {error}"

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(load, references))

    norms = [result for result in results if isinstance(result, Norm)]
    failures = [result for result in results if isinstance(result, str)]
    hits = 0
    omitted = 0
    for norm in norms:
        units = split_articles(norm.body) or [Article("-", norm.body)]
        matched = [a for a in units if all(term in normalize(a.text) for term in terms)]
        ementa = norm.metadata.get("ementa", "")
        if not matched and all(term in normalize(ementa) for term in terms):
            matched = [Article("ementa", ementa)]
        shown = matched[: max(min(args.por_norma, args.limite - hits), 0)]
        omitted += len(matched) - len(shown)
        for article in shown:
            status = " [REVOGADA]" if norm.revoked else ""
            print(f"{norm.title}{status} | art. {article.number} | {norm.path}\n    {snippet(article.text, terms[0])}")
            hits += 1
    print(f"\n{hits} trecho(s) em {len(norms)} norma(s) consultada(s).")
    if omitted:
        print(f"{omitted} trecho(s) omitido(s) pelos limites; use --limite, --por-norma ou --lei.")
    for failure in failures:
        print(f"AVISO: não consultada: {failure}", file=sys.stderr)
    if failures:
        raise LeisError(f"busca incompleta: {len(failures)} norma(s) não consultada(s)")


def command_refresh(args: argparse.Namespace, corpus: Corpus) -> None:
    """Re-download cached and catalogued norms and report which texts changed."""
    corpus.force_refresh = True
    cached_root = corpus.cache / "files"
    paths = {entry["caminho"] for entry in load_catalog()}
    if cached_root.is_dir():
        paths |= {p.relative_to(cached_root).as_posix() for p in cached_root.rglob("*.md")}
    changed, failures = [], []
    for path in sorted(paths):
        target = cached_root / path
        before = parse_front_matter(target.read_text("utf-8", errors="replace"))[1] if target.exists() else None
        try:
            after = corpus.norm(path).body
        except LeisError as error:
            failures.append(f"{path}: {error}")
            continue
        if before is not None and before != after:
            changed.append(path)
    print(f"{len(paths) - len(failures)} norma(s) verificadas; {len(changed)} com texto alterado.")
    for path in changed:
        print(f"  alterada: {path}")
    for failure in failures:
        print(f"  falhou: {failure}", file=sys.stderr)
    if failures:
        raise LeisError("atualização incompleta")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="leis", description="Consulta à legislação brasileira.")
    parser.add_argument("--atualizar-cache", action="store_true", help="ignora o cache nesta execução")
    commands = parser.add_subparsers(dest="comando", required=True)

    catalog = commands.add_parser("catalogo", help="lista as normas do catálogo")
    catalog.add_argument("tema", nargs="?")
    catalog.set_defaults(handler=command_catalog)

    get = commands.add_parser("obter", help="baixa normas e mostra metadados")
    get.add_argument("referencias", nargs="+")
    get.set_defaults(handler=command_get)

    article = commands.add_parser("artigo", help="mostra artigos de uma norma")
    article.add_argument("referencia")
    article.add_argument("artigos", nargs="+")
    article.set_defaults(handler=command_article)

    listing = commands.add_parser("listar", help="lista uma pasta do acervo")
    listing.add_argument("pasta")
    listing.add_argument("--filtro")
    listing.add_argument("--limite", type=int, default=100)
    listing.set_defaults(handler=command_list)

    search = commands.add_parser("buscar", help="busca termos (todos no mesmo artigo)")
    search.add_argument("termos", nargs="+")
    scope = search.add_mutually_exclusive_group()
    scope.add_argument("--lei", action="append", help="restringe a uma norma (repetível)")
    scope.add_argument("--pasta", help="varre todos os arquivos de uma pasta do acervo")
    search.add_argument("--limite", type=int, default=30)
    search.add_argument("--por-norma", type=int, default=5)
    search.set_defaults(handler=command_search)

    refresh = commands.add_parser("atualizar", help="atualiza o cache e aponta textos alterados")
    refresh.set_defaults(handler=command_refresh)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    try:
        args.handler(args, Corpus(force_refresh=args.atualizar_cache))
    except LeisError as error:
        print(f"ERRO: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
