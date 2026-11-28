"""Offline tests: python -m unittest discover -s scripts"""

import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import leis

NORM = """---
titulo: "Lei nº 1 de 01/01/2020"
revogada: true
versao_texto: "original"
ementa: "Dispõe sobre proteção de dados."
---
# Lei nº 1

**Art. 1º** Primeiro artigo sobre eliminação de dados.

**Art. 2°** Segundo artigo, que altera outra lei:

“Art. 99. Texto citado.”

**Art. 55-A.** Artigo acrescido.

Art. 1.238. Artigo sem negrito.
"""


class ParsingTest(unittest.TestCase):
    def test_front_matter_is_split_from_body(self) -> None:
        metadata, body = leis.parse_front_matter(NORM.replace("\n", "\r\n"))
        self.assertEqual(metadata["titulo"], "Lei nº 1 de 01/01/2020")
        self.assertTrue(body.startswith("# Lei nº 1"))

    def test_text_without_header_is_all_body(self) -> None:
        self.assertEqual(leis.parse_front_matter("# CF"), ({}, "# CF"))

    def test_articles_ignore_quoted_amendments(self) -> None:
        articles = leis.split_articles(leis.parse_front_matter(NORM)[1])
        self.assertEqual([a.number for a in articles], ["1", "2", "55-A", "1238"])
        self.assertIn("Texto citado", articles[1].text)

    def test_article_key_accepts_common_spellings(self) -> None:
        for raw, expected in (("1º", "1"), ("7o", "7"), ("55-a", "55-A"), ("1.238", "1238")):
            self.assertEqual(leis.article_key(raw), expected)
        with self.assertRaises(leis.LeisError):
            leis.article_key("abc")

    def test_path_validation_blocks_traversal_and_urls(self) -> None:
        for bad in ("../x.md", "a/../../x.md", "https://evil/x.md", "a b.md", "x.md?y=1", ""):
            with self.assertRaises(leis.LeisError, msg=bad):
                leis.validate_path(bad)


class CorpusTest(unittest.TestCase):
    """Runs against a fake local clone, so no network is touched."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        folder = Path(directory.name) / "federal" / "leis-ordinarias" / "2020"
        folder.mkdir(parents=True)
        (folder / "lei-1-2020-01-01.md").write_text(NORM, encoding="utf-8")
        (folder / "lei-12-2020-01-02.md").write_text("só retificação", encoding="utf-8")
        patcher = mock.patch.dict(os.environ, {"LEIS_REPO_LOCAL": directory.name})
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_cli(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = leis.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_reference_resolves_exact_number_only(self) -> None:
        path = leis.Corpus().resolve("lei:1/2020")
        self.assertEqual(path, "federal/leis-ordinarias/2020/lei-1-2020-01-01.md")

    def test_article_command_warns_about_revoked_norm(self) -> None:
        code, out, _ = self.run_cli("artigo", "lei:1/2020", "55-a")
        self.assertEqual(code, 0)
        self.assertIn("REVOGADA", out)
        self.assertIn("Artigo acrescido", out)

    def test_missing_article_fails(self) -> None:
        code, _, err = self.run_cli("artigo", "lei:1/2020", "300")
        self.assertEqual(code, 1)
        self.assertIn("não localizado", err)

    def test_file_without_articles_is_flagged(self) -> None:
        _, out, _ = self.run_cli("obter", "lei:12/2020")
        self.assertIn("nenhum artigo", out)

    def test_search_is_accent_insensitive(self) -> None:
        code, out, _ = self.run_cli("buscar", "ELIMINACAO", "dados", "--lei", "lei:1/2020")
        self.assertEqual(code, 0)
        self.assertIn("art. 1 |", out)

    def test_search_reports_unreachable_norms(self) -> None:
        code, out, err = self.run_cli("buscar", "dados", "--lei", "lei:1/2020", "--lei", "lei:9/2020")
        self.assertEqual(code, 1)
        self.assertIn("1 norma(s) consultada(s)", out)
        self.assertIn("busca incompleta", err)


class CacheTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.target = Path(directory.name) / "x.md"
        self.target.write_text("cache", encoding="utf-8")
        os.utime(self.target, (0, 0))

    def offline(self, corpus: leis.Corpus) -> Path:
        with mock.patch.object(corpus, "_download", side_effect=TimeoutError("offline")):
            with contextlib.redirect_stderr(io.StringIO()):
                return corpus._cached(self.target, "https://example.invalid/x.md")

    def test_stale_copy_is_used_when_offline(self) -> None:
        self.assertEqual(self.offline(leis.Corpus()), self.target)

    def test_explicit_refresh_never_serves_stale_text(self) -> None:
        with self.assertRaises(leis.LeisError):
            self.offline(leis.Corpus(force_refresh=True))


if __name__ == "__main__":
    unittest.main()
