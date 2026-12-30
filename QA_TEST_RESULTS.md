# QA Test Results (Phase 7)

**Environment:** Python 3.12.3 (stdlib only; no `pytest`, `numpy`, `fastapi`, `torch`, or GPU runtime installed)
**Summary:** **68 suites PASSED** (182 individual tests), **18 suites SKIPPED** (missing optional dependencies), **0 suites FAILED**.

## Passed Suites (Stdlib)
| Suite | Tests | Status |
|---|---|---|
| `01-foundations/02-networking-fundamentals/mini-project` | 11 | PASSED |
| `01-foundations/04-python-programming/mini-project` | 14 | PASSED |
| `02-mathematics-for-ai/01-linear-algebra/tests` | 4 | PASSED |
| `02-mathematics-for-ai/02-differential-calculus/tests` | 3 | PASSED |
| `02-mathematics-for-ai/03-multivariable-calculus/tests` | 3 | PASSED |
| `02-mathematics-for-ai/04-probability-theory/tests` | 3 | PASSED |
| `02-mathematics-for-ai/05-statistical-inference/tests` | 2 | PASSED |
| `02-mathematics-for-ai/06-optimization/tests` | 2 | PASSED |
| `02-mathematics-for-ai/07-information-theory/tests` | 2 | PASSED |
| `02-mathematics-for-ai/08-numerical-computing/tests` | 3 | PASSED |
| `03-classical-ml/01-ml-fundamentals/tests` | 1 | PASSED |
| `03-classical-ml/02-regression/tests` | 2 | PASSED |
| `03-classical-ml/03-classification/tests` | 2 | PASSED |
| `03-classical-ml/04-tree-based-models/tests` | 1 | PASSED |
| `03-classical-ml/05-clustering/tests` | 1 | PASSED |
| `03-classical-ml/06-dimensionality-reduction/tests` | 1 | PASSED |
| `03-classical-ml/07-model-evaluation/tests` | 1 | PASSED |
| `03-classical-ml/08-feature-engineering/tests` | 1 | PASSED |
| `03-classical-ml/09-model-selection/tests` | 1 | PASSED |
| `03-classical-ml/10-statistical-learning/tests` | 1 | PASSED |
| `04-deep-learning/01-neural-network-fundamentals/tests` | 1 | PASSED |
| `04-deep-learning/02-backpropagation/tests` | 1 | PASSED |
| `04-deep-learning/03-optimization-and-training/tests` | 1 | PASSED |
| `04-deep-learning/04-cnn-architectures/tests` | 1 | PASSED |
| `04-deep-learning/05-sequence-models/tests` | 1 | PASSED |
| `04-deep-learning/06-attention-mechanisms/tests` | 1 | PASSED |
| `04-deep-learning/07-transformers/tests` | 1 | PASSED |
| `04-deep-learning/08-pytorch-engineering/tests` | 1 | PASSED |
| `05-data-engineering/07-distributed-data-processing/tests` | 1 | PASSED |
| `05-data-engineering/08-streaming-systems/tests` | 1 | PASSED |
| `06-genai-llm/01-llm-fundamentals/tests` | 1 | PASSED |
| `06-genai-llm/02-llm-apis-and-prompting/mini-project/tests` | 14 | PASSED |
| `06-genai-llm/03-llm-serving/mini-project/tests` | 6 | PASSED |
| `06-genai-llm/04-fine-tuning/mini-project/tests` | 6 | PASSED |
| `06-genai-llm/05-agents-and-mcp/mini-project/tests` | 7 | PASSED |
| `06-genai-llm/06-llm-evaluation/tests` | 1 | PASSED |
| `07-rag/01-information-retrieval/tests` | 1 | PASSED |
| `07-rag/02-rag-pipeline/mini-project/tests` | 7 | PASSED |
| `07-rag/03-vector-databases/mini-project/tests` | 4 | PASSED |
| `07-rag/04-rag-evaluation/mini-project/tests` | 4 | PASSED |
| `07-rag/05-advanced-rag-patterns/mini-project/tests` | 6 | PASSED |
| `08-computer-vision/01-image-fundamentals/mini-project/tests` | 6 | PASSED |
| `08-computer-vision/02-image-processing/tests` | 1 | PASSED |
| `08-computer-vision/03-deep-learning-for-vision/tests` | 1 | PASSED |
| `08-computer-vision/04-object-detection/tests` | 1 | PASSED |
| `08-computer-vision/05-segmentation-and-tracking/tests` | 1 | PASSED |
| `08-computer-vision/06-dataset-engineering/tests` | 1 | PASSED |
| `08-computer-vision/07-vision-evaluation/tests` | 1 | PASSED |
| `08-computer-vision/08-ocr-and-document-vision/mini-project/tests` | 5 | PASSED |
| `08-computer-vision/09-vision-language-models/tests` | 1 | PASSED |
| `08-computer-vision/10-video-analytics/tests` | 1 | PASSED |
| `08-computer-vision/11-model-optimization/tests` | 1 | PASSED |
| `08-computer-vision/12-edge-ai-and-deepstream/tests` | 1 | PASSED |
| `09-apis-backend/03-software-architecture/tests` | 1 | PASSED |
| `09-apis-backend/09-distributed-systems/tests` | 1 | PASSED |
| `10-devops-mlops/02-docker/mini-project/tests` | 6 | PASSED |
| `10-devops-mlops/03-cicd-iac-and-cloud/mini-project/tests` | 4 | PASSED |
| `10-devops-mlops/04-cloud-networking-and-iam/tests` | 1 | PASSED |
| `10-devops-mlops/05-observability-and-cost/mini-project/tests` | 4 | PASSED |
| `10-devops-mlops/06-mlops-and-llmops/mini-project/tests` | 3 | PASSED |
| `10-devops-mlops/07-kubernetes/mini-project/tests` | 4 | PASSED |
| `10-devops-mlops/08-gpu-computing-infrastructure/tests` | 1 | PASSED |
| `11-security-governance/01-application-security/tests` | 1 | PASSED |
| `11-security-governance/02-authentication-and-authorization/tests` | 1 | PASSED |
| `11-security-governance/03-infrastructure-security/tests` | 1 | PASSED |
| `11-security-governance/04-llm-security/mini-project/tests` | 5 | PASSED |
| `11-security-governance/05-data-privacy-and-governance/tests` | 1 | PASSED |
| `11-security-governance/06-model-supply-chain-security/tests` | 1 | PASSED |

