"""Stage a clean, read-only copy of the curriculum into website/docs/ without altering any source files."""
import csv
import re
import shutil
from pathlib import Path

WEBSITE_DIR = Path(__file__).resolve().parent
REPO_ROOT = WEBSITE_DIR.parent
DOCS_OUT = WEBSITE_DIR / "docs"
COLAB_BASE = "https://colab.research.google.com/github/RuchirLimaye/ai-curriculum/blob/main"
CHAPTER_RE = re.compile(r"^\d{2}-")


def render_cards_html(cards_csv: Path) -> str:
    rows = []
    with cards_csv.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, 1):
            q = (row.get("question") or "").strip()
            a = (row.get("answer") or "").strip()
            if q and a:
                rows.append(
                    f"<details><summary><strong>Card {idx}:</strong> {q}</summary>\n\n{a}\n\n</details>"
                )
    return "\n\n".join(rows)


def main() -> None:
    if DOCS_OUT.exists():
        shutil.rmtree(DOCS_OUT)
    DOCS_OUT.mkdir(parents=True)

    # Copy KaTeX helper JS
    js_dst = DOCS_OUT / "javascripts"
    js_dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(WEBSITE_DIR / "javascripts" / "katex.js", js_dst / "katex.js")

    # Root landing page & catalog
    shutil.copy2(REPO_ROOT / "README.md", DOCS_OUT / "index.md")
    shutil.copy2(REPO_ROOT / "CATALOG.md", DOCS_OUT / "CATALOG.md")

    # Stage only 00-..20- chapters (never _sources, _meta, _professor-review, .venv)
    copied_md = 0
    copied_png = 0
    for ch in sorted(p for p in REPO_ROOT.iterdir() if p.is_dir() and CHAPTER_RE.match(p.name)):
        for src in ch.rglob("*"):
            if not src.is_file():
                continue
            rel = src.relative_to(REPO_ROOT)
            if any(part.startswith((".", "_")) for part in rel.parts):
                continue
            if src.suffix == ".md":
                dst = DOCS_OUT / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                text = src.read_text(encoding="utf-8")

                # Add Colab link + interactive flashcards on staged lesson.md copies only
                if src.name == "lesson.md":
                    mod_dir = src.parent
                    extras = ["\n\n---\n\n## Interactive Extras\n"]
                    if (mod_dir / "lab.ipynb").exists():
                        nb_rel = (mod_dir / "lab.ipynb").relative_to(REPO_ROOT).as_posix()
                        extras.append(
                            f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]({COLAB_BASE}/{nb_rel})\n"
                        )
                    if (mod_dir / "cards.csv").exists():
                        extras.append("### Flip Cards\n\n" + render_cards_html(mod_dir / "cards.csv"))
                    text += "\n".join(extras) + "\n"

                dst.write_text(text, encoding="utf-8")
                copied_md += 1
            elif src.suffix == ".png" and "assets" in rel.parts:
                dst = DOCS_OUT / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                copied_png += 1

    print(f"Staged {copied_md} markdown files and {copied_png} PNG plots into {DOCS_OUT}")


if __name__ == "__main__":
    main()
