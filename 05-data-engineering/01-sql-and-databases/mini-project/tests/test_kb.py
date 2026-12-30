from __future__ import annotations

import sqlite3

import pytest

import kb

POLICY = """# Refund policy

Customers can request a refund within 30 days of purchase. Refunds are paid to the original payment method.

Digital products are not refundable once downloaded."""

SHIPPING = """# Shipping

Orders ship within 2 business days. International shipping takes 7 to 14 days.

Tracking numbers are emailed when the parcel leaves the warehouse."""


@pytest.fixture
def con() -> sqlite3.Connection:
    c = kb.connect(":memory:")
    kb.upsert_document(c, tenant="acme", source_uri="policy.md", title="Refund policy", text=POLICY, doc_type="policy")
    kb.upsert_document(c, tenant="acme", source_uri="shipping.md", title="Shipping", text=SHIPPING, doc_type="faq")
    kb.upsert_document(c, tenant="other", source_uri="policy.md", title="Other refunds", text="Refunds never.")
    return c


def test_chunking_packs_paragraphs_and_splits_long_ones():
    text = "A short paragraph.\n\nAnother one.\n\n" + " ".join(f"Sentence {i} is here." for i in range(60))
    chunks = kb.chunk_text(text, max_chars=200)
    assert chunks[0] == "A short paragraph.\n\nAnother one."
    assert all(len(c) <= 200 for c in chunks)
    assert "".join(chunks).count("Sentence") == 60


def test_upsert_is_idempotent_and_versions_changes(con):
    assert kb.upsert_document(con, tenant="acme", source_uri="policy.md", title="Refund policy",
                              text=POLICY, doc_type="policy") == "unchanged"
    assert kb.upsert_document(con, tenant="acme", source_uri="policy.md", title="Refund policy",
                              text=POLICY.replace("30", "45"), doc_type="policy") == "updated"
    v = con.execute("SELECT version FROM documents WHERE tenant='acme' AND source_uri='policy.md'").fetchone()[0]
    assert v == 2
    assert kb.search(con, "45 days", tenant="acme")[0].doc_title == "Refund policy"
    assert all("30 days" not in h.snippet for h in kb.search(con, "30 days", tenant="acme"))


def test_search_ranks_relevant_chunk_and_isolates_tenants(con):
    hits = kb.search(con, "how long does international shipping take?", tenant="acme")
    assert hits and hits[0].doc_title == "Shipping"
    assert "[International]" in hits[0].snippet or "[international]" in hits[0].snippet.lower()
    assert {h.doc_title for h in kb.search(con, "refund", tenant="other")} == {"Other refunds"}


def test_doc_type_filter(con):
    assert kb.search(con, "refund shipping", tenant="acme", doc_type="faq")[0].doc_title == "Shipping"
    assert kb.search(con, "refund", tenant="acme", doc_type="faq") == []


def test_user_syntax_cannot_break_fts_query(con):
    for q in ['"unbalanced', "AND OR NOT", "refund*)(", "-- drop table", ""]:
        kb.search(con, q, tenant="acme")   # must not raise sqlite3.OperationalError
    assert con.execute("SELECT COUNT(*) FROM documents").fetchone()[0] == 3


def test_cascade_delete_removes_chunks_and_index_entries(con):
    assert kb.delete_document(con, "acme", "shipping.md")
    assert con.execute("SELECT COUNT(*) FROM chunks c JOIN documents d ON d.id=c.doc_id "
                       "WHERE d.source_uri='shipping.md' AND d.tenant='acme'").fetchone()[0] == 0
    assert kb.search(con, "tracking parcel", tenant="acme") == []


def test_constraints_enforced(con):
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO chunks (doc_id, ordinal, text, n_chars) VALUES (999, 0, 'x', 1)")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO feedback (search_id, helpful) VALUES (1, 5)")


def test_analytics(con):
    kb.search(con, "warranty claims", tenant="acme")
    kb.search(con, "Warranty claims", tenant="acme")
    kb.search(con, "refund", tenant="acme")
    assert kb.zero_result_queries(con, "acme") == [("warranty claims", 2)]

    sid = con.execute("SELECT id FROM search_log WHERE query='refund'").fetchone()[0]
    policy_chunk = kb.search(con, "refund", tenant="acme", log=False)[0].chunk_id
    ship_chunk = kb.search(con, "shipping", tenant="acme", log=False)[0].chunk_id
    kb.record_feedback(con, sid, policy_chunk, True)
    kb.record_feedback(con, sid, policy_chunk, True)
    kb.record_feedback(con, sid, ship_chunk, False)
    rows = kb.document_helpfulness(con, "acme")
    assert rows[0] == {"title": "Refund policy", "votes": 2, "helpful_rate": 1.0, "rank": 1}
    assert rows[1]["title"] == "Shipping" and rows[1]["helpful_rate"] == 0.0

    s = kb.stats(con, "acme")
    assert s["documents"] == 2 and s["searches"] == 3


def test_cli_end_to_end(tmp_path, capsys):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "policy.md").write_text(POLICY)
    db = str(tmp_path / "kb.db")
    assert kb.main(["--db", db, "add", str(docs)]) == 0
    assert kb.main(["--db", db, "add", str(docs)]) == 0
    out = capsys.readouterr().out
    assert "inserted" in out and "unchanged" in out
    kb.main(["--db", db, "search", "refund downloaded"])
    assert "Refund policy" in capsys.readouterr().out
