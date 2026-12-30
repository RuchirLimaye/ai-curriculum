# 04: Integrating `newwww/` into the curriculum

`newwww/` holds 354 files (~660 MB): 8 collections of very different kinds. **Dumping it into the chapters would make the curriculum worse.** This plan sorts each item by *who wrote it* and *what job it can do in the curriculum*, then gives a step-by-step procedure.

---

## 1. Inventory: what's actually in `newwww/`

| Collection | Contents | Size | Author / origin | Quality for us |
|---|---|---|---|---|
| `Learnings/` | 11 chapter notes `00`–`10` (2,000–6,350 words each), `Index.txt` (16-chapter plan), `Machine Learning.docx` (66 images), `LLM Models.docx` (27 images) | 25 MB | **You** (own notes) | ⭐⭐⭐⭐⭐ Richer than the curriculum's ML/DL/RL notes. Has worked micro-examples. |
| `Generative AI with LLM/` | Week 1–3 slides (158 + 114 + 153 pages) + `Notes.docx` (7,915 words) | 9.8 MB | DeepLearning.AI × AWS course; **notes are yours** | ⭐⭐⭐⭐ Lifecycle, pre-training, scaling laws, PEFT/LoRA, RLHF/PPO, ReAct, eval |
| `AI for everyone/` | Week 1–4 slides + *AI Transformation Playbook* | 4.2 MB | DeepLearning.AI (Andrew Ng) | ⭐⭐⭐⭐ Non-technical: what AI can and can't do, project workflow, strategy, ethics |
| `GenAI for everyone/` | Week 1–3 slides | 4.9 MB | DeepLearning.AI | ⭐⭐⭐ Gentle GenAI intro, project lifecycle, RAG vs. fine-tuning decisions, jobs/tasks analysis |
| `Getting Started with Python/` | 7 reference guides, glossary (7,784 words), PACE strategy doc, exec-summary template, **2017 Yellow Taxi CSV (22,699 rows)**, empty `Notes.docx` | 31 MB | Google Advanced Data Analytics certificate | ⭐⭐⭐ The taxi dataset is very useful. The PACE framework is a good project workflow. |
| `python-refresher-master/` | 41 tiny numbered Python lessons (variables → decorators → dataclasses → mutability) | 0.4 MB | Teclado (Jose Salvatierra) public repo | ⭐⭐⭐ Good for warm-up katas |
| `SQL/` | 15 course folders: ~56 slide PDFs, 173 `.sql` demos, `Notes_labs.docx` (6,006 words, **yours**), AdventureWorksDW `.bak` (**×7 identical copies**), contacts DB | 582 MB | Pluralsight SQL Server courses + your lab notes | ⭐⭐⭐⭐ Beginner → T-SQL programmability → optimization → security |
| `C/` | *The Ultimate C Handbook* (60 pp) + CheatSheet (10 pp) | 3.5 MB | CodeWithHarry | ⭐⭐ Optional side-quest |

### Ownership rule (important)

| Category | Items | How we use it |
|---|---|---|
| **🟢 Your own notes** | `Learnings/*`, `Generative AI with LLM/Notes.docx`, `SQL/Notes_labs.docx` | You can **merge, rewrite and restructure freely** into lessons. |
| **🟡 Third-party course material** | DeepLearning.AI slides, Pluralsight slides/demos, Google guides, CodeWithHarry PDFs, Teclado repo | **Read-alongside references only.** Lessons are *original rewrites* that link to them ("📚 Read alongside: *AI for Everyone*, Week 2, 'Workflow of an ML project'"). Don't copy slides or text verbatim. Keep these files private: git-ignore them, and never push them to a public repo. |
| **🔵 Data** | Taxi CSV, AdventureWorksDW, contacts DB | Use as datasets. Note the licence and source in `datasets/README.md`. |

---

## 2. Gap analysis: what `newwww/` adds that the curriculum lacks