## Skipped Suites (Missing Optional Dependencies / Hardware)
| Suite | Reason |
|---|---|
| `01-foundations/05-python-scientific-computing/mini-project` | SKIPPED (Missing optional dependency: `numpy`) |
| `01-foundations/06-software-engineering/mini-project/tests` | SKIPPED (Missing optional dependency: `httpx`) |
| `05-data-engineering/01-sql-and-databases/mini-project/tests` | SKIPPED (Missing optional dependency: `pytest`) |
| `05-data-engineering/02-nosql-and-caching/mini-project/tests` | SKIPPED (Missing optional dependency: `fakeredis`) |
| `05-data-engineering/03-data-formats-and-storage/mini-project/tests` | SKIPPED (Missing optional dependency: `pyarrow`) |
| `05-data-engineering/04-data-pipelines/mini-project/tests` | SKIPPED (Missing optional dependency: `pytest`) |
| `05-data-engineering/05-document-processing/mini-project/tests` | SKIPPED (Missing optional dependency: `pytest`) |
| `05-data-engineering/06-datasets-and-quality/mini-project/tests` | SKIPPED (Missing optional dependency: `pytest`) |
| `09-apis-backend/01-http-and-rest/mini-project/tests` | SKIPPED (Missing optional dependency: `fastapi`) |
| `09-apis-backend/02-fastapi/mini-project/tests` | SKIPPED (Missing optional dependency: `fastapi`) |
| `09-apis-backend/04-async-and-concurrency/mini-project` | SKIPPED (Missing optional dependency: `httpx`) |
| `09-apis-backend/05-streaming-and-files/mini-project/tests` | SKIPPED (Missing optional dependency: `fastapi`) |
| `09-apis-backend/06-authentication-and-authorization/mini-project/tests` | SKIPPED (Missing optional dependency: `fastapi`) |
| `09-apis-backend/07-database-and-migrations/mini-project/tests` | SKIPPED (Missing optional dependency: `pytest`) |
| `09-apis-backend/08-background-jobs-and-messaging/mini-project/tests` | SKIPPED (Missing optional dependency: `fakeredis`) |
| `09-apis-backend/10-reliability-and-testing/mini-project/tests` | SKIPPED (Missing optional dependency: `pytest`) |
| `09-apis-backend/11-integration-capstone/tests` | SKIPPED (Missing optional dependency: `fakeredis`) |
| `12-projects/00-mini-projects/MP9-ml-dl-math-legacy/mini-project/tests` | SKIPPED (Missing optional dependency: `numpy`) |
