# Copy-Ready Prompts for the Remaining Chapters

> **Status update:** Course tracks **03, 04, 05, 07, and 08** have now been expanded into full numbered-folder modules with `notes.md`, `cheatsheet.md`, `worksheet.md`, `solutions.md`, `solutions_code.py`, and tested `mini-project/` labs. The prompts below remain as reference templates—use **Prompt 8** to implement **[09-projects](../12-projects/README.md) (`P01`–`P10`)** one project at a time, and **Prompt 9** for final portfolio audits.

Use one prompt per work session. These prompts are intended for the coding agent in this workspace; they ask it to inspect the existing outlines, preserve completed work and verify what it actually changes. Do **not** ask it to generate all remaining tracks in one giant pass.

## Recommended prompt order

1. `03-genai-llm/llm-apis-and-prompting.md`
2. Docker basics in `07-devops-mlops/docker.md` (needed for P01)
3. Core RAG: `04-rag/rag-pipeline.md` → `vector-databases.md` → `rag-evaluation.md`
4. P01 and P02; then `04-rag/advanced-rag-patterns.md` and P03
5. Vision: `05-vision/cv-fundamentals-and-tasks.md` → P04 → `ocr-vlm-multimodal.md` → P05
6. Model work: `03-genai-llm/llm-serving.md` → `fine-tuning.md` → P06
7. Read security before agents: `08-security-governance/llm-security-and-responsible-ai.md` → `03-genai-llm/agents-and-mcp.md` → P07
8. Platform: `07-devops-mlops/cicd-iac-cloud.md`, `observability-and-cost.md`, `mlops-llmops.md`, `kubernetes.md` → P08 → P09
9. P10 capstone after P05 and P09.

The shared rules below are included in each prompt so each block can be copied by itself.

---

## Prompt 1 — Start next: LLM APIs and prompting

```text
Continue my AI Engineer learning workspace at /home/ruchir/Desktop/Practice. I have prepared/completed 00-overview, 01-foundations, 02-data and 06-apis-backend. Do not redo or overwrite those completed tracks. Start with exactly this next chapter: 03-genai-llm/llm-apis-and-prompting.md.

First inspect the current chapter, related 03-genai-llm outlines, 06-apis-backend patterns, relevant project P02 and the root README. Treat the current chapter as an outline to expand, not as permission to delete its existing useful content. Build a beginner-to-production learning unit: clear prerequisites and outcomes; detailed explanation of LLM API calls, messages/roles, token/context budgets, sampling, structured output, prompt construction, tool boundaries, evaluation, errors/retries/timeouts/cost and privacy; diagrams/tables where useful; runnable examples that default to mocks and need no paid API key; a practical worksheet, answer key and cheatsheet; and a small tested mini-project or reference implementation that fits this workspace's documentation style.

Work only on this chapter and the minimal supporting files it needs. Explain how it prepares me for RAG, but do not implement RAG yet. Add tests for normal, malformed, timeout and safety-relevant cases. Run the tests and fix failures; do not claim tests passed unless you ran them. Check local Markdown links. Update an index only if necessary. Do not mark my personal progress-tracker skills complete; I will do that after I learn the material. Finish by summarizing files changed, how I should study this chapter, actual test results, and naming the next recommended chapter (Docker basics or RAG pipeline).
```

## Prompt 2 — Docker foundation and P01 prerequisite

```text
Continue in /home/ruchir/Desktop/Practice. The 00, 01, 02 and 06 tracks are complete. Expand only 07-devops-mlops/docker.md into a learn-and-build chapter, keeping its existing outline and matching the detail/style of 01-foundations, 02-data and 06-apis-backend. Cover images/layers, Dockerfiles, build context, ports, volumes, networks, non-root users, health checks, multi-stage builds, environment configuration, secret handling, resource limits and Compose for an API + dependency. Explain AI-specific image/model-size and GPU considerations without requiring a GPU.

Provide notes, a compact cheatsheet, worksheet and solutions, plus a runnable containerized API mini-project or focused lab that reuses the completed FastAPI course. Use safe defaults, pin or constrain dependencies, include tests and exact Linux commands. Avoid committing secrets or downloading large models by default. Validate the build/test steps that can run in this environment; if Docker is unavailable, state that explicitly and still run all non-Docker tests/syntax checks. Do not modify completed 00/01/02/06 material. Check links and report exact verification results. Recommend P01 as the next project.
```

