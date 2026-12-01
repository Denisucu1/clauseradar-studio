"""Financial What-If Simulator endpoints (both DB-backed per contract and pure-math preview)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import Contract
from app.schemas import (
    CustomSimulationPreviewRequest,
    WhatIfSimulationRequest,
    WhatIfSimulationResponse,
)
from app.services.financial_simulator import run_what_if_simulation

router = APIRouter(tags=["simulator"])


@router.post(
    "/api/contracts/{contract_id}/simulate",
    response_model=WhatIfSimulationResponse,
)
def simulate_contract_what_if(
    contract_id: int,
    payload: WhatIfSimulationRequest,
    db: Session = Depends(get_db),
) -> WhatIfSimulationResponse:
    """Run exact What-If math using the financial terms & risk categories extracted from a saved contract."""
    contract = db.scalar(
        select(Contract).options(selectinload(Contract.clauses)).where(Contract.id == contract_id)
    )
    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found.")

    categories = [clause.risk_category for clause in contract.clauses if clause.risk_category != "balanced"]
    result = run_what_if_simulation(
        financial_terms=contract.financial_terms,
        risk_categories=categories,
        contract_type=contract.contract_type,
        exit_at_month=payload.exit_at_month,
        late_payment_days=payload.late_payment_days,
        missed_renewal_window=payload.missed_renewal_window,
        unannounced_exit=payload.unannounced_exit,
    )
    return WhatIfSimulationResponse(**result)


@router.post("/api/simulator/preview", response_model=WhatIfSimulationResponse)
def simulate_custom_preview(payload: CustomSimulationPreviewRequest) -> WhatIfSimulationResponse:
    """Pure-math route (does NOT touch the database!) for custom slider experimentation."""
    result = run_what_if_simulation(
        financial_terms={
            "monthly_amount_eur": payload.monthly_amount_eur,
            "contract_months": payload.contract_months,
            "deposit_eur": payload.deposit_eur,
            "early_exit_penalty_eur": payload.early_exit_penalty_eur,
            "daily_late_penalty_pct": payload.daily_late_penalty_pct,
        },
        risk_categories=payload.risk_categories,
        contract_type=payload.contract_type,
        exit_at_month=payload.exit_at_month,
        late_payment_days=payload.late_payment_days,
        missed_renewal_window=payload.missed_renewal_window,
        unannounced_exit=payload.unannounced_exit,
    )
    return WhatIfSimulationResponse(**result)
