# 03: The Next Plan (phased, with definitions of done)

**Assumption:** about 10 focused hours a week (for example, 1.5 h on weekdays plus a 3 h weekend session). Halve the durations if you're full-time; double them if you have 5 h/week.

The plan has **two interleaved streams**:
- 🛠️ **Build stream**: upgrading the curriculum itself (lessons, code, structure).
- 🎓 **Learn stream**: you working through the upgraded lessons.

They run together: **each lesson is upgraded just before you study it** ("just-in-time curriculum"). That keeps the work motivating, and every upgrade gets tested by a real learner straight away: you.

---

## Phase map

```mermaid
flowchart LR
    P0[Phase 0<br/>Housekeeping<br/>1 week] --> P1[Phase 1<br/>Pilot 3 Quest lessons<br/>2 weeks]
    P1 --> P2[Phase 2<br/>Math for AI<br/>8-10 weeks]
    P2 --> P3[Phase 3<br/>Classical ML<br/>10-12 weeks]
    P3 --> P4[Phase 4<br/>Deep Learning<br/>10-12 weeks]
    P4 --> P5[Phase 5<br/>NLP + GenModels + RL<br/>8-10 weeks]
    P5 --> P6[Phase 6<br/>LLMs, RAG, Agents<br/>8-10 weeks]
    P6 --> P7[Phase 7<br/>Vision + Busbar capstone<br/>6-8 weeks]
    P7 --> P8[Phase 8<br/>Production: P01-P11<br/>ongoing]
    N[newwww integration<br/>see 04] -. feeds .-> P0
    N -. feeds .-> P2
    N -. feeds .-> P3
    N -. feeds .-> P5
    N -. feeds .-> P6
    SQ[Side-quests<br/>SQL Server, C] -. anytime after P1 .-> P6
```

---

## Phase 0: Housekeeping (Week 1) 🧹

**Goal:** a trustworthy, runnable workspace. No new content yet.

| # | Task | Output |
|---|---|---|
| 0.1 | Move the 10 meta-reports into `_meta/` | Clean root |
| 0.2 | Rename `newwww/` → `_sources/`, kebab-case the subfolders, delete 6 duplicate `.bak` files (~138 MB) and the empty `Notes.docx` | Tidy raw material (see [04](04-newwww-integration-plan.md) step 1) |
| 0.3 | Convert *your own* `.docx` notes to Markdown with `pandoc` into `_sources/_converted/` | Searchable notes |
| 0.4 | Add `.gitignore`, delete `__pycache__` | Clean tree |
| 0.5 | Create `.venv` plus `requirements/core.txt` (numpy, pandas, matplotlib, scikit-learn, torch-cpu, jupyter, ipywidgets, pytest) | One environment |
| 0.6 | Root `Makefile`: `setup`, `test`, `progress` | One-command workflow |
| 0.7 | Fix README / roadmap / CATALOG / progress-tracker to match the tree | A map you can trust |
| 0.8 | Write `progress.yaml` (XP and levels) and the learning-journal folder | Visible progress |

**Done when:** `make setup && make test` prints a green table, and every link in the README resolves to an existing path.

---

## Phase 1: Pilot the Quest format on 3 lessons (Weeks 2–3) 🧪

Don't rewrite 100 lessons on a hypothesis. **Pilot 3**, study them yourself, then adjust the template.

| Pilot lesson | Why this one | Arcade project |
|---|---|---|
| `02-mathematics-for-ai/06-optimization` → **"Rolling down the hill"** (gradient descent) | Every later lesson depends on it | Hill-descent visualiser with a learning-rate slider |
| `03-classical-ml/02-regression` → **"The Taxi Tip Oracle"** (sample already in [05](05-playful-lesson-template-and-sample.md)) | Uses the taxi data from `newwww` | A2 |
| `04-deep-learning/01-neural-network-fundamentals` → **"Build a brain from Lego"** | First "wow, it learns" moment | A4 (MLP version) |

