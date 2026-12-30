# 03 - Software Architecture — Notes

## 1. Problem Statement
Decouple domain logic from frameworks, databases, and external LLM/vector providers so services remain testable and evolvable.

## 2. Prerequisites
[02-fastapi](../02-fastapi/notes.md)

## 3. Intuitive Explanation
Hexagonal (Ports & Adapters) and Clean Architecture put domain logic in the center. High-level use cases depend on abstract Protocols/Ports, not concrete Postgres or OpenAI SDKs (Dependency Inversion Principle).

## 4. Formal Definition
- **DIP:** High-level modules should not depend on low-level modules; both should depend on abstractions.
- **Repository pattern:** Abstracts persistence behind a collection-like interface.

## 5. Mathematical Derivation
Coupling reduction: swapping `InMemoryRepo` for `PostgresRepo` requires zero changes to `DocumentService`.

### Detailed Mechanics
1. **Ports & Adapters:** Domain code defines `Protocol` ports (`DocumentRepo`, `Embedder`); infrastructure provides concrete adapters (`PostgresRepo`, `OpenAIEmbedder`). Dependencies point *inward*.

## 6. Worked Examples
A FastAPI route calls `IngestService(repo=PostgresRepo(), embedder=OpenAIEmbedder())` in prod and `IngestService(repo=FakeRepo(), embedder=FakeEmbedder())` in unit tests.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Modular monoliths for AI platforms, swappable LLM/vector-DB adapters, deterministic unit testing.

## 9. Limitations & Failure Modes
Premature microservices before domain boundaries stabilize add network latency and distributed-failure overhead.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Robert C. Martin, *Clean Architecture*; Percival & Gregory, *Architecture Patterns with Python*.
