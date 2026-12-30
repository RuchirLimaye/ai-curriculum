# Quest 04: AI & Work — Task-vs-Job Audit & AI Transformation Playbook

> **Chapter:** AI Strategy & System Design · **XP:** 100 · **Time:** ~2 hours  
> **Sources:** `_sources/_converted/courses/ai-for-everyone/` (W3–W4), `_sources/_converted/courses/genai-for-everyone/` (W3).

---

## 1. 🎯 The Hook: AI Automates *Tasks*, Not Whole *Jobs*

A radiologist does not spend eight hours staring at pixels in isolation—they consult with surgeons, comfort anxious patients, weigh messy clinical histories, and sign off on treatment plans. AI excels at **specific repetitive or draft-generation tasks** inside a role, turning professionals into **AI-augmented operators** rather than replacing the entire profession overnight.

---

## 2. 📋 Worked Case Study: Task-vs-Job Audit (Radiologist & Support Lead)

Instead of asking *"Will AI replace Role X?"*, break the role into constituent tasks (using O*NET-style task decomposition) and classify each task:

| Role | Constituent Task | AI Fit | Mode | Why? |
|---|---|---|---|---|
| **Radiologist** | Flagging candidate nodules on chest X-rays | High | **Augment** (human verifies) | High-volume visual $A \to B$, but clinical liability stays human |
| **Radiologist** | Drafting structured radiology report from bullet notes | High | **Augment** (LLM draft) | Cuts typing time; doctor edits & signs |
| **Radiologist** | Delivering cancer prognosis & empathy to patient/family | Low | **Human-Only** | Requires trust, ethics, and human presence |
| **Support Lead** | Classifying & routing incoming tickets by urgency | High | **Automate** | High volume, low error cost, fast feedback |
| **Support Lead** | Negotiating a \$50k enterprise SLA breach refund | Low | **Human-Only** | Strategic judgment & relationship ownership |

**Augmentation $\to$ Automation trajectory:** Businesses typically start with **Augmentation** (AI drafts, human approves), measure accuracy and edge cases, and only graduate low-risk tasks to **Automation** once confidence thresholds are proven.

---

## 3. 🏢 Core AI Team Roles & Transformation Playbook

### Who Builds What on an AI Team?
- **Data Engineer:** Builds ingestion pipelines, lakehouses/warehouses, schemas, and data quality checks.
- **ML / AI Engineer:** Trains/fine-tunes models, builds RAG & agentic workflows, serves low-latency APIs.
- **MLOps / Platform Engineer:** Owns CI/CD, GPU clusters, drift monitoring, and model registries.
- **Data Scientist:** Extracts analytical insights, designs experiments/A/B tests, and briefs stakeholders.
- **AI Product Manager:** Defines the $A \to B$ scope, acceptable error rate, and workflow UX.

### The 4-Step AI Transformation Playbook
```mermaid
flowchart LR
    S1["1. Pilot Projects<br/>Fast, measurable wins"] --> S2["2. In-House AI Team<br/>& Unified Data Warehouse"]
    S2 --> S3["3. Broad AI Training<br/>Execs, PMs & Engineers"]
    S3 --> S4["4. AI Strategy<br/>Proprietary Data Moats"]
```

1. **Execute Pilot Projects:** Pick 1–2 scoped projects that deliver measurable ROI in 3–6 months—never start with a 2-year moonshot.
2. **Build In-House Capability & Unified Data:** Centralize siloed databases into a clean warehouse so every future project doesn't start from scratch.
3. **Train Broadly:** Give executives (strategy/budget), PMs (diligence/UX), and engineers (ML/LLM tooling) shared vocabulary.
4. **Align Strategy with Data Moats:** Compete on proprietary feedback loops and domain workflows, not on training a generic foundation model from scratch.

---

## 4. 💥 Break It!

1. **Top-Down "Replace Headcount" Mandate:** Leadership tries to automate a 12-task role end-to-end on day 1 instead of augmenting the 4 highest-volume tasks. Why does the rollout stall?
2. **Siloed Data Warehouse:** Five business units store customer IDs in five incompatible formats. Why must the Data Engineer fix this before the ML Engineer can train a churn model?
3. **Pilot Purgatory:** A team builds 6 cool Jupyter notebook demos that never integrate into production workflows. Which Playbook step did they skip?