## Prompt 3 — Core RAG chapters

```text
Continue in /home/ruchir/Desktop/Practice. Completed tracks: 00-overview, 01-foundations, 02-data and 06-apis-backend. Expand the 04-rag course in this order, one chapter at a time: rag-pipeline.md, vector-databases.md, rag-evaluation.md. Start with rag-pipeline.md only; after it is complete and verified, stop and tell me to continue with vector-databases.md. Preserve and deepen current outlines; do not rewrite completed course folders.

For this chapter explain the full ingest→chunk→embed→index→retrieve→rerank→prompt→generate→cite lifecycle; connect DMP5's parser/chunker, AP9's API and the LLM API chapter; distinguish retrieval quality from answer quality; include diagrams, decision tables, toy examples and failure/debugging scenarios. Add study assets matching the existing course convention (notes, cheatsheet, worksheet, solutions) and one small runnable baseline using a local/mock embedding or deterministic fixture so no paid API is required. Add a fixed evaluation set and tests for citations, empty retrieval, duplicates, malformed inputs and tenant/ACL filtering. Clearly label any production option that needs external credentials. Run tests, check local links, and report exact results. Do not mark progress-tracker boxes complete.
```

**For the next RAG calls**, replace the chapter in that prompt with `04-rag/vector-databases.md`, then `04-rag/rag-evaluation.md`, then `04-rag/advanced-rag-patterns.md`. Ask for a single chapter each time; for advanced patterns, require a measured baseline/ablation rather than adding techniques without evidence.

## Prompt 4 — Vision and multimodal chapters

```text
Continue in /home/ruchir/Desktop/Practice. My completed foundations are 00, 01, 02 and 06. Expand 05-vision/cv-fundamentals-and-tasks.md as a complete learning chapter while preserving its existing topics. Cover image tensors/color spaces, preprocessing/augmentation, classification/detection/segmentation, dataset splits, task-appropriate metrics, error analysis, inference/batching and deployment constraints. Then stop; do not expand OCR/VLM in this session.

Create notes, cheatsheet, worksheet, solutions and a runnable CPU-friendly mini-project that connects to 09-projects/P04. Prefer a small synthetic/publicly licensed fixture; make data/model downloads optional and documented. Include deterministic tests, baseline metrics, class imbalance and leakage checks, and explain what GPU-only parts cannot be verified here. Use privacy-safe samples; do not claim model performance without running evaluation. Keep 00/01/02/06 intact, validate links/tests and report results. Recommend 05-vision/ocr-vlm-multimodal.md as the next chapter; it should build on OCR/layout/VLM foundations and lead to P05.
```

## Prompt 5 — Model serving and fine-tuning

```text
Continue in /home/ruchir/Desktop/Practice. The 00, 01, 02 and 06 tracks are complete. Work in 03-genai-llm, one target file per session: start with llm-serving.md; later do fine-tuning.md. Inspect current outlines and P06 first. Expand the selected chapter into a tested, beginner-to-production lesson with prerequisites/outcomes, architecture diagrams, trade-offs, GPU/memory sizing examples, batching/quantization/throughput/latency metrics, safe API/service boundaries, a cheatsheet, worksheet and solutions.

Use a tiny/local/mock model or synthetic measurements by default; no automatic large model download, paid endpoint or GPU assumption. For fine-tuning, first define a baseline and decision rule for whether training is justified; cover data preparation, train/validation separation, leakage, PEFT/LoRA/QLoRA concepts, evaluation and rollback. For serving, cover concurrency, cancellation, timeouts, streaming, resource budgets and observability. Add a runnable small lab and tests; label untested hardware-specific steps. Do not rewrite completed folders or mark personal tracker items. Run available tests and check local links. Stop after the chosen chapter and state the actual results plus the next file in order.
```

## Prompt 6 — Security, then agents and MCP

