#!/usr/bin/env python3
"""Install the skill and its slash commands into the Claude Code user directory.

Run from the extracted package:  python leis/scripts/instalar.py [--forcar]
"""

from __future__ import annotations

import argparse
import filecmp
import os
import shutil
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
IGNORED_PARTS = {"__pycache__"}


def plan(claude_home: Path) -> list[tuple[Path, Path]]:
    """List (source, destination) pairs for the skill files and the commands."""
    pairs = [
        (source, claude_home / "skills" / "leis" / source.relative_to(SKILL_ROOT))
        for source in sorted(SKILL_ROOT.rglob("*"))
        if source.is_file() and not IGNORED_PARTS & set(source.parts)
    ]
    commands = sorted((SKILL_ROOT / "assets" / "commands").glob("leis-*.md"))
    pairs += [(source, claude_home / "commands" / source.name) for source in commands]
    return pairs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Instala a skill Leis e os comandos /leis-*.")
    parser.add_argument("--forcar", action="store_true", help="sobrescreve arquivos diferentes")
    args = parser.parse_args(argv)
    claude_home = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")).expanduser()

    pending = [
        (source, target)
        for source, target in plan(claude_home)
        if not (target.exists() and (source.samefile(target) or filecmp.cmp(source, target, shallow=False)))
    ]
    conflicts = [target for _, target in pending if target.exists()]
    if conflicts and not args.forcar:
        print("Arquivos diferentes já existem. Nada foi alterado; use --forcar para sobrescrever:")
        print("\n".join(f"  {path}" for path in conflicts))
        return 1
    for source, target in pending:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    print(f"{len(pending)} arquivo(s) instalado(s) em {claude_home}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
