# Tools Cheat-Sheet

Priority: **[Must]**, **[Should]**, **[Nice]**. Pick ONE tool per category to learn deeply; know the others by name and trade-offs.

## Languages and core libs

| Category | Tools |
|---|---|
| Language | Python 3.11+ [Must]; basic Bash [Must]; SQL [Must]; TypeScript/JS basics [Nice]; Go/Rust [Nice] |
| Env/packaging | uv, poetry, pip-tools, conda [Must: one] |
| Quality | ruff, black, mypy/pyright, pre-commit, pytest [Must] |
| Data models | pydantic v2 [Must], dataclasses |
| Async | asyncio, httpx, anyio [Must] |

## ML / DL

| Category | Tools |
|---|---|
| Classical | scikit-learn, XGBoost, LightGBM [Must] |
| DL | PyTorch [Must], PyTorch Lightning [Nice], JAX [Nice] |
| NLP/LLM | Hugging Face transformers, datasets, tokenizers, PEFT, TRL, accelerate [Must] |
| Optimisation | ONNX, ONNX Runtime, TensorRT, torch.compile, quantization (bitsandbytes, GPTQ, AWQ, GGUF) [Should] |
| Experiment tracking | MLflow, Weights & Biases [Must: one] |

## GenAI / LLM

| Category | Tools |
|---|---|
| Hosted LLM APIs | OpenAI, Anthropic, Google Gemini, Azure OpenAI, AWS Bedrock, Mistral, Groq [Must: 2] |
| Local / open models | Ollama, llama.cpp, LM Studio [Must]; Llama, Qwen, Mistral, Gemma, Phi families |
| Serving | vLLM [Must], TGI, SGLang, Triton Inference Server, NVIDIA NIM [Should] |
| Orchestration | LangChain, LlamaIndex, LangGraph, Haystack, DSPy [Should: 2] |
| Agents | LangGraph, CrewAI, AutoGen, OpenAI Agents SDK, Pydantic AI [Should] |
| Protocols | MCP (Model Context Protocol), function/tool calling, structured output (JSON schema) [Must] |
| Structured output | Instructor, Outlines, Pydantic AI [Should] |
| Fine-tuning | PEFT/LoRA/QLoRA, TRL (SFT, DPO, GRPO), Unsloth, Axolotl, LLaMA-Factory [Should] |
| Gateways | LiteLLM, Portkey, OpenRouter [Should] |
| Guardrails | NeMo Guardrails, Guardrails AI, Llama Guard, Presidio [Should] |

## RAG

| Category | Tools |
|---|---|
| Parsing | unstructured, PyMuPDF, pdfplumber, Docling, LlamaParse, Tesseract, PaddleOCR [Must] |
| Chunking | recursive, semantic, structure-aware, late chunking [Must] |
| Embeddings | OpenAI, Cohere, BGE, E5, GTE, Nomic, sentence-transformers [Must] |
| Vector DB | Qdrant, pgvector [Must: one]; Chroma, FAISS (prototype); Milvus, Weaviate, Pinecone, OpenSearch, Elasticsearch [Should: know] |
| Keyword search | BM25 (rank_bm25, Elasticsearch/OpenSearch) [Should] |
| Rerankers | Cohere Rerank, bge-reranker, cross-encoders, ColBERT [Should] |
| Graph | Neo4j, GraphRAG, knowledge graphs [Nice] |
| Evaluation | RAGAS, DeepEval, TruLens, promptfoo, LangSmith evals [Must] |

## Vision

| Category | Tools |
|---|---|
| Core | OpenCV, Pillow, torchvision, albumentations, timm [Must] |
| Detection/Seg | Ultralytics YOLO, Detectron2, MMDetection, SAM/SAM2, RT-DETR [Must: YOLO] |
| OCR / Doc AI | Tesseract, PaddleOCR, EasyOCR, Docling, Donut, LayoutLM, Surya [Should] |
| VLMs | GPT-4o/Claude/Gemini vision, Qwen-VL, LLaVA, PaliGemma, Florence-2, InternVL [Should] |
| Embedding | CLIP, SigLIP, DINOv2, ColPali [Should] |
| Generative | Stable Diffusion/SDXL/Flux, diffusers, ControlNet [Nice] |
| Video | ffmpeg, decord, DeepStream, tracking (ByteTrack) [Nice] |
| Annotation | CVAT, Label Studio, Roboflow, FiftyOne [Should] |

## APIs / Backend

| Category | Tools |
|---|---|
| Frameworks | FastAPI [Must]; Flask, Django (know); BentoML, Ray Serve, LitServe [Should] |
| Protocols | REST, OpenAPI, gRPC + protobuf, WebSockets, SSE, GraphQL (know) |
| Server | uvicorn, gunicorn, Nginx, Caddy |
| Auth | OAuth2, JWT, API keys, OIDC (Keycloak/Auth0) [Must] |
| Messaging | Redis, Celery, RQ, Kafka, RabbitMQ, SQS [Should] |
| Testing | pytest, httpx, Postman, k6/Locust (load) [Must] |

## Data

| Category | Tools |
|---|---|
| Relational | PostgreSQL [Must], MySQL, SQLite |
| NoSQL | MongoDB, Redis, DynamoDB, Cassandra (know) |
| Warehouse | BigQuery, Snowflake, Redshift, DuckDB [Should] |
| Pipelines | Airflow, Prefect, Dagster [Should: one] |
| Big data | Spark/PySpark, Polars, Dask [Should] |
| Streaming | Kafka, Flink (know) |
| Formats | Parquet, Arrow, JSONL, Avro |
| Versioning/quality | DVC, lakeFS, Great Expectations, Pandera [Should] |
| Storage | S3/GCS/Azure Blob, MinIO [Must] |

## DevOps / MLOps

| Category | Tools |
|---|---|
| Containers | Docker, Docker Compose, BuildKit, Podman [Must] |
| Orchestration | Kubernetes, Helm, Kustomize, kind/minikube/k3s [Must/Should] |
| GitOps | Argo CD, Flux [Should] |
| CI/CD | GitHub Actions [Must], GitLab CI, Jenkins (know) |
| IaC | Terraform/OpenTofu [Should], Pulumi, CloudFormation |
| Cloud | AWS (SageMaker, Bedrock, EKS, S3, Lambda), GCP (Vertex AI, GKE), Azure (AML, AI Foundry, AKS) [Must: one] |
| GPU infra | NVIDIA drivers, CUDA, NVIDIA Container Toolkit, GPU Operator, MIG, KServe, Ray, Slurm (know) [Should] |
| ML platforms | MLflow, Kubeflow, ZenML, Metaflow, BentoML, SageMaker, Vertex [Should] |
| Model/feature stores | MLflow Registry, Hugging Face Hub, Feast [Should] |
| Observability | Prometheus, Grafana, OpenTelemetry, Loki, ELK, Sentry [Must] |
| LLM observability | Langfuse, LangSmith, Arize Phoenix, Helicone, OpenLLMetry [Must: one] |
| Drift | Evidently, WhyLabs, Arize [Should] |
| Secrets | Vault, cloud secret managers, sealed-secrets, SOPS [Should] |
| Cost | FinOps basics, token budgeting, caching, batching [Must] |

## Dev tooling

VS Code / Cursor, GitHub Copilot, Jupyter, tmux, Makefile / just, direnv, httpie/curl, jq, Postman, Docker Desktop, k9s, Lens, kubectx, Wireshark (rare), nvitop/nvidia-smi.
