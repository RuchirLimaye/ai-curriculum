from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass
from typing import Callable, Sequence

_TOKEN_RE = re.compile(r"[a-z0-9_-]+")
_CITE_RE = re.compile(r"\[([a-zA-Z0-9_.-]+#\d+)\]")


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def hash_embed(text: str, dims: int = 64) -> tuple[float, ...]:
    """Deterministic local feature-hashing embedding (L2-normalized)."""
    vec = [0.0] * dims
    tokens = tokenize(text)
    if not tokens:
        return tuple(vec)
    for tok in tokens:
        digest = hashlib.blake2b(tok.encode("utf-8"), digest_size=8).digest()
        idx = int.from_bytes(digest[:4], "little") % dims
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec))
    if norm == 0.0:
        return tuple(vec)
    return tuple(v / norm for v in vec)


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def reciprocal_rank_fusion(
    rankings: Sequence[Sequence[str]],
    *,
    k: int = 60,
) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank_idx, item_id in enumerate(ranking, start=1):
            scores[item_id] = scores.get(item_id, 0.0) + 1.0 / (k + rank_idx)
    return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    tenant_id: str
    text: str
    section_path: tuple[str, ...] = ()

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(self.text.strip().encode("utf-8")).hexdigest()[:16]


@dataclass(frozen=True)
class RAGAnswer:
    answer: str
    citations: tuple[str, ...]
    retrieved_ids: tuple[str, ...]
    valid_citations: bool


class RAGIndex:
    """In-memory hybrid (dense + sparse) index with tenant ACL pre-filtering and dedup."""

    def __init__(self, dims: int = 64) -> None:
        self._dims = dims
        self._chunks: dict[str, Chunk] = {}
        self._vectors: dict[str, tuple[float, ...]] = {}
        self._hashes_by_tenant: dict[str, set[str]] = {}

    def upsert_chunks(self, chunks: Sequence[Chunk]) -> int:
        added = 0
        for chunk in chunks:
            if not chunk.chunk_id or not chunk.tenant_id or not chunk.text.strip():
                raise ValueError("Chunk requires non-empty chunk_id, tenant_id, and text")
            tenant_hashes = self._hashes_by_tenant.setdefault(chunk.tenant_id, set())
            if chunk.content_hash in tenant_hashes:
                continue
            tenant_hashes.add(chunk.content_hash)
            self._chunks[chunk.chunk_id] = chunk
            self._vectors[chunk.chunk_id] = hash_embed(chunk.text, dims=self._dims)
            added += 1
        return added

    def retrieve(
        self,
        query: str,
        *,
        tenant_id: str,
        top_k: int = 5,
    ) -> list[Chunk]:
        if not query or not query.strip():
            raise ValueError("Query must be non-empty")
        if not tenant_id or not tenant_id.strip():
            raise ValueError("tenant_id must be non-empty")
        if top_k <= 0:
            raise ValueError("top_k must be positive")

        # Pre-filter strictly by tenant ACL before ranking
        allowed = [c for c in self._chunks.values() if c.tenant_id == tenant_id]
        if not allowed:
            return []

        q_vec = hash_embed(query, dims=self._dims)
        q_tokens = set(tokenize(query))

        dense_ranked = sorted(
            allowed,
            key=lambda c: (-cosine_similarity(q_vec, self._vectors[c.chunk_id]), c.chunk_id),
        )
        sparse_scores = {
            c.chunk_id: len(q_tokens & set(tokenize(c.text))) for c in allowed
        }
        sparse_ranked = sorted(
            [c for c in allowed if sparse_scores[c.chunk_id] > 0],
            key=lambda c: (-sparse_scores[c.chunk_id], c.chunk_id),
        )

        if not sparse_ranked and all(
            cosine_similarity(q_vec, self._vectors[c.chunk_id]) <= 0.0 for c in allowed
        ):
            return []

        fused = reciprocal_rank_fusion(
            [
                [c.chunk_id for c in dense_ranked],
                [c.chunk_id for c in sparse_ranked],
            ]
        )
        top_ids = [cid for cid, _score in fused[:top_k]]
        return [self._chunks[cid] for cid in top_ids]


def default_mock_generator(query: str, chunks: Sequence[Chunk]) -> str:
    q_tokens = set(tokenize(query))
    best = max(chunks, key=lambda c: len(q_tokens & set(tokenize(c.text))))
    return f"{best.text} [{best.chunk_id}]"


def answer_question(
    index: RAGIndex,
    query: str,
    *,
    tenant_id: str,
    top_k: int = 3,
    generator: Callable[[str, Sequence[Chunk]], str] = default_mock_generator,
) -> RAGAnswer:
    chunks = index.retrieve(query, tenant_id=tenant_id, top_k=top_k)
    if not chunks:
        return RAGAnswer(
            answer="I don't know",
            citations=(),
            retrieved_ids=(),
            valid_citations=True,
        )

    raw_answer = generator(query, chunks)
    cited = tuple(_CITE_RE.findall(raw_answer))
    retrieved_set = {c.chunk_id for c in chunks}
    valid = len(cited) > 0 and all(cid in retrieved_set for cid in cited)
    return RAGAnswer(
        answer=raw_answer,
        citations=cited,
        retrieved_ids=tuple(c.chunk_id for c in chunks),
        valid_citations=valid,
    )


@dataclass(frozen=True)
class EvalItem:
    query: str
    tenant_id: str
    expected_chunk_id: str


@dataclass(frozen=True)
class RAGMetrics:
    total: int
    recall_at_k: float
    citation_valid_rate: float


def evaluate_rag(index: RAGIndex, eval_set: Sequence[EvalItem], *, top_k: int = 3) -> RAGMetrics:
    if not eval_set:
        return RAGMetrics(total=0, recall_at_k=0.0, citation_valid_rate=0.0)
    hits = 0
    valid_cites = 0
    for item in eval_set:
        res = answer_question(index, item.query, tenant_id=item.tenant_id, top_k=top_k)
        if item.expected_chunk_id in res.retrieved_ids:
            hits += 1
        if res.valid_citations:
            valid_cites += 1
    return RAGMetrics(
        total=len(eval_set),
        recall_at_k=hits / len(eval_set),
        citation_valid_rate=valid_cites / len(eval_set),
    )