**Retrospective questions after the pilot (write the answers in your journal):**
1. Which section did I skip? Why? (It's either too long or not useful.)
2. Where did I get stuck for more than 20 minutes? (A missing prerequisite or step.)
3. Could I explain it to a 12-year-old *and* answer the interview question?
4. Time spent vs. the estimate?

**Done when:** all 3 lessons pass the Definition of Done (below), and the template has been revised based on the retrospective.

---

## Phase 2: Mathematics for AI (Weeks 4–13) 📐

Upgrade and study the 8 modules **in this order**, each anchored to a playful idea. Pull in `_sources/_converted/learnings/09-maths-and-stats.md` (your own notes) for the content.

| Order | Module | Quest title | Unplugged activity | Code toy | Arcade |
|---|---|---|---|---|---|
| 1 | 01 Linear algebra | "Arrows, Spreadsheets and Squishing Space" | Draw vectors on graph paper and apply a matrix by hand | Animate a 2×2 matrix transforming a smiley face | — |
| 2 | 02 Differential calculus | "How Steep Is This Hill?" | Estimate a slope with a ruler | Numerical derivative vs. exact, shrinking h | — |
| 3 | 03 Multivariable calculus | "The Hiker's Compass" (gradients) | Contour map of a hill: draw gradient arrows | 3-D surface + gradient field plot | — |
| 4 | 06 Optimization *(pilot)* | "Rolling Down the Hill" | Ball-on-paper GD, 3 steps | LR slider: converge, oscillate, explode | Hill visualiser |
| 5 | 04 Probability | "Dice, Doctors and Spam" | Dice experiments, a Bayes medical-test puzzle | Monte Carlo simulation | **A1** Guess-my-number bot |
| 6 | 05 Statistical inference | "Is This Coin Cheating?" | Flip 50 coins, compute the p-value by hand | Bootstrap CI animation | — |
| 7 | 07 Information theory | "20 Questions and Surprise" | Play 20 questions and count bits | Entropy of English letters | — |
| 8 | 08 Numerical computing | "When Computers Can't Count" | 0.1 + 0.2 ≠ 0.3, overflow by hand | Stable softmax / log-sum-exp | — |

**Done when:** all 8 modules pass the DoD, A1 is in your portfolio, and you can derive the gradient of MSE and of cross-entropy on paper.

---

## Phase 3: Classical ML (Weeks 14–25) 🤖

Pull in `_sources/_converted/learnings/01-machine-learning.md` and `Machine Learning.docx` (66 images, which you can reuse as visuals) and the "AI for Everyone" W2 slides (project workflow) as read-alongside.

| Order | Module | Quest title | Real data | Arcade |
|---|---|---|---|---|
| 1 | 01 ML fundamentals | "Teaching a Computer by Example" | Taxi | — |
| 2 | 02 Regression *(pilot)* | "The Taxi Tip Oracle" | Taxi | **A2** |
| 3 | 03 Classification + **new k-NN, Naive Bayes, SVM lessons** | "Penguin Detective" | Penguins | **A3** |
| 4 | 07 Model evaluation | "Is My Model Lying to Me?" | Penguins + imbalanced fraud toy | — |
| 5 | 08 Feature engineering | "Making Features That Talk" | Taxi (time, distance, zones) | — |
| 6 | 04 Trees + **XGBoost/LightGBM** | "20 Questions, Played by a Forest" | Taxi + Penguins | — |
| 7 | 09 Model selection | "The Hyperparameter Treasure Hunt" | Taxi | — |
| 8 | 05 Clustering | "Sorting Without Labels" | Taxi pickup zones | — |
| 9 | 06 Dimensionality reduction | "Squashing 100 Dimensions Into a Picture" | MNIST → PCA / t-SNE / UMAP | — |
| 10 | 10 Statistical learning | "Bias, Variance and the Goldilocks Model" | Synthetic | — |
| 11 | 11 Time series | "Predicting Tomorrow's Taxi Rush" | Taxi hourly counts | Existing anomaly mini-project |
| 12 | 12 Explainable AI | "Why Did You Say That, Model?" | Taxi model | Existing XAI mini-project |
| 13 | 13 Calibration | "How Sure Are You, Really?" | Penguins | Existing abstention mini-project |

**Done when:** all 13 modules pass the DoD, A2 and A3 are done, and you've written one "model card" for the Taxi model.

---

## Phase 4: Deep Learning (Weeks 26–37) 🧠

Pull in `learnings/02-deep-learning.md`, `learnings/06-llm-and-transformers.md` and `LLM Models.docx` (27 images).

| Order | Module | Quest title | Arcade |
|---|---|---|---|
| 1 | 01 NN fundamentals *(pilot)* | "Build a Brain From Lego" | — |
| 2 | 02 Backprop | "Blame Assignment: Who Made the Mistake?" (build micrograd) | — |
| 3 | 03 Optimization & training | "Training Day: Tricks of the Trade" | — |
| 4 | 08 PyTorch engineering | "From Lego to Factory" | **A4** draw-a-digit (MLP) |
| 5 | 04 CNNs | "Teaching Eyes to See Edges" | **A4** upgraded to a CNN |
| 6 | 05 Sequence models | "Memory Lane: RNNs and LSTMs" | char-RNN |
| 7 | 06 Attention | "Who Should I Listen To?" | Attention heat-map |
| 8 | 07 Transformers | "Build Your Own Tiny GPT" | **A5** Tiny Shakespeare GPT |
| 9 | 10 Model compression | "Shrink Ray" | Quantize A4 and measure |
| 10 | 09 Distributed training | "Many Hands Make Light Work" | Simulated data parallelism |

**Done when:** all 10 modules pass the DoD, A4 and A5 are done, and you can implement attention from memory.

---

## Phase 5: NLP, Generative Models, RL (Weeks 38–47) ✨

New and upgraded chapters, seeded from `newwww` (details in [04](04-newwww-integration-plan.md)):
- `18-nlp`: 6 lessons. Use `learnings/03-nlp.md`.
- `19-generative-models`: 5 lessons + **A6**. Use `learnings/05-generative-ai.md`.
- `17-specializations/01-reinforcement-learning`: upgraded to 6 lessons + **A7**. Use `learnings/07-reinforcement-learning.md`.

---

## Phase 6: LLMs, RAG, Agents (Weeks 48–57) 💬

- Enrich `06-genai-llm/01`, `04`, `06` and add `07-alignment-and-rlhf` from the *Generative AI with LLMs* course notes (`Notes.docx`, 7.9k words) and week 1–3 slides (read-alongside).
- Add `06-genai-llm/00-genai-for-everyone` (a gentle, non-technical opener from *GenAI for Everyone*).
- Arcade **A8** (Ask-my-database, which needs the SQL side-quest) and **A9** (Chat with my notes, using your `Learnings/` as the corpus).

---

## Phase 7: Vision + Capstone (Weeks 58–65) 👁️

- Fill the thin CV modules 02–07 and 09–12 using `learnings/04-computer-vision.md`.
- **A10: Busbar Counter**. Your own project, from `Learnings/Index.txt` ("Busbar counting (your project)"), done properly: problem statement → dataset → labelling → baseline → YOLO → counting logic → evaluation → deployment. It becomes the foundation for `P04` and `P10`.

---

## Phase 8: Production track (ongoing, from Phase 3 onward) 🏭

Run `P01`–`P11` **in parallel** with Phases 3–7 at about 2 h/week, each one hardening an Arcade toy:

| Arcade toy | Becomes |
|---|---|
| A2 Taxi Tip Oracle | P01 Dockerised ML API |
| A9 Chat with my notes | P02 Basic RAG → P03 Production RAG |
| A10 Busbar Counter | P04 Vision service → P10 capstone |
| A5 Tiny GPT + Phase 6 | P06 Fine-tune & serve |
| A8 Ask-my-database | P07 Agentic assistant (MCP) |

---

## Side-quests (optional, any time after Phase 1)

| Side-quest | Effort | Best time | Ends with |
|---|---|---|---|
| 🐍 Python Dojo (41 katas from `python-refresher`) | 2 weeks, 20 min/day | Phase 0–1, as warm-ups | Python fluency check |
| 🗄️ SQL Server Mastery (15 Pluralsight courses → 6 levels) | 6–8 weeks, 2 h/week | Alongside Phases 3–5 | A8 Ask-my-database |
| ⚙️ C for AI Engineers | 3–4 weeks | Before Phase 4 module 10 (compression) | A tiny tensor library in C, called from Python |

---

## Weekly rhythm (for 10 h/week)

| Day | Time | Quest section |
|---|---|---|
| Mon | 1.5 h | 🎯 Hook + 🧸 Toy + ✋ Unplugged |
| Tue | 1.5 h | 🔨 Build from scratch |
| Wed | 1.5 h | 🏭 Real tool, real data |
| Thu | 1.5 h | 💥 Break it + 📐 Math |
| Fri | 0.5 h | 🔁 Recall cards (all due decks) + journal |
| Sat | 3 h | 🏆 Boss fight / Arcade / Production project |
| Sun | 0.5 h | 🗣️ Explain-back recording + weekly review |

---

## Definition of Done for a lesson

A lesson is **done** only when all of these are true. This replaces file-count QA with learning-quality QA.

**Content**
- [ ] Hook is a real question or story (not a definition).
- [ ] At least 1 analogy a 12-year-old would get, plus at least 2 visuals (1 conceptual, 1 generated plot).
- [ ] An unplugged / by-hand step with real numbers.
- [ ] Math section with full derivation, stated assumptions and complexity.

**Code**
- [ ] Scratch implementation ≤ 60 lines with a gradient/finite-difference or property test.
- [ ] Real-tool implementation (sklearn / PyTorch) on a Dataset Universe dataset.
- [ ] A test that the scratch and library results agree.
- [ ] `make test` passes.

**Learning evidence**
- [ ] 3 "break it" experiments, each with a written *prediction* before running and an *explanation* after.
- [ ] Worksheet with ≥ 8 questions (recall, reason, predict, debug), solutions separate.
- [ ] 10 recall cards in `cards.csv`.
- [ ] Explain-back: kid version + interview version written in the journal.
- [ ] Boss fight passes its tests and rubric.
- [ ] Honest time estimate recorded (planned vs. actual).

---

## Milestones and rewards 🏅

| Milestone | Approx. week | Evidence | Reward (yours to pick) |
|---|---|---|---|
| "Map Maker": Phase 0 done | 1 | Green `make test` | |
| "Hill Roller": GD pilot | 3 | LR-slider notebook | |
| "Oracle": A2 shipped | 16 | Taxi model + leakage write-up | |
| "Brain Builder": A4 live | 30 | Draw-a-digit demo | |
| "Bard Maker": Tiny GPT | 37 | Generated text sample | |
| "Dream Weaver": VAE/GAN | 45 | Latent morph GIF | |
| "Librarian": Chat-with-notes | 55 | RAG over your own notes | |
| "Busbar Boss": Capstone | 65 | Deployed counter + report | |
