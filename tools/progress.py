"""Print current XP, level, and completed modules from 13-learning-management/progress.yaml."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
PROGRESS = ROOT / "13-learning-management" / "progress.yaml"

LEVELS = [
    (0, "Apprentice"),
    (300, "Practitioner"),
    (1000, "AI Engineer"),
    (2500, "MIT-Level Researcher"),
]


def main() -> None:
    if not PROGRESS.exists():
        print("No progress.yaml found.")
        return
    text = PROGRESS.read_text(encoding="utf-8")
    xp_match = re.search(r"^xp:\s*(\d+)", text, re.MULTILINE)
    xp = int(xp_match.group(1)) if xp_match else 0
    done = re.findall(r"status:\s*done", text)
    level = "Apprentice"
    for threshold, name in LEVELS:
        if xp >= threshold:
            level = name
    print(f"Level: {level} | XP: {xp} | Completed lessons: {len(done)}")


if __name__ == "__main__":
    main()
