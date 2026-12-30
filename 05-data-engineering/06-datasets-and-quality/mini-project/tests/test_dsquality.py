from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest
from sklearn.metrics import cohen_kappa_score

from dsquality import (
    Example,
    EvalItem,
    assign_group_splits,
    exact_dedup,
    jaccard,
    label_distribution_by_slice,
    near_duplicate_pairs,
    normalise_text,
    psi,
    quality_report,
    random_split,
    split_for_group,
    validate_jsonl,
    validate_split_isolation,
)
from pipeline import run_pipeline


def test_validation_captures_all_errors(tmp_path):
    p = tmp_path / "x.jsonl"
    p.write_text("\n".join([
        json.dumps({"id": "1", "text": "hi", "label": "a", "group": "g1"}),
        json.dumps({"id": "2", "text": "", "label": "a", "group": "g2"}),
        json.dumps({"id": "3", "text": "ok", "label": "", "group": "g3"}),
        "not json",
        json.dumps({"id": "1", "text": "duplicate id", "label": "a", "group": "g4"}),
        json.dumps({"id": "6", "text": "unique valid row", "label": "a", "group": "g6"}),
    ]) + "\n")
    r = validate_jsonl(p)
    assert len(r.valid) == 1 and r.valid[0]["id"] == "6" and len(r.errors) == 5
    assert {e["line"] for e in r.errors if e["line"]} == {2, 3, 4}
    assert sum(e.get("error") == "duplicate id" for e in r.errors) == 2


def test_eval_schema():
    good = EvalItem(id="q", question="q?", reference_answer="a", relevant_doc_ids=["d"], country="IN",
                    language="en", category="leave", difficulty="easy", unanswerable=False, source="sme")
    assert good.id == "q"
    with pytest.raises(Exception):
        EvalItem(id="q", question="", reference_answer="a", relevant_doc_ids=[], country="IN",
                 language="en", category="leave", difficulty="wild", unanswerable=False, source="sme")


def test_exact_dedup_reports_conflicting_labels():
    rows = [
        {"id": "a", "text": "Great service!", "label": "positive"},
        {"id": "b", "text": "great   service", "label": "positive"},
        {"id": "c", "text": "GREAT service", "label": "negative"},
    ]
    kept, dup = exact_dedup(rows)
    assert len(kept) == 1 and len(dup) == 2
    assert dup[0]["conflict"] is False and dup[1]["conflict"] is True
    assert normalise_text("A  B!") == "a b"


def test_near_duplicate_detection_and_quality_report():
    rows = [
        {"id": "a", "text": "The refund can be requested within thirty days of purchase with original receipt and packaging.",
         "label": "refund", "group": "d1", "split": "train", "synthetic": False},
        {"id": "b", "text": "The refund can be requested within thirty days of purchase with original receipt and box.",
         "label": "refund", "group": "d2", "split": "test", "synthetic": True},
        {"id": "c", "text": "International delivery usually takes seven to fourteen working days for all orders.",
         "label": "shipping", "group": "d3", "split": "train", "synthetic": False},
    ]
    pairs = near_duplicate_pairs(rows, threshold=0.4, n=3)
    assert pairs and pairs[0]["id_a"] == "a" and pairs[0]["id_b"] == "b"
    assert 0 < jaccard(rows[0]["text"], rows[1]["text"], n=3) <= 1
    report = quality_report(rows)
    assert report["rows"] == 3 and report["synthetic_rows"] == 1 and report["split_counts"] == {"test": 1, "train": 2}


def test_group_split_is_stable_disjoint_and_uses_salt():
    rows = [{"id": str(i), "group": f"doc-{i // 3}", "label": "a" if i % 2 else "b"} for i in range(3000)]
    a = assign_group_splits(rows, salt="v1")
    b = assign_group_splits(rows, salt="v1")
    c = assign_group_splits(rows, salt="v2")
    assert [r["split"] for r in a] == [r["split"] for r in b]
    assert validate_split_isolation(a) == []
    assert any(x["split"] != y["split"] for x, y in zip(a, c))
    assert split_for_group("doc-1", "v1") == split_for_group("doc-1", "v1")
    assert abs(sum(r["split"] == "train" for r in a) / len(a) - 0.8) < 0.05


