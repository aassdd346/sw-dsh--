#!/usr/bin/env python3
"""Build GitHub-release ZIP assets from the repository.

Outputs:
  dist/sw-rough-modeling-v<version>.zip        full repository snapshot
  dist/sw-rough-modeling-skill-v<version>.zip  SKILL.md-only install bundle
  dist/SHA256SUMS.txt
"""

from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"
DIST = ROOT / "dist"
EXCLUDED_PARTS = {".git", "dist", "__pycache__", ".pytest_cache", ".venv", "node_modules"}


def add_file(zf: zipfile.ZipFile, path: Path, arcname: Path) -> None:
    zf.write(path, arcname.as_posix(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def build() -> list[Path]:
    DIST.mkdir(exist_ok=True)
    full = DIST / f"sw-rough-modeling-v{VERSION}.zip"
    skill = DIST / f"sw-rough-modeling-skill-v{VERSION}.zip"

    files = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if any(part in EXCLUDED_PARTS for part in rel.parts):
            continue
        files.append(rel)

    skill_md = ROOT / "SKILL.md"
    if not skill_md.is_file():
        raise FileNotFoundError("SKILL.md is missing")
    if "SKILL.md" not in {p.as_posix() for p in files}:
        raise FileNotFoundError("SKILL.md is not part of the full snapshot")

    with zipfile.ZipFile(full, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel in sorted(files):
            add_file(zf, ROOT / rel, Path("sw-rough-modeling") / rel)

    with zipfile.ZipFile(skill, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        add_file(zf, skill_md, Path("sw-rough-modeling") / "SKILL.md")

    lines = []
    for path in (full, skill):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  {path.name}")
    checksums = DIST / "SHA256SUMS.txt"
    checksums.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return [full, skill, checksums]


if __name__ == "__main__":
    try:
        outputs = build()
    except Exception as exc:  # noqa: BLE001 - CLI boundary
        print(f"Packaging failed: {exc}", file=sys.stderr)
        sys.exit(1)
    for output in outputs:
        print(f"{output} ({output.stat().st_size} bytes)")
