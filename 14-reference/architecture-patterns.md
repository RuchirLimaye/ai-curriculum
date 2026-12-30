# Architecture Patterns

- **Hexagonal / Ports & Adapters:** Isolate domain services from DB/LLM SDKs via Protocols ([09-apis-backend/03](../09-apis-backend/03-software-architecture/notes.md)).
- **Two-Stage Retrieval + Rerank:** Fast BM25 + ANN candidate generation followed by cross-encoder reranking ([07-rag/01](../07-rag/01-information-retrieval/notes.md)).
- **Transactional Outbox + Worker:** Persist DB state + outbox event atomically before publishing to Redis Streams/Kafka ([09-apis-backend/11](../09-apis-backend/11-integration-capstone/README.md)).
- **Zero-Copy Video Analytics:** Hardware decode -> NVMM -> batched inference -> tracker -> temporal hysteresis ([08-computer-vision/12](../08-computer-vision/12-edge-ai-and-deepstream/notes.md)).
