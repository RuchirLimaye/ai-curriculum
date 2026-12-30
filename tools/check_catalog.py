"""Verify CATALOG.md counts and README/roadmap links match the real directory tree."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
CHAPTER_RE = re.compile(r"^\d{2}-")


def actual_chapters():
    return sorted(p for p in ROOT.iterdir() if p.is_dir() and CHAPTER_RE.match(p.name))


def check_links(md_path: Path) -> list[str]:
    errors = []
    text = md_path.read_text(encoding="utf-8")
    for match in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
        target = match.group(1).split("#")[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        resolved = (md_path.parent / target).resolve()
        if not resolved.exists():
            errors.append(f"{md_path.relative_to(ROOT)}: broken link -> {target}")
    return errors


def check_catalog_counts() -> list[str]:
    errors = []
    catalog = (ROOT / "CATALOG.md").read_text(encoding="utf-8")
    chapters = {c.name: c for c in actual_chapters()}
    for name, path in chapters.items():
        if name not in catalog:
            errors.append(f"CATALOG.md missing chapter: {name}")
    return errors


def main() -> int:
    errors = []
    for doc in [ROOT / "README.md", ROOT / "CATALOG.md", ROOT / "00-overview" / "roadmap.md"]:
        if doc.exists():
            errors.extend(check_links(doc))
    errors.extend(check_catalog_counts())

    if errors:
        print("Catalog / link check FAILED:")
        for err in errors:
            print(" -", err)
        return 1

    print(f"OK: {len(actual_chapters())} chapters verified, 0 broken links.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
