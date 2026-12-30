"""AP1 contract smoke tests: validate spec shape and exercise a small FastAPI endpoint set.
Run from mini-project: pytest
"""
from pathlib import Path

import yaml
from fastapi import FastAPI, HTTPException, Query
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

SPEC = Path(__file__).parents[1] / "openapi.yaml"


class ItemIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    tags: list[str] = Field(default_factory=list, max_length=10)


app = FastAPI(title="AP1 contract example", version="1.0.0")
_items: dict[str, dict] = {}


@app.post("/v1/items", status_code=201)
def create_item(payload: ItemIn):
    item_id = f"it_{len(_items) + 1}"
    item = {"id": item_id, **payload.model_dump()}
    _items[item_id] = item
    return item


@app.get("/v1/items")
def list_items(limit: int = Query(20, ge=1, le=100), cursor: str | None = None):
    items = list(_items.values())
    start = int(cursor) if cursor else 0
    page = items[start:start + limit]
    more = start + limit < len(items)
    return {"items": page, "next_cursor": str(start + limit) if more else None, "has_more": more}


@app.get("/v1/items/{item_id}")
def get_item(item_id: str):
    if item_id not in _items:
        raise HTTPException(404, detail={"code": "not_found", "resource": "item"})
    return _items[item_id]


client = TestClient(app)


def test_openapi_contract_has_paths_and_responses():
    spec = yaml.safe_load(SPEC.read_text())
    assert spec["openapi"].startswith("3.")
    assert {"/v1/documents", "/v1/documents/{document_id}", "/v1/jobs/{job_id}", "/v1/search"} <= set(spec["paths"])
    assert "202" in spec["paths"]["/v1/documents"]["post"]["responses"]
    assert "429" in spec["paths"]["/v1/search"]["post"]["responses"]
    assert "bearerAuth" in spec["components"]["securitySchemes"]


def test_create_read_and_validation_contract():
    _items.clear()
    r = client.post("/v1/items", json={"name": "Parser", "tags": ["pdf"]})
    assert r.status_code == 201 and r.json()["id"] == "it_1"
    assert client.get("/v1/items/it_1").json()["name"] == "Parser"
    assert client.get("/v1/items/missing").status_code == 404
    assert client.post("/v1/items", json={"name": ""}).status_code == 422


def test_page_limit_and_cursor():
    _items.clear()
    for i in range(3):
        client.post("/v1/items", json={"name": f"item-{i}"})
    r = client.get("/v1/items?limit=2")
    assert len(r.json()["items"]) == 2 and r.json()["has_more"] is True
    r2 = client.get("/v1/items", params={"limit": 2, "cursor": r.json()["next_cursor"]})
    assert len(r2.json()["items"]) == 1 and r2.json()["has_more"] is False
    assert client.get("/v1/items?limit=1000").status_code == 422


def test_fastapi_openapi_matches_contract_intent():
    schema = client.get("/openapi.json").json()
    assert "/v1/items" in schema["paths"]
    assert schema["paths"]["/v1/items"]["post"]["responses"]["201"]
