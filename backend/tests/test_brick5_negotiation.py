"""Automated tests for LEGO Brick 5: Multi-Agent Clause Negotiation + Fair Contract Export."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_negotiation_arena_and_fair_contract_export():
    with TestClient(app) as client:
        # 1. Load the Freelance IT B2B demo contract
        created = client.post("/api/contracts/analyze-text", json={"sample_id": "freelance_it_ro"}).json()
        cid = created["id"]
        critical_clauses = [c for c in created["clauses"] if c["risk_level"] == "critical"]
        assert len(critical_clauses) >= 3

        target_clause = critical_clauses[0]

        # 2. Simulate negotiation in Diplomatic tone
        neg = client.post(
            f"/api/contracts/{cid}/clauses/{target_clause['id']}/negotiate",
            json={"preferred_tone": "diplomatic"},
        )
        assert neg.status_code == 200
        body = neg.json()
        assert body["selected_strategy"] == "diplomatic"
        assert len(body["strategies"]) == 3
        assert len(body["dialogue"]) == 3
        assert body["dialogue"][0]["speaker"] == "advocate"
        assert body["dialogue"][1]["speaker"] == "counterparty"
        assert body["dialogue"][2]["speaker"] == "advocate"
        assert len(body["ready_to_send_message"]) > 80

        # 3. Export the full repaired fair contract
        fair = client.get(f"/api/contracts/{cid}/export-fair")
        assert fair.status_code == 200
        exported = fair.json()
        assert exported["repaired_clauses_count"] >= 3
        assert exported["eliminated_exposure_eur"] > 10000.0
        assert "VERSIUNE ECHILIBRATĂ" in exported["fair_contract_text"]