| Gap in curriculum (from [01-critique.md](01-critique.md)) | Filled by |
|---|---|
| No NLP chapter | `Learnings/03_NLP.docx` (tokenization, BPE, embeddings, sequence tasks, BLEU/ROUGE/perplexity) |
| No generative-models chapter | `Learnings/05_Generative_AI.docx` (likelihood vs. implicit, GAN variants, DDPM, Stable Diffusion, multimodal) |
| RL is a 34-line stub | `Learnings/07_Reinforcement_Learning.docx` (4,310 words: MDP, Bellman, Grid World, Q-learning, policy gradients) |
| No AI strategy / "what AI can do" / ethics | *AI for Everyone* W1–W4 + Playbook, *GenAI for Everyone* W3, `Learnings/00_Foundation_And_AI_Overview.docx` |
| No AI system design | `Learnings/10_AI_System_Design.docx` (stub; needs writing) + `Index.txt` §12 |
| Thin LLM fundamentals / eval / alignment | *Generative AI with LLMs* W1–W3 + your `Notes.docx` |
| ML/DL/Math notes are 38-line skeletons | `Learnings/01`, `02`, `09` (3,300–3,600 words each) |
| No real datasets | Taxi CSV, AdventureWorksDW |
| No project-workflow framework | PACE (Plan–Analyze–Construct–Execute) from the Google course + the AI-for-Everyone ML project workflow |
| No advanced SQL engineering (T-SQL, procedures, plans, columnstore, security) | 15 SQL courses |
| No low-level "how memory and tensors really work" | C handbook |

---

## 3. Target structure (where everything lands)

```
Practice/
├── _sources/                          ← renamed from newwww/ (private, git-ignored, read-only)
│   ├── own-notes/                     ← 🟢 your docx (originals)
│   ├── courses/                       ← 🟡 third-party slides/pdfs/demos (references)
│   ├── datasets/                      ← 🔵 taxi CSV, AdventureWorksDW.bak (ONE copy), contactsdb
│   └── _converted/                    ← pandoc/pdftotext output for search (private)
│
├── 00-overview/
│   └── 00-start-here-ai-for-everyone/ ← NEW: chapter-zero onboarding (AI for Everyone + Learnings/00)
├── 01-foundations/
│   ├── 04-python-programming/
│   │   └── dojo/                      ← NEW: 41 warm-up katas (python-refresher topics, original exercises)
│   ├── 05-python-scientific-computing/
│   │   └── mini-project-taxi-eda/     ← NEW: PACE-structured EDA on the taxi data
│   └── 07-c-for-ai-engineers/         ← NEW side-quest (optional)
├── 02-mathematics-for-ai/             ← ENRICH from Learnings/09
├── 03-classical-ml/                   ← ENRICH from Learnings/01 + Machine Learning.docx; NEW k-NN / NB / SVM / boosting lessons
├── 04-deep-learning/                  ← ENRICH from Learnings/02 + LLM Models.docx
├── 05-data-engineering/
│   └── 09-sql-server-mastery/         ← NEW side-quest (6 levels) from 15 SQL courses + Notes_labs
├── 06-genai-llm/
│   ├── 00-genai-for-everyone/         ← NEW gentle opener
│   ├── 01, 04, 06                     ← ENRICH from GenAI-with-LLMs notes
│   └── 07-alignment-and-rlhf/         ← NEW
├── 08-computer-vision/                ← ENRICH 02–07, 09–12 from Learnings/04
├── 12-projects/
│   └── arcade/A1…A10                  ← NEW fun project ladder (A10 = Busbar Counter)
├── 17-specializations/01-reinforcement-learning/ ← UPGRADE to 6 lessons from Learnings/07
├── 18-nlp/                            ← NEW chapter from Learnings/03
├── 19-generative-models/              ← NEW chapter from Learnings/05
└── 20-ai-strategy-and-system-design/  ← NEW chapter (Learnings/10 + Index §12–15 + AI4E + GenAI4E W3)
```

---

## 4. Detailed mapping, item by item

### 4.1 `Learnings/` (your notes): the backbone

