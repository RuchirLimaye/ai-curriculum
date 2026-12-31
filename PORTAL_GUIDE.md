# AI Quest Web Portal — Complete Guide (Public Wiki & Personal Studio)

The AI Quest web portal (`web/src/index.html`, built into `web/dist/` by `web/build_data.py`) runs in **two modes** from the exact same frontend codebase:

1. **Public Wiki Mode** — Static, zero-backend site (Cloudflare Pages / GitHub Pages / `make serve-web`) with ephemeral in-browser Python (`Pyodide`) and `localStorage` persistence.
2. **Personal Studio Mode** — Local Dockerized FastAPI + SQLite app (`personal/`) with real Python/PyTorch/sklearn execution, `matplotlib` plot output, persistent run history, SM-2 spaced repetition, and a weekly Markdown learning journal.

---

## Feature Comparison

| Feature | Public Wiki Mode | Personal Studio Mode |
|---|---|---|
| **Hosting / Runtime** | Static files (`web/dist/`) | FastAPI + SQLite (`personal/app.py`) via Docker |
| **Python Sandbox** | In-browser **Pyodide** (NumPy + dynamic `loadPackagesFromImports`) | Local **Python 3.12** subprocess (PyTorch, scikit-learn, etc.) |
| **Matplotlib Plots** | Captured as inline PNGs in browser | Captured as inline PNGs via `MPLBACKEND=Agg` |
| **Progress & XP** | Browser `localStorage` (`quest_completed`) | Persisted in SQLite (`progress` table) |
| **SM-2 Flashcards** | Browser `localStorage` (`aiquest_sm2`) | Persisted in SQLite (`sm2_cards` keyed by `(lesson_id, card_idx)`) |
| **Code Run History** | Ephemeral (resets on refresh) | Saved in SQLite (`runs` table) with replay & clear |
| **Learning Journal** | Not available | Live editor + Markdown preview for `13-learning-management/journal/YYYY-WW.md` |
| **Reset Progress** | Clear browser storage | `↺` Reset button (`POST /api/reset`) clears DB & local state |

---

## 1. How to Run Public Wiki Mode

### Build & Serve Locally
```bash
python3 web/build_data.py
python3 -m http.server 8080 --directory web/dist
```
Or with `make`:
```bash
make web
make serve-web
```
Open `http://127.0.0.1:8080`.

### Deploy to Cloudflare Pages / Static Host
- **Build command:** `python3 web/build_data.py`
- **Output directory:** `web/dist`
- The build outputs:
  - `manifest.json` (~94 KB chapter/module index, arcade ladder, search snippets)
  - `cards.json` (all 690 flashcards for global `#/review`)
  - `modules/<chapter>/<module>.json` (lazy-loaded lesson markdown, auxiliary tabs, `scratch.py`, `cards.csv`)
  - `assets/<chapter>/<module>/*.png` (copied lesson figures)

---

## 2. How to Run Personal Studio Mode

1. Build the static frontend bundle first:
   ```bash
   python3 web/build_data.py
   ```
2. Start the Docker container from the repository root:
   ```bash
   docker compose -f personal/docker-compose.yml up --build
   ```
3. Open `http://127.0.0.1:8000` (bound to `127.0.0.1` only for security).

The frontend automatically detects Personal Studio via `GET /api/mode` (`{"mode": "personal"}`) and switches the header badge, sandbox runner, SM-2 persistence, and Journal button accordingly.

---

## 3. Portal Features & Shortcuts

### Navigation & Discovery
- **Hash Routing:** URLs like `#/lesson/03-classical-ml/02-regression` and `#/review` support browser Back/Forward, refresh, and bookmarking.
- **Resume Last Quest:** Home hero button jumps back to your last opened module.
- **Search & Filters:** Press `Cmd+K` / `Ctrl+K` to focus search (matches titles, chapters, and content snippets). Filter chapters by `All`, `⚡ Quests`, `🧪 Sandbox`, `🔁 Cards`, `Todo`, or `✓ Done`.
- **Expandable Chapters:** Click `Show all N modules ↓` on any chapter card to view all modules without truncation.
- **Lesson Workspace:**
  - **Left Sidebar:** Sticky chapter module list with completion checkmarks.
  - **Right Sidebar:** Sticky *On this page* Table of Contents (`h2`/`h3`).
  - **Module Tabs:** Switch between `📖 Lesson`, `Notes`, `Cheatsheet`, `Worksheet`, and `Solutions` when present.
  - **In-App Link Routing:** Relative `.md` links inside lessons resolve to in-app modules or tabs instead of 404s.

### SM-2 Spaced Repetition (`FlashcardDeck` & `#/review`)
- Click a card or press `Space` to flip; use `←` / `→` to step through cards.
- Rate recall with **1 (Again)**, **2 (Hard)**, **3 (Good)**, or **4 (Easy)** to compute the next due date (`interval`, `ease`, `next_due`).
- Click **🔁 Review (N)** in the header (`#/review`) to review all due cards across the curriculum.

### Interactive Code Sandbox
- Press `Tab` to indent (2 spaces) and `Ctrl+Enter` / `Cmd+Enter` to run code.
- Any `matplotlib.pyplot` figures created during execution are automatically rendered as PNGs below `stdout`.
- In Personal Studio, click any past run in **Saved Run History** to reload its code and output.

### Theme, Journal & Reset
- **Theme Toggle:** Click `☀️` / `🌙` in the header to switch between Light and Dark mode (also updates Mermaid diagrams).
- **Weekly Journal (Personal Studio):** Click `📓 Journal` to edit or preview weekly Markdown logs (`YYYY-WW`), switch between past weeks, and save directly to `13-learning-management/journal/`.
- **Reset (Personal Studio):** Click `↺` in the header to wipe SQLite progress, SM-2 schedules, and run history after confirmation.
