#!/usr/bin/env python3
"""Package the design-focused Agent Skill for Claude.ai as a deterministic, docs-only ZIP.

The archive contains kattour-guardian/SKILL.md and its locally linked reference
Markdown files. No executables, hidden files or repository-specific runtime are
included. A matching folder can be copied into Claude Code's skill directory.
"""
from __future__ import annotations

import argparse
import re
import stat
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "kattour-guardian"
LINKS = re.compile(r"\]\((references/[^)#\s]+)(?:#[^)]*)?\)")
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ZIP_MAX_UNCOMPRESSED = 200_000
FIXED_ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def inspect_skill(skill_dir: Path = SKILL_DIR) -> list[Path]:
    """Return validated relative Markdown sources. Fail closed on unsafe refs."""
    skill_dir = skill_dir.resolve(strict=True)
    main = skill_dir / "SKILL.md"
    if main.is_symlink() or not main.is_file():
        raise ValueError("SKILL.md must be a regular file")
    body = main.read_text(encoding="utf-8")
    if not body.startswith("---\n") or "\n---\n" not in body:
        raise ValueError("SKILL.md requires YAML frontmatter")
    front, instructions = body.split("\n---\n", 1)
    metadata = {}
    for line in front.splitlines()[1:]:
        if line and not line[0].isspace() and ":" in line:
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip().strip("\"'")
    name = metadata.get("name", "")
    if name != skill_dir.name or not NAME.fullmatch(name):
        raise ValueError("Skill name must match its directory")
    description = metadata.get("description", "")
    if not 1 <= len(description) <= 200 or "use when" not in description.lower():
        raise ValueError("Claude description must be 1–200 characters and explain when to use the skill")
    if not instructions.strip():
        raise ValueError("SKILL.md instructions are empty")
    sources = [main]
    for rel in sorted(set(LINKS.findall(instructions))):
        if not rel.endswith(".md"):
            raise ValueError("Only reference Markdown files may be packaged")
        candidate = skill_dir / rel
        if candidate.is_symlink() or candidate.resolve() != candidate.absolute():
            raise ValueError("Symlink or unsafe reference detected")
        if not candidate.is_file() or not candidate.resolve().is_relative_to(skill_dir):
            raise ValueError("Missing or escaping reference: " + rel)
        sources.append(candidate)
    if len(sources) < 3:
        raise ValueError("Design references are missing")
    total = sum(path.stat().st_size for path in sources)
    if total > ZIP_MAX_UNCOMPRESSED:
        raise ValueError("Skill archive exceeds the safe uncompressed size limit")
    return sources


def build(out: Path, skill_dir: Path = SKILL_DIR) -> Path:
    sources = inspect_skill(skill_dir)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(sources, key=lambda p: p.relative_to(skill_dir).as_posix()):
            internal = Path("kattour-guardian") / path.relative_to(skill_dir)
            info = zipfile.ZipInfo(internal.as_posix(), date_time=FIXED_ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist" / "Kattour-Guardian-Design-Claude.zip")
    args = parser.parse_args(argv)
    try:
        out = build(args.out)
    except (ValueError, OSError, UnicodeError) as exc:
        print("Claude package failed: " + str(exc), file=sys.stderr)
        return 2
    print(f"Created {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