| Source doc | Words | Target | Action | Notes |
|---|---:|---|---|---|
| `00_Foundation_And_AI_Overview` | 1,996 | `00-overview/00-start-here-ai-for-everyone/` | **New lesson**: "What is AI, really?" | AI vs ML vs DL vs GenAI, learning paradigms, problem types, IID / leakage, lifecycle, ethics. Combine with *AI for Everyone* W1. |
| `01_Machine_Learning` | 3,583 | `03-classical-ml/01`, `02`, `03`, `07`, `09` | **Enrich** the Toy, Unplugged and Math sections | Mitchell's definition, ERM, OLS derivation, logistic regression, evaluation. Fill k-NN / SVM / NB / boosting gaps per `Index.txt`. |
| `Machine Learning.docx` | 2,756 + **66 images** | `03-classical-ml/*/assets/` | **Re-use your own diagrams** as visuals | Extract images with `unzip -j "Machine Learning.docx" 'word/media/*'`. Check each image is yours or freely licensed before re-using it. |
| `02_Deep_Learning` | 3,303 | `04-deep-learning/01`, `02`, `03` | **Enrich** | Perceptron update worked by hand (perfect for Unplugged), init, vanishing gradients, regularization, autoencoders (→ ch. 19), transfer learning. |
| `03_NLP` | 2,612 | **`18-nlp/`** (new) | **Seed new chapter** | See §5.1 |
| `04_Computer_vision` | 2,493 | `08-computer-vision/01`–`07`, `09` | **Enrich** thin modules | Image as matrix, filtering, ResNet/VGG/ViT, R-CNN/YOLO/U-Net, depth/point clouds. |
| `05_Generative_AI` | 2,045 | **`19-generative-models/`** (new) | **Seed new chapter** | See §5.2 |
| `06_LLM_And_Transformers` | 3,421 | `04-deep-learning/06`, `07`; `06-genai-llm/01` | **Enrich** | RNN limits → attention math → BERT/GPT/T5 → tokenization → alignment. |
| `LLM Models.docx` | 4,314 + **27 images** | `04-deep-learning/07-transformers`, `06-genai-llm/01` | **Enrich + visuals** | Encoder/decoder walk-through, Pre-LN vs Post-LN, positional encoding. |
| `07_Reinforcement_Learning` | 4,310 | `17-specializations/01-reinforcement-learning/` | **Upgrade to 6 lessons** | See §5.4 |
| `08_MLOps_and_Deployment` | 6,350 | `10-devops-mlops/06-mlops-and-llmops`, `05-observability` | **Enrich** | ML vs software pipelines table, data/model versioning, drift, monitoring. |
| `09_Maths_and_Stats` | 2,737 | `02-mathematics-for-ai/01`, `04`, `05`, `03` | **Enrich** | Vectors/dot product with ML connections, Bayes, hypothesis tests, CIs, partial derivatives. |
| `10_AI_System_Design` | 422 (stub) | **`20-ai-strategy-and-system-design/`** | **Seed + finish writing** | End-to-end pipeline, RAG system design decisions. |
| `Index.txt` §11–15 (unwritten) | — | Various (see §5.3) | **Write as new lessons** | §11 Tools → `01-foundations/05` cheatsheet. §12 → ch. 20. §13 Evaluation & Benchmarks → ch. 20 + `06/06`. §14 Projects & Case studies → `12-projects/arcade` + Busbar. §15 Research directions → `14-reference/research-frontiers.md`. |

### 4.2 `Generative AI with LLM/` (DeepLearning.AI × AWS course + your notes)