```text
Continue in /home/ruchir/Desktop/Practice. Expand 08-security-governance/llm-security-and-responsible-ai.md first, preserving its OWASP/privacy/responsible-AI topics. Create a practical threat-model chapter with assets, trust boundaries, attack trees/scenarios, mitigations and security test cases. Explicitly cover prompt injection, retrieval ACLs, data exfiltration, unsafe tools, SSRF, secrets, PII, model output handling, abuse/cost limits and auditability. Use safe defensive demonstrations only; never provide harmful payloads or instructions for attacking real systems.

Do not start agents in this pass. Provide detailed notes, cheatsheet, worksheet and answer key plus a local defensive mini-project with tests proving unauthorized cross-tenant retrieval/tool use is blocked and secrets are not logged. Then stop and recommend 03-genai-llm/agents-and-mcp.md. In that follow-up chapter, implement a bounded, allowlisted tool-calling agent/MCP demo with explicit schemas, per-tool authorization, timeouts, audit logs, human approval for consequential actions and adversarial unit tests. Do not permit arbitrary shell/SQL/network execution. Preserve completed 00/01/02/06, run tests, check links and report actual verification.
```

## Prompt 7 — DevOps, Kubernetes and MLOps chapters

```text
Continue in /home/ruchir/Desktop/Practice. The 00, 01, 02 and 06 tracks are complete. Work on 07-devops-mlops, one file at a time, in this order after Docker: cicd-iac-cloud.md, observability-and-cost.md, mlops-llmops.md, kubernetes.md. Start with cicd-iac-cloud.md only. Inspect the current outline and the existing P01/P08/P09 project specs before editing.

For each target, expand the outline into detailed notes, an architecture/decision diagram, hands-on lab, cheatsheet, worksheet and solutions. Use a local/fake CI or minimal manifest first; cloud accounts, registries, GPUs and clusters must be optional. Cover least privilege, secret handling, image scanning, reproducible builds, deployment/rollback, probes, resource requests/limits, model/data versioning, evaluation gates, tracing/metrics/logs, SLOs, cost controls and incident runbooks as appropriate to the chapter. Provide a small runnable config/test where relevant, validate YAML/code without requiring paid cloud, and clearly state any unavailable Docker/Kubernetes checks. Preserve completed folders, do not claim unrun checks, check links, and stop after one chapter. Recommend the next file from the sequence.
```

## Prompt 8 — Complete a progressive project P01–P10

Copy this prompt and replace `[PROJECT_ID]` with the next project in dependency order. The sequence is in [09-projects/README.md](../12-projects/README.md): P01 → P02 → P03; P04 + P03 → P05; P02 → P06; P03 + P06 + security → P07; P03 + P04 + P06 → P08; P07 + P08 → P09; P05 + P09 → P10.

```text
Implement [PROJECT_ID] from /home/ruchir/Desktop/Practice/09-projects as the next project in its dependency order. Before editing, inspect that project's existing spec, the referenced course chapters, completed 00/01/02/06 materials and any upstream project artifacts. Treat existing work as valuable; do not overwrite completed modules or unrelated projects. If an upstream artifact is missing, create the smallest documented adapter/fixture rather than falsely claiming it exists.

Turn this project into a coherent, runnable learning project: README with goals/prerequisites, architecture diagram, setup/run/test/eval commands, API/data contracts, file-by-file explanation, security/cost caveats, extension tasks and acceptance checklist; typed implementation separated into focused modules; automated tests (normal, boundary, failure and security cases); and an evaluation or benchmark with reproducible results. Use mock/local defaults; do not commit secrets, download huge weights or call paid APIs without an explicit user-provided setup. Add dependencies only when justified and declare them. Run the available tests/build/lint/evaluation, fix relevant failures, check local Markdown links, and state what could not be verified (e.g. Docker/GPU/cloud). Do not mark personal tracker boxes complete. Stop after this one project and name its next dependency-ready project.
```

## Prompt 9 — Final integration and audit

```text
Audit the completed remaining chapters and projects in /home/ruchir/Desktop/Practice after I have worked through them. Do not invent missing work or mark my skill tracker complete. Inspect the project dependency graph, APIs/contracts, tenant/security boundaries, reproducibility, evaluation results, costs and deployment docs. Find broken Markdown links, stale commands, missing dependencies, tests not actually run and conflicting instructions. Run available test suites independently, fix only verified issues, update course/root indexes and progress links, and summarize verified pass counts plus environmental limitations. Preserve the completed 00, 01, 02 and 06 course tracks.
```

## How to use these prompts well

- Paste **one** prompt, let the agent inspect the workspace, review the diff, and run the resulting tests.
- If a prompt produces too much in one pass, narrow it to one named file/topic and one project deliverable; quality beats breadth.
- Ask follow-ups about failing tests, unclear concepts or trade-offs before moving on.
- Do not let an agent mark learner-skill checkboxes just because it generated notes or code. Mark those only after you can reproduce and explain the work yourself.
