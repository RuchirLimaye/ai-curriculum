from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


def binarize(vec: Sequence[float]) -> int:
    bits = 0
    for idx, val in enumerate(vec):
        if val > 0.0:
            bits |= 1 << idx
    return bits


@dataclass(frozen=True)
class VectorPoint:
    point_id: str
    vector: tuple[float, ...]
    tenant_id: str
    doc_type: str = "doc"


class VectorCollection:
    def __init__(self, name: str, dims: int) -> None:
        self.name = name
        self.dims = dims
        self._points: dict[str, VectorPoint] = {}
        self._bits: dict[str, int] = {}

    def upsert(self, points: Sequence[VectorPoint]) -> int:
        for p in points:
            if len(p.vector) != self.dims:
                raise ValueError(f"Expected {self.dims} dims, got {len(p.vector)} for {p.point_id}")
            self._points[p.point_id] = p
            self._bits[p.point_id] = binarize(p.vector)
        return len(points)

    def search_exact(
        self,
        query: Sequence[float],
        *,
        tenant_id: str,
        top_k: int = 5,
    ) -> list[tuple[str, float]]:
        if len(query) != self.dims:
            raise ValueError(f"Query dim {len(query)} != collection dim {self.dims}")
        filtered = [p for p in self._points.values() if p.tenant_id == tenant_id]
        scored = [(p.point_id, cosine_similarity(query, p.vector)) for p in filtered]
        scored.sort(key=lambda kv: (-kv[1], kv[0]))
        return scored[:top_k]

    def search_binary_rescored(
        self,
        query: Sequence[float],
        *,
        tenant_id: str,
        top_k: int = 5,
        oversample: int = 20,
    ) -> list[tuple[str, float]]:
        if len(query) != self.dims:
            raise ValueError(f"Query dim {len(query)} != collection dim {self.dims}")
        q_bits = binarize(query)
        filtered = [p for p in self._points.values() if p.tenant_id == tenant_id]
        approx = sorted(
            filtered,
            key=lambda p: ((q_bits ^ self._bits[p.point_id]).bit_count(), p.point_id),
        )[:oversample]
        rescored = [(p.point_id, cosine_similarity(query, p.vector)) for p in approx]
        rescored.sort(key=lambda kv: (-kv[1], kv[0]))
        return rescored[:top_k]


class VectorCatalog:
    """Manages collections and atomic blue/green alias swaps."""

    def __init__(self) -> None:
        self._collections: dict[str, VectorCollection] = {}
        self._aliases: dict[str, str] = {}

    def create_collection(self, name: str, dims: int) -> VectorCollection:
        col = VectorCollection(name=name, dims=dims)
        self._collections[name] = col
        return col

    def set_alias(self, alias: str, collection_name: str) -> None:
        if collection_name not in self._collections:
            raise KeyError(f"Unknown collection: {collection_name}")
        self._aliases[alias] = collection_name

    def resolve(self, alias: str) -> VectorCollection:
        return self._collections[self._aliases[alias]]