| Week | Key topics (from your notes and the slides) | Target module | Action |
|---|---|---|---|
| W1 | GenAI project lifecycle; transformer recap; prompting & in-context learning (zero/one/few-shot); generation config (temperature, top-k, top-p); pre-training objectives (MLM / CLM / span corruption); compute & memory; quantization; **scaling laws / Chinchilla** | `06-genai-llm/01-llm-fundamentals`, `06/02-llm-apis-and-prompting`, `04-deep-learning/10-model-compression` | Enrich. Add a "**temperature slider**" lab on Tiny GPT (A5). |
| W2 | Instruction fine-tuning; catastrophic forgetting; multi-task (FLAN); **ROUGE / BLEU**; benchmarks (GLUE, SuperGLUE, MMLU, HELM); **PEFT: LoRA, soft prompts** | `06/04-fine-tuning`, `06/06-llm-evaluation`, `18-nlp/06-evaluating-text` | Enrich. Hands-on: LoRA on a small model, and a ROUGE implementation from scratch. |
| W3 | **RLHF**: reward model, PPO, KL penalty, reward hacking; constitutional AI; distillation / quantization / pruning; RAG; PAL; **ReAct**; LLM app architecture | **`06/07-alignment-and-rlhf`** (new), `06/05-agents-and-mcp`, `07-rag/02` | New module + enrich. Links back to RL chapter lesson 6. |

### 4.3 `AI for everyone/` + `GenAI for everyone/` → Chapter Zero and Chapter 20

These are **non-technical, big-picture** courses. They're perfect for the playful "start here" experience and for the strategy/product thinking AI engineers are often missing.

| Source | Topics | Target | Lesson idea (original) |
|---|---|---|---|
| AI4E W1 | What ML can and can't do, supervised learning (A→B), data, terminology | `00-overview/00-start-here-ai-for-everyone/01-what-ai-can-do.md` | **"The A→B Game"**: list 20 everyday tasks and mark which are input→output mappings an AI can learn. |
| AI4E W2 | Workflow of ML and DS projects, selecting projects, due diligence | `20-ai-strategy-and-system-design/01-choosing-ai-projects` + PACE | **"Shark Tank for AI ideas"**: score 5 ideas on feasibility × value. |
| AI4E W3 | Building AI in companies, smart speaker / self-driving case studies, AI team roles | `20/02-anatomy-of-ai-products` | **"Take apart a smart speaker"**: draw the pipeline (wake word → ASR → intent → action). Links to ch. 15. |
| AI4E W4 + Playbook | AI & society, bias, adversarial attacks, jobs; the 5-step transformation playbook | `20/03-responsible-ai` + `11-security-governance/07-responsible-ai-and-fairness` (new) | **"Fool the classifier"**: craft an adversarial sticker on the A4 digit model. |
| GenAI4E W1 | What LLMs can do, prompting basics, limits (knowledge cut-off, hallucination, context length) | `06-genai-llm/00-genai-for-everyone/01` | **"Prompt Olympics"**: the same task with 5 prompting styles, scored. |
| GenAI4E W2 | GenAI project lifecycle, RAG vs. fine-tuning vs. pre-training, cost intuitions, tool use | `06/00/02-genai-project-lifecycle` | Decision tree: "Do I need RAG, fine-tuning or just a better prompt?" |
| GenAI4E W3 | Tasks vs. jobs, automation vs. augmentation, societal impact | `20/04-ai-and-work` | **"Task-audit your own job"**: break your role into tasks and score GenAI potential. |

### 4.4 `Getting Started with Python/` (Google course)

| Item | Target | Action |
|---|---|---|
| Reference guides (operators, conditionals, functions, lists, dicts, sets, arrays) | `01-foundations/04-python-programming/cheatsheet.md` | Cross-check; add any missing idioms. Link as read-alongside. |
| Glossary (7,784 words) | `14-reference/master-glossary.md` | Add only the *missing* terms, in your own words. |
| **PACE strategy document** | `00-overview/00-start-here…/03-pace-project-workflow.md` and every Boss Fight README | Adopt **PACE** (Plan → Analyze → Construct → Execute) as the standard Boss Fight structure. |
| Executive summary template (.pptx) | `12-projects/templates/` | Use a one-page summary as the final deliverable of each Arcade project. |
| **`2017_Yellow_Taxi_Trip_Data.csv`** | `_sources/datasets/` → used by `01/05`, `03/01–13`, Arcade A2 | **Flagship dataset** of the Dataset Universe. Add a data card (columns, units, known quirks such as negative fares and zero distance). |
| Empty `Notes.docx` (0 bytes) | — | Delete. |

