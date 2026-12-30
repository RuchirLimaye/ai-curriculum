# 02: Suggestions (what to change, and why)

Each suggestion is tagged with the problem it fixes from [01-critique.md](01-critique.md) (S1 to S10) and a priority:

- **P0**: do first; everything else depends on it.
- **P1**: the core of the improvement.
- **P2**: valuable polish.

---

## A. Teaching philosophy: "Kid-simple, MIT-deep"

The goal isn't to choose between a playful curriculum and a rigorous one. **The best teachers do both in the same lesson, in this order:**

```
 Curiosity ──► Intuition ──► Hands ──► Code ──► Real world ──► Failure ──► Math ──► Mastery
 (story)       (toy/analogy) (by hand) (scratch) (library+data) (break it)  (proof)   (project+recall)
```

Here's how each principle works in practice:

| Principle | What it means in practice | Evidence base |
|---|---|---|
| **Hook before formula** | Every lesson starts with a question the learner *wants* answered ("Can a computer guess your pizza delivery time?"). | Curiosity improves memory encoding (Gruber et al., 2014). |
| **Concrete → abstract** | Toy numbers and pictures first, symbols last. | "Concreteness fading" (Fyfe et al., 2014). |
| **Unplugged first** | Do one step of gradient descent with a pencil before running 10,000 with code. | CS Unplugged; Papert's constructionism. |
| **Build it, then use it** | Implement from scratch (≤ 60 lines), *then* use scikit-learn or PyTorch on real data and confirm you get the same answer. | Karpathy's "micrograd → PyTorch" path; fast.ai's top-down plus bottom-up approach. |
| **Break it on purpose** | Each lesson has 3+ experiments where you cause the failure (overfit, leak, diverge) and watch what happens. | Productive failure (Kapur, 2016). |
| **Predict, then run** | Before every code cell: "Write down what you think will happen." | Prediction error drives learning. |
| **Explain it back** | Teach the idea to a 12-year-old in 5 sentences, then to an interviewer with math. | Feynman technique; self-explanation effect. |
| **Retrieval, spaced** | 10 flashcards per lesson, reviewed on days +1, +3, +7, +21. | Testing effect (Roediger & Karpicke, 2006). |
| **Visible progress** | XP, levels, badges, a "trophy wall" of plots and projects. | Gamification works when it rewards *mastery*, not clicks. |

---

## B. P0: Clean up before building (fixes S6, S7, S8)

1. **Move meta-reports out of the root.** Create `_meta/` and move the 10 `*_REPORT.md` / `QA_*` / `CURRICULUM_*` files there. The root should only contain `README.md`, `CATALOG.md`, `CHANGELOG.md` and the chapter folders. A learner opening the folder should see *where to start*, not *how it was built*.
2. **Rewrite the navigation to match reality**, in one pass:
   - `README.md`: fix "nine modules", "02 to 08", "09-projects", and list all 18+ chapters.
   - `00-overview/roadmap.md`: rewrite with the real folder names, and **add the missing Math → Classical ML → Deep Learning phase**.
   - `CATALOG.md`: correct the module counts (classical-ml 13, deep-learning 10, learning-management 14).
   - `13-learning-management/progress-tracker.md`: regenerate it from the actual tree, one checkbox per lesson.
   - Add a tiny script `tools/check_catalog.py` that fails if CATALOG counts don't match the tree, so this can't silently rot again.
3. **Engineering hygiene:**
   - Add `.gitignore` with `__pycache__/`, `*.pyc`, `.venv/`, `.ipynb_checkpoints/`, `newwww/` (or `_sources/`), `*.bak`. Then delete existing `__pycache__` folders.
   - Create **one** environment: `python3 -m venv .venv && pip install -r requirements/core.txt` with `numpy pandas matplotlib scikit-learn torch jupyter pytest ipywidgets tqdm`.
   - Add a root `Makefile` with `make setup`, `make test` (runs every suite and prints a pass/fail table), `make lab LESSON=03-classical-ml/02-regression` (opens the lab notebook), and `make progress` (prints XP/levels from the tracker).
   - Optionally rename per-module `code/` → `src/` (or `lab/`) so it no longer shadows the stdlib `code` module. Do it in one scripted refactor and re-run tests.
   - Add real tests to the 3 empty suites, or delete the empty `tests/` folders.

---

## C. P1: Rebuild the AI core (fixes S1, S2, S3, S4, S9)

### C1. Adopt the Quest lesson format

The full template and a worked sample are in [05-playful-lesson-template-and-sample.md](05-playful-lesson-template-and-sample.md). Short version: every lesson has these 10 sections:

| # | Section | Purpose | Size guide |
|---|---|---|---|
| 1 | 🎯 **The Hook**: a mystery or challenge | Make you *want* the answer | 5–10 lines |
| 2 | 🧸 **Toy World**: analogy plus picture | Intuition a 12-year-old gets | 20–40 lines + 1–2 visuals |
| 3 | ✋ **Unplugged**: do it by hand | Feel the algorithm | 1 table, 1 worked step |
| 4 | 🔨 **Build it from scratch**: pure Python / NumPy | Understand every line | ≤ 60 lines, tested |
| 5 | 🏭 **Use the real tool on real data** | Bridge to the job | sklearn / PyTorch + a real dataset + a plot |
| 6 | 💥 **Break it**: 3 failure experiments | Build intuition from failure | Predict → run → explain |
| 7 | 📐 **The Math**: MIT-level derivation | Rigour, interview depth | Full derivation, assumptions, complexity |
| 8 | 🗣️ **Explain it back**: kid version + interview version | Feynman check | 2 prompts |
| 9 | 🏆 **Boss Fight**: mini-project | Apply under ambiguity | 2–6 h, starter + tests + rubric |
| 10 | 🔁 **Recall cards** | Long-term memory | 10 Q/A cards (Anki-ready) |

**Collapse the 11 placeholder files into this structure:** one `lesson.md` (or a `lesson.ipynb` companion), `src/`, `tests/`, `boss-fight/` and `cards.csv`. Fewer files that are each substantial beat 11 hollow ones. Keep `cheatsheet.md` only when it's at least a real one-page reference.

### C2. Two-track code in every lesson

- **Track A (scratch):** pure Python/NumPy, ≤ 60 lines, with a finite-difference gradient check (keep this excellent existing habit).
- **Track B (real tool):** the same idea in scikit-learn or PyTorch on a real dataset, with a **test asserting both tracks agree** (for example, your Ridge weights match `sklearn.linear_model.Ridge` to within 1e-4).

This single test is the most powerful bridge between understanding something and being able to use it.

### C3. A shared "Dataset Universe" (fewer datasets, reused often)

Learners build intuition faster when the *same* data comes back across lessons. Suggested universe, all small and free:

| Dataset | Used for | Source |
|---|---|---|
| **NYC Yellow Taxi 2017** (22,699 rows, **already in `newwww/`**) | EDA, regression (tip/fare), feature engineering, leakage traps, time features, anomaly detection | Already on disk |
| Penguins / Iris | Classification, k-NN, trees, clustering, PCA | `seaborn` / `sklearn` |
| MNIST / Fashion-MNIST | First neural network, CNNs, autoencoders, GAN/VAE | `torchvision` |
| Tiny Shakespeare / your own notes | char-RNN → tiny GPT, tokenization, embeddings | Text file |
| AdventureWorksDW (**already in `newwww/`**) | SQL, Text-to-SQL agent, BI features for ML | Already on disk |
| Your **Busbar images** (personal project in `Learnings/Index.txt`) | Detection and counting capstone | Your own data |
| GridWorld / CartPole | RL | Gymnasium |

### C4. Visuals are mandatory

Minimum **2 visuals per lesson**: one intuition picture (mermaid, ASCII or SVG) and one plot produced by code (loss curve, decision boundary, embedding scatter). Add an `assets/` folder per lesson. Suggested interactive extras: TensorFlow Playground (NN), "Seeing Theory" (probability), the "Transformer Explainer" (attention), and 3Blue1Brown videos (linear algebra and calculus).

### C5. Make assessment prove mastery

- A worksheet with **8–12 questions** across 4 types: recall (2), reason (3), predict-the-output (3), debug-this-code (2), plus 2 "trap" questions.
- **Explain-it-back** prompts (kid version + interview version).
- **10 recall cards** per lesson, exported to `cards.csv` (Anki import).
- A **rubric** per boss fight: correctness, experiments, write-up and code quality.

### C6. Fill the topic gaps (from the critique and your own `Learnings/Index.txt`)

New or upgraded content (detailed in [04-newwww-integration-plan.md](04-newwww-integration-plan.md)):
- **New chapter `18-nlp`**: text representation, tokenization/BPE, word2vec, sequence labelling (POS, NER), machine translation, BLEU/ROUGE/perplexity.
- **New chapter `19-generative-models`**: autoencoders → VAE → GAN → diffusion (DDPM) → text-to-image pipelines.
- **New chapter `20-ai-strategy-and-system-design`**: AI for Everyone (project selection, team, strategy, PACE workflow), ML system design interviews, latency/cost trade-offs, evaluation and A/B testing, responsible AI.
- **Upgrade `17-specializations/01-reinforcement-learning`** to a full mini-chapter (bandits → MDP → DP → Q-learning → DQN → policy gradients → PPO → RLHF), seeded by your 4,310-word RL notes.
- **Classical ML additions:** k-NN, SVM (margin and kernels), Naive Bayes and boosting libraries (XGBoost / LightGBM) as proper lessons, not mentions.
- **Optional side-quests:** SQL Server mastery and C for AI engineers.

