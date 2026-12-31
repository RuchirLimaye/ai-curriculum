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
AUX_TABS = [
    ("notes", "Notes", "notes.md"),
    ("cheatsheet", "Cheatsheet", "cheatsheet.md"),
    ("worksheet", "Worksheet", "worksheet.md"),
    ("solutions", "Solutions", "solutions.md"),
]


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


def make_snippet(md_text: str, max_len: int = 180) -> str:
    lines = []
    for line in md_text.splitlines():
        s = line.strip()
        if not s or s.startswith(("#", "```", "|", "---", "<!--", ">")):
            continue
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
        s = re.sub(r"[`*_]", "", s)
        lines.append(s)
        if sum(len(x) for x in lines) >= max_len:
            break
    joined = " ".join(lines)
    return (joined[:max_len] + "...") if len(joined) > max_len else joined


def rewrite_assets(md_text: str, rel_path: str, copied_names: list[str]) -> str:
    for name in copied_names:
        md_text = md_text.replace(f"assets/{name}", f"assets/{rel_path}/{name}")
    return md_text


def main() -> None:
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    (DIST_DIR / "assets").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "modules").mkdir(parents=True, exist_ok=True)

    chapters = []
    all_mods_full: list[dict] = []
    all_cards: list[dict] = []

    for ch_dir in sorted(p for p in REPO_ROOT.iterdir() if p.is_dir() and CHAPTER_RE.match(p.name)):
        m = CHAPTER_RE.match(ch_dir.name)
        ch_num, ch_slug = m.group(1), m.group(2)
        ch_title = extract_title(ch_dir / "README.md", ch_slug)

        manifest_modules = []
        subdirs = sorted(d for d in ch_dir.iterdir() if d.is_dir() and not d.name.startswith((".", "_")))

        for mod_dir in subdirs:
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

                assets = []
                copied_names = []
                assets_dir = t / "assets"
                if assets_dir.exists():
                    out_assets = DIST_DIR / "assets" / rel_path
                    out_assets.mkdir(parents=True, exist_ok=True)
                    for img in sorted(assets_dir.iterdir()):
                        if img.is_file() and img.suffix.lower() in {".png", ".jpg", ".jpeg", ".svg", ".webp"}:
                            shutil.copy2(img, out_assets / img.name)
                            copied_names.append(img.name)
                            assets.append(f"assets/{rel_path}/{img.name}")
                    md_text = rewrite_assets(md_text, rel_path, copied_names)

                tabs = []
                for tab_key, tab_label, tab_file in AUX_TABS:
                    aux_path = t / tab_file
                    if aux_path.exists():
                        aux_text = rewrite_assets(aux_path.read_text(encoding="utf-8"), rel_path, copied_names)
                        tabs.append({"key": tab_key, "label": tab_label, "file": tab_file, "markdown": aux_text})

                scratch_py = t / "src" / "scratch.py"
                scratch_code = scratch_py.read_text(encoding="utf-8") if scratch_py.exists() else ""
                colab_url = f"{COLAB_BASE}/{rel_path}/lab.ipynb" if (t / "lab.ipynb").exists() else ""
                cards = read_cards(t / "cards.csv")
                xp = 100 if lesson_md.exists() else 40

                for idx, c in enumerate(cards):
                    all_cards.append({"lessonId": rel_path, "lessonTitle": title, "cardIdx": idx, "q": c["q"], "a": c["a"]})

                mod_full = {
                    "id": rel_path,
                    "chapterId": ch_dir.name,
                    "chapterTitle": ch_title,
                    "slug": t.name,
                    "title": title,
                    "isQuest": lesson_md.exists(),
                    "markdown": md_text,
                    "tabs": tabs,
                    "assets": assets,
                    "cards": cards,
                    "scratchCode": scratch_code,
                    "colabUrl": colab_url,
                    "xp": xp,
                }
                all_mods_full.append(mod_full)
                manifest_modules.append({
                    "id": rel_path,
                    "chapterId": ch_dir.name,
                    "slug": t.name,
                    "title": title,
                    "isQuest": lesson_md.exists(),
                    "xp": xp,
                    "hasSandbox": bool(scratch_code),
                    "hasCards": len(cards) > 0,
                    "cardCount": len(cards),
                    "hasColab": bool(colab_url),
                    "tabKeys": [tb["key"] for tb in tabs],
                    "snippet": make_snippet(md_text),
                })

        # Also include root-level *.md files (e.g. roadmap.md, glossary.md, skill-map.md)
        for md_file in sorted(ch_dir.glob("*.md")):
            if md_file.name == "README.md":
                continue
            rel_path = md_file.relative_to(REPO_ROOT).as_posix()
            title = extract_title(md_file, md_file.stem)
            md_text = md_file.read_text(encoding="utf-8")
            mod_full = {
                "id": rel_path,
                "chapterId": ch_dir.name,
                "chapterTitle": ch_title,
                "slug": md_file.stem,
                "title": title,
                "isQuest": False,
                "markdown": md_text,
                "tabs": [],
                "assets": [],
                "cards": [],
                "scratchCode": "",
                "colabUrl": "",
                "xp": 25,
            }
            all_mods_full.append(mod_full)
            manifest_modules.append({
                "id": rel_path,
                "chapterId": ch_dir.name,
                "slug": md_file.stem,
                "title": title,
                "isQuest": False,
                "xp": 25,
                "hasSandbox": False,
                "hasCards": False,
                "cardCount": 0,
                "hasColab": False,
                "tabKeys": [],
                "snippet": make_snippet(md_text),
            })

        chapters.append({"id": ch_dir.name, "num": ch_num, "title": ch_title, "modules": manifest_modules})

    # Add prev/next navigation links and write per-module lazy JSON files
    for i, mod_full in enumerate(all_mods_full):
        prev_m = {"id": all_mods_full[i - 1]["id"], "title": all_mods_full[i - 1]["title"]} if i > 0 else None
        next_m = {"id": all_mods_full[i + 1]["id"], "title": all_mods_full[i + 1]["title"]} if i + 1 < len(all_mods_full) else None
        mod_full["prev"] = prev_m
        mod_full["next"] = next_m

        out_mod = DIST_DIR / "modules" / f"{mod_full['id']}.json"
        out_mod.parent.mkdir(parents=True, exist_ok=True)
        out_mod.write_text(json.dumps(mod_full), encoding="utf-8")

    arcade = [
        {"id": "A1", "title": "Bayesian Number Bot", "target": "02-mathematics-for-ai/04-probability-theory"},
        {"id": "A2", "title": "Taxi Tip Oracle", "target": "03-classical-ml/02-regression"},
        {"id": "A3", "title": "Penguin Detective", "target": "03-classical-ml/03-classification"},
        {"id": "A4", "title": "Digit Recognizer CNN", "target": "04-deep-learning/04-cnn-architectures"},
        {"id": "A5", "title": "Tiny Shakespeare GPT", "target": "04-deep-learning/07-transformers"},
        {"id": "A6", "title": "VAE Latent Walk", "target": "19-generative-models/03-variational-autoencoders"},
        {"id": "A7", "title": "CartPole DQN Agent", "target": "17-specializations/01-reinforcement-learning/05-dqn"},
        {"id": "A8", "title": "Ask My Database (SQL)", "target": "05-data-engineering/09-sql-server-mastery"},
        {"id": "A9", "title": "Chat With My Notes", "target": "18-nlp/03-contextual-embeddings"},
        {"id": "A10", "title": "Busbar Counter Capstone", "target": "08-computer-vision/13-capstone-busbar-counter"},
    ]

    manifest = {"chapters": chapters, "arcade": arcade, "totalLessons": len(all_mods_full), "totalCards": len(all_cards)}
    (DIST_DIR / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (DIST_DIR / "cards.json").write_text(json.dumps(all_cards), encoding="utf-8")
    shutil.copy2(SRC_HTML, DIST_DIR / "index.html")
    print(f"Built web/dist/: {len(chapters)} chapters, {len(all_mods_full)} modules, {len(all_cards)} flashcards.")


if __name__ == "__main__":
    main()