### 4.5 `python-refresher-master/` → Python Dojo (warm-ups)

41 tiny lessons become **daily 10–20 minute warm-up katas** in `01-foundations/04-python-programming/dojo/`, with *original* exercises and tests (not copies of the Teclado code):

| Dojo belt | Topics (refresher lesson numbers) | Maps to `04-python-programming/notes.md` § | AI-flavoured kata example |
|---|---|---|---|
| ⚪ White | 01–04 variables, formatting, input, first app | §1–3 | Format a model-metrics report string |
| 🟡 Yellow | 05–14 collections, sets, booleans, if/in, loops, comprehensions, dicts, destructuring | §4–5, §11 | Word-frequency counter → first "bag of words" |
| 🟠 Orange | 15–22 functions, params, defaults, return, lambda, dict-comps, `*args`/`**kwargs` | §6 | `train(model, **hparams)` signature |
| 🟢 Green | 23–29 OOP, methods, `__str__`/`__repr__`, class/static methods, inheritance, composition, type hints | §10 | A `Dataset` class with `__len__`/`__getitem__` (the PyTorch pattern!) |
| 🔵 Blue | 30–33 imports, relative imports, errors, custom exceptions | §7, §9 | `ShapeMismatchError` for matrix ops |
| 🟤 Brown | 34–38 first-class functions, decorators, decorators with params | §11 | `@timeit` and `@retry(n=3)` around an "LLM call" |
| ⚫ Black | 39–41 dataclasses, mutability, mutable default params | §11, §15 | `@dataclass TrainConfig` + the mutable-default bug hunt |

Each belt ends with a 5-question "grading" test, run with `make dojo BELT=green`.

### 4.6 `SQL/` (15 Pluralsight courses + your lab notes) → `05-data-engineering/09-sql-server-mastery/`

The existing `05-data-engineering/01-sql-and-databases` (799 lines, Postgres + pgvector) stays the **core**. SQL Server becomes an **optional 6-level side-quest** that ends in an AI project.

| Level | Title (original) | Courses used as read-alongside | Your hands-on (original) |
|---|---|---|---|
| L1 🌱 | **"Talking to Tables"**: SELECT, filter, sort, aggregate, join, insert/update/delete | `sql-introduction` (02–08), `SQL-Fundamentals_…` (`main.sql`), `introduction-sql-server`, `Notes_labs.docx` (yours) | Rebuild your lab notes as a progressive "SQL escape room" on the contacts DB |
| L2 🔗 | **"Joins, Subqueries and CTEs: Detective Work"** | `querying-data-sql-server`, `sql-perform-complex-joins`, `sql-write-complex-subqueries`, `sql-simplify-queries-ctes` | AdventureWorksDW: "Find the top customer per region" in 3 different ways |
| L3 🌳 | **"Trees, Pivots and Weird Shapes"**: recursion, hierarchies, PIVOT/UNPIVOT, EAV, sampling, window functions | `advanced-querying-techniques-sql-server`, `sql-server-hierarchies-working` | Org-chart recursion; build a **feature table for ML** with window functions (rolling 30-day sales) |
| L4 ⚙️ | **"Teaching the Database Tricks"**: stored procedures, functions (scalar, TVF, inline TVF), DML/DDL/logon triggers | `sql-server-database-programming-stored-procedures`, `program-sql-server-triggers-functions` | `usp_score_customer` that returns ML-ready features; an audit trigger for data lineage |
| L5 🚀 | **"Make It Fast"**: query plans, statistics, indexes, plan cache, hints, **columnstore** | `sql-server-understanding-query-optimization`, `optimizing-query-performance-columnstoreindexes` | Before/after benchmark: rowstore vs. columnstore on a 10M-row synthetic table. Read the plan. |
| L6 🛡️ | **"Lock the Vault"**: principals, roles, encryption, auditing, **SQL injection** | `sql-server-security-fundamentals`, `sql-server-securing-applications` | Attack and fix an injectable Python endpoint. Links to `11-security-governance/01` and `04` (prompt-to-SQL injection!) |
| 🏆 Boss | **Arcade A8: "Ask My Database"**, an LLM Text-to-SQL agent over AdventureWorksDW with a read-only role, query allow-list and result validation | Ties L1–L6 + `06-genai-llm/05-agents` + `11-security/04-llm-security` | Natural-language questions → safe SQL → answer + chart |