def test_random_split_can_leak_groups():
    rows = [{"id": str(i), "group": f"u-{i // 2}"} for i in range(1000)]
    naive = random_split(rows, seed=2)
    assert validate_split_isolation(naive)          # some users appear in both train and test


def test_label_distribution_slices_and_psi():
    rows = [{"country": "IN", "label": "leave"}, {"country": "IN", "label": "leave"},
            {"country": "UK", "label": "pay"}]
    assert label_distribution_by_slice(rows, "country") == {"IN": {"leave": 2}, "UK": {"pay": 1}}
    assert psi({"en": 70, "hi": 20, "other": 10}, {"en": 50, "hi": 35, "other": 15}) == pytest.approx(0.17151)
    assert psi({"a": 1, "b": 1}, {"a": 1, "b": 1}) == 0


def test_kappa_matches_sklearn():
    a = ["y"] * 40 + ["n"] * 35 + ["y"] * 15 + ["n"] * 10
    b = ["y"] * 40 + ["n"] * 35 + ["n"] * 15 + ["y"] * 10
    po = sum(x == y for x, y in zip(a, b)) / len(a)
    pa, pb = sum(x == "y" for x in a) / len(a), sum(x == "y" for x in b) / len(b)
    pe = pa * pb + (1 - pa) * (1 - pb)
    k = (po - pe) / (1 - pe)
    assert k == pytest.approx(cohen_kappa_score(a, b)) == 0.5


def test_pipeline_writes_versioned_splits_rejects_and_manifest(tmp_path):
    raw = tmp_path / "raw.jsonl"
    raw.write_text("\n".join([
        json.dumps({"id": "1", "text": "Great product and fast delivery", "label": "positive", "group": "d1", "synthetic": False}),
        json.dumps({"id": "2", "text": "Great product and fast delivery!", "label": "positive", "group": "d1", "synthetic": False}),
        json.dumps({"id": "3", "text": "Bad and broken", "label": "negative", "group": "d2", "synthetic": True}),
        "{bad json",
        json.dumps({"id": "4", "text": "", "label": "positive", "group": "d3"}),
    ]) + "\n")
    out = tmp_path / "processed"
    card = run_pipeline(raw, out)
    assert card["rows_valid"] == 3 and card["rows_after_exact_dedup"] == 2
    assert card["exact_duplicate_pairs"] == 1 and card["reject_counts"]["total"] == 2
    assert {p.name for p in out.glob("*.jsonl")} == {"train.jsonl", "validation.jsonl", "test.jsonl", "rejects.jsonl"}
    all_rows = []
    for s in ("train", "validation", "test"):
        all_rows += [json.loads(l) for l in (out / f"{s}.jsonl").read_text().splitlines()]
    assert len(all_rows) == 2 and validate_split_isolation(all_rows) == []
    assert json.loads((out / "manifest.json").read_text())["source_sha256"] == card["source_sha256"]
    assert (out / "quality.json").exists()
    run_pipeline(raw, out)                                        # repeat: same deterministic assignments
    again = [json.loads(l) for s in ("train", "validation", "test") for l in (out / f"{s}.jsonl").read_text().splitlines()]
    assert [(r["id"], r["split"]) for r in all_rows] == [(r["id"], r["split"]) for r in again]


def test_pipeline_detects_eval_overlap(tmp_path):
    raw = tmp_path / "raw.jsonl"
    raw.write_text(json.dumps({"id": "1", "text": "How many leave days?", "label": "leave", "group": "d1"}) + "\n")
    ev = tmp_path / "eval.csv"
    with ev.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "question"]); w.writeheader(); w.writerow({"id": "q1", "question": "How many leave days?"})
    card = run_pipeline(raw, tmp_path / "out", ev)
    assert card["eval_overlap_ids"] == ["q1"] and (tmp_path / "out" / "eval_overlap.txt").exists()
