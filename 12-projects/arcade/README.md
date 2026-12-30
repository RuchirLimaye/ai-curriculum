# Arcade Ladder (A1–A10)

The **Arcade** is a 10-project portfolio ladder that turns each chapter's boss-fight into a small, concrete, demo-ready AI application before you scale up to the production specifications in [`P01`–`P11`](../README.md).

Each Arcade project follows the **PACE** workflow (Plan -> Analyze -> Construct -> Execute) and concludes with a 1-page executive summary.

---

## Arcade Index

| ID | Project | Chapter Boss-Fight | Core Concepts | Wow Moment | Production Upgrade |
|---|---|---|---|---|---|
| **A1** | **Guess-My-Number Bot** | [02 / 04 Probability Theory](../../02-mathematics-for-ai/04-probability-theory/README.md) | Bayes updating, information gain | Reads your mind in <= 7 guesses | — |
| **A2** | **Taxi Tip Oracle** | [03 / 02 Regression](../../03-classical-ml/02-regression/README.md) | Linear/Ridge regression, feature engineering, data leakage | Predicts taxi tips, then you catch it cheating via leakage | [`P01`](../P01-dockerised-ml-api/README.md) |
| **A3** | **Penguin Detective** | [03 / 03 Classification](../../03-classical-ml/03-classification/README.md) | k-NN, decision trees, confusion matrix | Draws its own decision boundary | — |
| **A4** | **Draw-a-Digit Recognizer** | [04 / 08 PyTorch Engineering](../../04-deep-learning/08-pytorch-engineering/README.md) | MLP -> CNN in PyTorch, model compression | Draw with your mouse and watch it classify live | — |
| **A5** | **Tiny Shakespeare GPT** | [04 / 07 Transformers](../../04-deep-learning/07-transformers/README.md) | Self-attention, causal masking, temperature sampling | Generates "Shakespeare" trained from scratch | [`P06`](../P06-finetune-and-serve-llm/README.md) |
| **A6** | **Face-Morph / Digit-Dream** | [04 Deep Learning](../../04-deep-learning/README.md) *(planned: `19-generative-models`)* | VAE latent walk, GANs, diffusion | Smoothly morphs a `3` into an `8` in latent space | — |
| **A7** | **Snake / CartPole Agent** | [17 / 01 Reinforcement Learning](../../17-specializations/01-reinforcement-learning/README.md) | MDPs, Q-learning -> DQN | Watch an agent go from random flailing to mastering the game | — |
| **A8** | **Ask My Database (Text-to-SQL)** | [05 / 09 SQL Server Mastery](../../05-data-engineering/09-sql-server-mastery/README.md) & [06 / 05 Agents & MCP](../../06-genai-llm/05-agents-and-mcp/README.md) | T-SQL, schema grounding, read-only guardrails | Ask `AdventureWorksDW` questions in plain English safely | [`P07`](../P07-agentic-assistant-mcp/README.md) |
| **A9** | **Chat With My Notes** | [07 / 02 RAG Pipeline](../../07-rag/02-rag-pipeline/README.md) | Chunking, embeddings, hybrid retrieval | Answers your own questions from your own `Learnings/` notes | [`P02`](../P02-basic-rag/README.md) / [`P03`](../P03-production-rag/README.md) |
| **A10** | **Busbar Counter (Capstone)** | [08 / 04 Object Detection](../../08-computer-vision/04-object-detection/README.md) | Dataset labelling, YOLO detection, counting logic, evaluation | Solves a real industrial counting problem end-to-end | [`P04`](../P04-vision-service/README.md) / [`P10`](../P10-capstone-document-intelligence/README.md) |