**Practical setup (Linux):**
```bash
docker run -e ACCEPT_EULA=Y -e MSSQL_SA_PASSWORD='<choose-a-strong-one>' \
  -p 1433:1433 -v $PWD/_sources/datasets:/backups -d mcr.microsoft.com/mssql/server:2022-latest
# then RESTORE DATABASE AdventureWorksDW FROM DISK='/backups/AdventureWorksDW.bak' WITH MOVE ...
```
Also add a **T-SQL ↔ PostgreSQL cheat-sheet** (`TOP` vs `LIMIT`, `ISNULL` vs `COALESCE`, `GETDATE()` vs `now()`, `IDENTITY` vs `GENERATED`, `hierarchyid` vs `ltree`/recursive CTE, columnstore vs Parquet/DuckDB), so both worlds reinforce each other.

### 4.7 `C/` → `01-foundations/07-c-for-ai-engineers/` (optional side-quest)

**Why C matters for an AI engineer:** NumPy, PyTorch, llama.cpp, ONNX Runtime and CUDA are C/C++ underneath. Knowing pointers, memory layout and strides explains *why* `.contiguous()` exists, why vectorisation is fast, and what quantization does to bytes.

| Quest | Topic | AI tie-in |
|---|---|---|
| C1 | Hello, compile, types, `printf` | How Python's `int` differs from C's `int` |
| C2 | Control flow, functions, arrays | Write `dot()` in C and time it vs. a Python loop vs. NumPy |
| C3 | **Pointers & memory** | Row-major layout, strides: "what a tensor *really* is" |
| C4 | `malloc`/`free`, structs | A `Tensor {float* data; int shape[4]; int strides[4];}` |
| C5 | Files, Makefiles, `ctypes` | Call your C matmul from Python |
| 🏆 Boss | **"tiny-tensor"**: a 200-line C library (matmul, ReLU, softmax) called from Python and verified against NumPy | Bridges to `04-deep-learning/10-model-compression` (int8 quantization by hand) and `10-devops-mlops/08-gpu` |

The CodeWithHarry handbook and cheatsheet are read-alongside only.

---

## 5. New chapters (specs)

### 5.1 `18-nlp/`: "Teaching Computers to Read" (seed: `Learnings/03_NLP`)

| # | Lesson (Quest title) | Core content | Arcade / lab |
|---|---|---|---|
| 01 | "Chopping Words": tokenization | Word/char/subword, **BPE from scratch** | Train BPE on your notes and compare with `tiktoken` |
| 02 | "Words as Points in Space": embeddings | One-hot → co-occurrence → **word2vec (skip-gram) from scratch** → analogies | king − man + woman |
| 03 | "Meaning in Context" | Contextual and sentence embeddings (BERT, SBERT) | Semantic search over your notes (→ A9) |
| 04 | "Who's Who in a Sentence" | POS tagging (HMM / Viterbi by hand), NER (BIO tags, CRF intuition → transformer) | NER on news headlines |
| 05 | "Translate Me" | Seq2seq + attention, teacher forcing, beam search | Tiny English→Pig-Latin translator |
| 06 | "Grading Machine Writing" | **BLEU, ROUGE, perplexity** from scratch, plus their limits | Score A5 Tiny GPT outputs |

Linguistics basics (syntax, semantics, pragmatics) go in lesson 01's Toy World as "why language is hard" (for example, "The teacher taught the students with the book").

### 5.2 `19-generative-models/`: "Machines That Dream" (seed: `Learnings/05_Generative_AI`)

