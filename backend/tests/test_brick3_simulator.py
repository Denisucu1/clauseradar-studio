"""Automated tests for LEGO Brick 3: Deterministic What-If Financial Simulator."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_contract_what_if_simulation_early_exit_and_late_days():
    with TestClient(app) as client:
        # 1. Analyze the Rental Contract demo (650 EUR/month, 1300 EUR deposit, 1950 EUR exit penalty, 2.5%/day)
        created = client.post("/api/contracts/analyze-text", json={"sample_id": "chirie_capcane_ro"}).json()
        cid = created["id"]

        # 2. Simulate leaving in month 5 (out of 12) + 10 days late on one rent payment
        sim = client.post(
            f"/api/contracts/{cid}/simulate",
            json={
                "exit_at_month": 5,
                "late_payment_days": 10,
                "missed_renewal_window": False,
                "unannounced_exit": False,
            },
        )
        assert sim.status_code == 200
        body = sim.json()

        # Expected current loss:
        # 1300 (forfeited deposit) + 1950 (fixed early-exit penalty) + 650 * 0.025 * 10 (162.50 late fee) = 3412.50 EUR
        assert body["current_extra_loss_eur"] == 3412.50

        # Expected fair loss:
        # 0 early exit fee (announced 30 days ahead) + 5 billable days * 0.05% * 650 = 1.62 EUR
        assert body["fair_extra_loss_eur"] == 1.62
        assert body["money_saved_by_renegotiating_eur"] == 3410.88
        assert len(body["timeline_curve"]) == 12
        # Month 12 (staying until end of lease) has no early-exit penalty, only the 162.50 late fee
        assert body["timeline_curve"][-1]["current_loss_eur"] == 162.50


def test_pure_math_preview_without_database():
    with TestClient(app) as client:
        preview = client.post(
            "/api/simulator/preview",
            json={
                "monthly_amount_eur": 1000.0,
                "contract_months": 12,
                "deposit_eur": 2000.0,
                "early_exit_penalty_eur": 1000.0,
                "daily_late_penalty_pct": 2.0,
                "exit_at_month": 4,
                "late_payment_days": 0,
            },
        )
        assert preview.status_code == 200
        assert preview.json()["current_extra_loss_eur"] == 3000.0
        assert preview.json()["money_saved_by_renegotiating_eur"] == 3000.0
