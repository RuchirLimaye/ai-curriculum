"""Build web/dist/ from the curriculum without modifying any source files."""
import csv
import json
import re
import shutil
from pathlib import Path

WEB_DIR = Path(__file__).resolve().parent
REPO_ROOT = WEB_DIR.parent
DIST_DIR = WEB_DIR / "dist"
SRC_HTML = WEB_DIR / "src" / "index.html"
COLAB_BASE = "https://colab.research.google.com/github/RuchirLimaye/ai-curriculum/blob/main"
CHAPTER_RE = re.compile(r"^(\d{2})-(.+)$")


def read_cards(csv_path: Path) -> list[dict]:
    if not csv_path.exists():
        return []
    cards = []
    with csv_path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            q = (row.get("question") or "").strip()
            a = (row.get("answer") or "").strip()
            if q and a:
                cards.append({"q": q, "a": a})
    return cards


def extract_title(md_path: Path, fallback: str) -> str:
    if md_path.exists():
        for line in md_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    return fallback.replace("-", " ").title()


def main() -> None:
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    (DIST_DIR / "assets").mkdir(parents=True, exist_ok=True)

    chapters = []
    total_lessons = 0

    for ch_dir in sorted(p for p in REPO_ROOT.iterdir() if p.is_dir() and CHAPTER_RE.match(p.name)):
        m = CHAPTER_RE.match(ch_dir.name)
        ch_num, ch_slug = m.group(1), m.group(2)
        ch_title = extract_title(ch_dir / "README.md", ch_slug)

        modules = []
        # Find subfolders with lesson.md or README.md
        subdirs = sorted(d for d in ch_dir.iterdir() if d.is_dir() and not d.name.startswith((".", "_")))
        for mod_dir in subdirs:
            # Handle nested quests like 17-specializations/01-reinforcement-learning/01-bandits
            nested = sorted(
                d for d in mod_dir.iterdir()
                if d.is_dir() and not d.name.startswith((".", "_")) and (d / "lesson.md").exists()
            )
            targets = nested if nested else [mod_dir]
            for t in targets:
                lesson_md = t / "lesson.md"
                readme_md = t / "README.md"
                primary = lesson_md if lesson_md.exists() else readme_md
                if not primary.exists():
                    continue
                rel_path = t.relative_to(REPO_ROOT).as_posix()
                title = extract_title(primary, t.name)
                md_text = primary.read_text(encoding="utf-8")

                # Copy PNG assets and rewrite relative asset links to /assets/<mod_slug>/
                assets = []
                assets_dir = t / "assets"
                if assets_dir.exists():
                    out_assets = DIST_DIR / "assets" / rel_path
                    out_assets.mkdir(parents=True, exist_ok=True)
                    for png in sorted(assets_dir.glob("*.png")):
                        shutil.copy2(png, out_assets / png.name)
                        web_img = f"assets/{rel_path}/{png.name}"
                        assets.append(web_img)
                        md_text = md_text.replace(f"assets/{png.name}", web_img)

                scratch_py = t / "src" / "scratch.py"
                scratch_code = scratch_py.read_text(encoding="utf-8") if scratch_py.exists() else ""
                colab_url = f"{COLAB_BASE}/{rel_path}/lab.ipynb" if (t / "lab.ipynb").exists() else ""
                cards = read_cards(t / "cards.csv")

                modules.append({
                    "id": rel_path,
                    "slug": t.name,
                    "title": title,
                    "isQuest": lesson_md.exists(),
                    "markdown": md_text,
                    "assets": assets,
                    "cards": cards,
                    "scratchCode": scratch_code,
                    "colabUrl": colab_url,
                    "xp": 100 if lesson_md.exists() else 40,
                })
                total_lessons += 1

        # Also include top-level markdown guides for 00-overview, 13-learning-management, 14-reference
        if not modules:
            for md_file in sorted(ch_dir.glob("*.md")):
                if md_file.name == "README.md":
                    continue
                rel_path = md_file.relative_to(REPO_ROOT).as_posix()
                modules.append({
                    "id": rel_path,
                    "slug": md_file.stem,
                    "title": extract_title(md_file, md_file.stem),
                    "isQuest": False,
                    "markdown": md_file.read_text(encoding="utf-8"),
                    "assets": [],
                    "cards": [],
                    "scratchCode": "",
                    "colabUrl": "",
                    "xp": 25,
                })
                total_lessons += 1

        chapters.append({
            "id": ch_dir.name,
            "num": ch_num,
            "title": ch_title,
            "modules": modules,
        })

    arcade = [
        {"id": "A1", "title": "Bayesian Number Bot", "chapter": "02-mathematics-for-ai", "target": "02-mathematics-for-ai/04-probability-theory"},
        {"id": "A2", "title": "Taxi Tip Oracle", "chapter": "03-classical-ml", "target": "03-classical-ml/02-regression"},
        {"id": "A3", "title": "Penguin Detective", "chapter": "03-classical-ml", "target": "03-classical-ml/03-classification"},
        {"id": "A4", "title": "Digit Recognizer CNN", "chapter": "04-deep-learning", "target": "04-deep-learning/04-cnn-architectures"},
        {"id": "A5", "title": "Tiny Shakespeare GPT", "chapter": "04-deep-learning", "target": "04-deep-learning/07-transformers"},
        {"id": "A6", "title": "VAE Latent Walk", "chapter": "19-generative-models", "target": "19-generative-models/03-variational-autoencoders"},
        {"id": "A7", "title": "CartPole DQN Agent", "chapter": "17-specializations", "target": "17-specializations/01-reinforcement-learning/05-dqn"},
        {"id": "A8", "title": "Ask My Database (SQL)", "chapter": "05-data-engineering", "target": "05-data-engineering/09-sql-server-mastery"},
        {"id": "A9", "title": "Chat With My Notes", "chapter": "18-nlp", "target": "18-nlp/03-contextual-embeddings"},
        {"id": "A10", "title": "Busbar Counter Capstone", "chapter": "08-computer-vision", "target": "08-computer-vision/13-capstone-busbar-counter"},
    ]

    payload = {"chapters": chapters, "arcade": arcade, "totalLessons": total_lessons}
    (DIST_DIR / "data.json").write_text(json.dumps(payload), encoding="utf-8")
    shutil.copy2(SRC_HTML, DIST_DIR / "index.html")
    print(f"Built web/dist/: {len(chapters)} chapters, {total_lessons} lessons/modules.")


if __name__ == "__main__":
    main()