| # | Lesson | Core content | Arcade / lab |
|---|---|---|---|
| 01 | "What Does It Mean to Generate?" | Density estimation, likelihood vs. implicit models, sampling | Sample from a 2-D Gaussian mixture you fit |
| 02 | "Squeeze and Rebuild": autoencoders | Bottlenecks, denoising AE, latent spaces | Denoise MNIST |
| 03 | "Dreaming in a Smooth Space": VAE | ELBO derivation, reparameterisation trick | **A6** latent walk 3 → 8 |
| 04 | "The Forger and the Detective": GANs | Min-max game, mode collapse, DCGAN / CycleGAN / StyleGAN ideas | DCGAN on Fashion-MNIST |
| 05 | "Un-blurring Noise": diffusion | DDPM forward/reverse, noise schedule, U-Net, classifier-free guidance, the Stable Diffusion pipeline, text-to-image / image-to-text | Tiny DDPM on 2-D points → MNIST |

### 5.3 `20-ai-strategy-and-system-design/`: "Thinking Like an AI Lead"

| # | Lesson | Sources | Activity |
|---|---|---|---|
| 01 | Choosing AI projects (feasibility × value), PACE workflow | AI4E W2, PACE doc, `Learnings/00` §6 | Shark Tank for AI ideas |
| 02 | Anatomy of AI products | AI4E W3, `Learnings/10` | Take apart a smart speaker / self-driving car |
| 03 | Responsible AI: bias, fairness, explainability, privacy, adversarial attacks | AI4E W4, `Learnings/00` §7 | Fairness audit of the Taxi model; fool-the-classifier |
| 04 | AI and work | GenAI4E W3 | Task-audit your own job |
| 05 | **ML system design**: batch vs. real-time, latency vs. accuracy, caching, scaling LLM apps, cost | `Learnings/10`, `Index.txt` §12, `00-overview/roadmap.md` diagram | 3 interview-style design drills (recommendation, RAG chatbot, Busbar counter) |
| 06 | **Evaluation & benchmarks**: offline vs. online, **A/B testing**, GLUE/MMLU/HELM, hallucination evaluation | `Index.txt` §13, GenAI-with-LLMs W2 | Simulate an A/B test and compute power and significance |
| 07 | Research frontiers | `Index.txt` §15 | Paper-of-the-month club → `14-reference/research-frontiers.md` |

### 5.4 `17-specializations/01-reinforcement-learning/`: upgraded to "Learning by Trial and Error" (seed: `Learnings/07`)

| # | Lesson | Arcade / lab |
|---|---|---|
| 01 | Bandits: explore vs. exploit (ε-greedy, UCB) | "Which slot machine?" game |
| 02 | MDPs, return, discount, Markov property (your Grid World example) | Hand-compute values on a 3×3 grid |
| 03 | Bellman equations, value and policy iteration | Animated value propagation |
| 04 | Q-learning and SARSA (cliff walking: why they differ) | — |
| 05 | DQN (replay, target network) | **A7** CartPole / Snake |
| 06 | Policy gradients → REINFORCE → actor-critic → **PPO** → **RLHF bridge** | Links to `06-genai-llm/07-alignment-and-rlhf` |

---

## 6. Step-by-step integration procedure

Run these in order. Each step is small, reversible, and verified.

