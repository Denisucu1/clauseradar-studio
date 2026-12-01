"""Automated tests for LEGO Brick 4: Grounded RAG Q&A with exact citations + v1/v2 Semantic Diff."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_grounded_rag_returns_exact_page_and_clause_citation():
    with TestClient(app) as client:
        created = client.post("/api/contracts/analyze-text", json={"sample_id": "chirie_capcane_ro"}).json()
        cid = created["id"]

        # 1. Ask in everyday Romanian about leaving early
        res = client.post(
            f"/api/contracts/{cid}/ask",
            json={"question": "Pot să plec mai devreme din apartament înainte de 12 luni?"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["grounded"] is True
        assert len(body["citations"]) >= 1
        top_cite = body["citations"][0]
        assert top_cite["clause_code"] == "Art. 5"
        assert top_cite["page_number"] == 3
        assert "1950 EUR" in top_cite["exact_quote"]

        # 2. Ask about something completely unrelated to verify it never hallucinates
        unrelated = client.post(
            f"/api/contracts/{cid}/ask",
            json={"question": "Ce marcă de panouri fotovoltaice și elicopter oferă proprietarul?"},
        )
        assert unrelated.status_code == 200
        assert unrelated.json()["citations"] == []


def test_semantic_diff_catches_sneaky_v2_traps():
    with TestClient(app) as client:
        res = client.post("/api/contracts/compare", json={"use_demo_pair": True})
        assert res.status_code == 200
        diff = res.json()
        assert diff["safety_score_v1"] == 100
        assert diff["safety_score_v2"] < 45
        assert diff["sneaky_traps_count"] >= 4
        assert diff["extra_financial_exposure_eur"] > 4000.0