---

## D. P1: Make the project ladder fun as well as professional (fixes S2, S4)

`P01`–`P11` are excellent *career* projects but very infrastructure-heavy, and they're specs only (0 code). Put an **"Arcade" ladder** of small, delightful AI projects in front of them, so every chapter ends with something you'd want to show a friend:

| Arcade # | Project | After chapter | Concepts | Wow moment |
|---|---|---|---|---|
| A1 | **"Guess my number" bot that learns** | 02 probability | Bayes updating | It "reads your mind" in ≤ 7 guesses |
| A2 | **Taxi Tip Oracle** | 03 regression | Linear/Ridge, features, leakage | Predicts your tip; you then *catch it cheating* via leakage |
| A3 | **Penguin Detective** | 03 classification/trees | k-NN, trees, confusion matrix | Draws its own decision boundary |
| A4 | **Draw-a-digit recogniser** | 04 NN/CNN | MLP → CNN in PyTorch | Draw with your mouse, it guesses |
| A5 | **Tiny Shakespeare GPT** | 04 transformers | Attention, sampling, temperature | It writes "Shakespeare" you trained |
| A6 | **Face-morph / digit-dream** | 19 generative | VAE latent walk, GAN | Smoothly morphs a 3 into an 8 |
| A7 | **Snake / CartPole agent** | 17 RL | Q-learning → DQN | Watch it go from flailing to mastering the game |
| A8 | **"Ask my database"** Text-to-SQL agent | 05 + 06 + SQL side-quest | LLM + schema + guardrails | Ask AdventureWorks questions in English |
| A9 | **Chat with my notes** | 07 RAG | Your `Learnings/` docs as the corpus | Answers *your own* questions from *your own* notes |
| A10 | **Busbar Counter** (capstone) | 08 CV | Detection + counting + deployment | Your real work problem, solved end-to-end |

After the Arcade, P01–P11 turn these toys into production systems (A2 → P01 API, A9 → P02/P03 RAG, A10 → P04/P10).

---

## E. P1: Honest pacing (fixes S10)

Assume **10 hours/week** (adjust proportionally):

| Block | Content | Realistic duration |
|---|---|---|
| Foundations refresh | Python warm-ups, NumPy/pandas, Git | 3–4 weeks |
| Math for AI | 8 modules, playful rebuild | 8–10 weeks |
| Classical ML | 13 modules + Arcade A2/A3 | 10–12 weeks |
| Deep Learning | 10 modules + A4/A5 | 10–12 weeks |
| NLP + Generative Models | New chapters + A6 | 6–8 weeks |
| GenAI / LLM / RAG | 06 + 07 + A8/A9 | 8–10 weeks |
| CV + capstone | 08 + A10 | 6–8 weeks |
| Production | 09/10/11 + P01–P11 | 12–16 weeks (alongside) |
| **Total** | | **≈ 12–18 months** |

That isn't slow. It's the pace at which knowledge **sticks**. You'll have a portfolio from month 3 onwards via the Arcade.

---

## F. P2: Polish

1. **Gamify the tracker.** XP per lesson (Hook 5, Scratch 20, Real-tool 20, Break-it 15, Boss 40), levels (Apprentice → Practitioner → Engineer → Researcher), and badges ("Gradient Whisperer", "Leak Hunter", "Attention Master"). Implement as a `progress.yaml` plus `make progress`.
2. **Learning journal.** Keep a `journal/YYYY-WW.md` with 3 lines a day: *learned / confused / next*. Review it weekly.
3. **Teach-back videos.** Record a 3-minute explanation per chapter. If you can't explain it simply, you don't know it yet.
4. **Interview mode.** For every lesson, add 3 "interviewer follow-up" questions to `13-learning-management/interview-prep.md`.
5. **Convert your `.docx` notes to Markdown** (pandoc) so they're searchable, linkable and diffable.
6. **Use Jupyter for labs and Markdown for lessons.** Notebooks are where the "play" happens: sliders (`ipywidgets`) for learning rate, λ, k, temperature.
7. **Quality gate.** A lesson isn't "done" until it passes the Definition of Done in [03-next-plan.md](03-next-plan.md#definition-of-done-for-a-lesson). Measure learning quality, not file counts.

---

## G. What NOT to do

- ❌ **Don't add more modules** until the existing core ones pass the Definition of Done. More breadth with no depth makes the problem worse.
- ❌ **Don't create more meta-reports.** One `CHANGELOG.md` is enough.
- ❌ **Don't copy course slides or PDFs into lessons.** Write original explanations and link to the source as "read-alongside". This is both legally correct and pedagogically better, because rewriting in your own words is itself learning.
- ❌ **Don't drop the from-scratch code** in favour of libraries only. Keep both tracks.
- ❌ **Don't over-gamify.** Points should reward *understanding demonstrated* (boss fights, explain-backs), not file opens.