| Step | Action | Command / detail | Verify |
|---|---|---|---|
| **1. Quarantine & tidy** | Rename `newwww/` → `_sources/`. Restructure into `own-notes/`, `courses/`, `datasets/`. kebab-case all names. | `mv newwww _sources` and a small rename script | `find _sources -name "* *"` returns nothing |
| **2. De-duplicate** | Keep one `AdventureWorksDW.bak` in `datasets/` and delete the other 6 (identical md5 `79d99f6b…`). Delete the empty `Notes.docx`. | `md5sum` before deleting | ~138 MB freed |
| **3. Protect** | Add `_sources/courses/` to `.gitignore` (third-party). Decide whether `_sources/own-notes/` is committed (yours, fine). | `.gitignore` | `git status` shows no course PDFs |
| **4. Convert for search** | `pandoc` each own-notes `.docx` → `_sources/_converted/*.md` (with `--extract-media`). `pdftotext` the slides → `_converted/courses/*.txt` (private, for grep only). | `pandoc -f docx -t gfm --extract-media=… in.docx -o out.md` | `grep -ri "bellman" _sources/_converted` finds hits |
| **5. Build the coverage matrix** | One table: source section × target lesson × status (todo / merged / referenced). Store in `13-learning-management/source-coverage.md`. | Manual + script | Every `Index.txt` heading appears once |
| **6. Enrich existing modules** (Phases 2–4, just in time) | For each lesson, pull the relevant own-notes section into the Toy / Unplugged / Math parts of the Quest template, **rewritten**, not pasted. Add "📚 Read alongside" links to course material. | — | Lesson passes the DoD |
| **7. Create new chapters** (Phase 5) | `18-nlp`, `19-generative-models`, `20-ai-strategy-and-system-design`, RL upgrade, `06/00`, `06/07`, `11/07`. | Quest template | Each lesson passes the DoD |
| **8. Side-quests** | Python Dojo, SQL Server Mastery, C for AI Engineers. | — | Belt tests / level tests pass |
| **9. Arcade** | `12-projects/arcade/A1…A10`, with A10 = Busbar Counter. | PACE-structured READMEs | Demo + 1-page summary each |
| **10. Update navigation** | README, CATALOG, roadmap, progress tracker, glossary; run the catalog checker. | `make check` | 0 broken links, counts match |

### Merge rules (to keep quality high)

1. **Rewrite, don't paste.** Even your own notes: turn them into the Quest structure (story → toy → hand → code → math). Rewriting is itself the best revision.
2. **One concept, one home.** If `Learnings/02` and `LLM Models.docx` both explain attention, merge them into `04-deep-learning/06-attention-mechanisms` and cross-link from elsewhere. No duplicates.
3. **Every claim gets a runnable check.** If the notes say "Lasso produces sparse weights", the lesson has a cell showing it.
4. **Mark provenance.** Each lesson ends with "Sources: own notes (`Learnings/01` §3), read-alongside: *AI for Everyone* W2".
5. **Use your 93 own images** (66 + 27) as visuals, after checking that each one is yours or freely licensed. Diagrams copied from paid courses don't belong in the lessons.

---

## 7. Effort estimate

| Work item | Effort (build stream) |
|---|---|
| Steps 1–5 (tidy, convert, matrix) | 1–2 days |
| Enrich ~31 core lessons (02/03/04) with own notes | Included in Phases 2–4 (≈ 2–3 h extra per lesson) |
| Chapter 0 + `20-ai-strategy` (7 lessons) | 1.5–2 weeks |
| `18-nlp` (6) + `19-generative-models` (5) + RL upgrade (6) | 5–6 weeks |
| `06/00`, `06/07`, enrichment of `06/01`, `04`, `06` | 2 weeks |
| Python Dojo (41 katas, 7 belts) | 1 week |
| SQL Server Mastery (6 levels + A8) | 3–4 weeks |
| C for AI Engineers (5 quests + boss) | 2 weeks |

---

## 8. Risks and how to avoid them

| Risk | Mitigation |
|---|---|
| Copyright problems from copying course slides | Ownership rule (§1): course files stay in a git-ignored folder, lessons are original, sources are cited. |
| Scope explosion (3 new chapters + 3 side-quests) | Side-quests are **optional** and scheduled only after Phase 1. New chapters wait until the core (Phases 2–4) passes the DoD. |
| SQL Server vs. Postgres confusion | Keep Postgres as the core; SQL Server is a side-quest with a dialect cheat-sheet. |
| Your notes contain errors | Every merged claim needs a runnable check (merge rule 3). Math derivations are re-derived, not copied. |
| The repo gets heavy again | Datasets in `_sources/datasets/` (git-ignored or Git-LFS). One copy of each. |
