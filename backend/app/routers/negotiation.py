"""Endpoints for Multi-Agent Clause Negotiation and Full Fair-Contract Export."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import AuditEvent, Clause, Contract
from app.schemas import (
    ExportFairContractResponse,
    NegotiateClauseRequest,
    NegotiateClauseResponse,
)
from app.services.negotiation_arena import export_fair_contract_text, simulate_clause_negotiation

router = APIRouter(tags=["negotiation"])


@router.post(
    "/api/contracts/{contract_id}/clauses/{clause_id}/negotiate",
    response_model=NegotiateClauseResponse,
)
def negotiate_clause_endpoint(
    contract_id: int,
    clause_id: int,
    payload: NegotiateClauseRequest,
    db: Session = Depends(get_db),
) -> NegotiateClauseResponse:
    """Simulate a 3-round Advocate vs. Counterparty negotiation for one clause and craft a ready message."""
    contract = db.scalar(select(Contract).where(Contract.id == contract_id))
    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found.")

    clause = db.scalar(
        select(Clause).where(Clause.id == clause_id, Clause.contract_id == contract_id)
    )
    if clause is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clause not found in this contract.")

    result = simulate_clause_negotiation(
        contract_title=contract.title,
        clause_code=clause.clause_code,
        clause_title=clause.title,
        original_text=clause.original_text,
        risk_category=clause.risk_category,
        recommended_rewrite=clause.recommended_rewrite,
        preferred_tone=payload.preferred_tone,
    )

    db.add(
        AuditEvent(
            action="clause.negotiated",
            resource_type="clause",
            resource_id=clause.id,
            details={"contract_id": contract_id, "clause_code": clause.clause_code, "tone": payload.preferred_tone},
        )
    )
    db.commit()

    return NegotiateClauseResponse(**result)


@router.get(
    "/api/contracts/{contract_id}/export-fair",
    response_model=ExportFairContractResponse,
)
def export_fair_contract_endpoint(contract_id: int, db: Session = Depends(get_db)) -> ExportFairContractResponse:
    """Export a clean version of the entire contract with all risky clauses rewritten to fair market terms."""
    contract = db.scalar(
        select(Contract).options(selectinload(Contract.clauses)).where(Contract.id == contract_id)
    )
    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found.")

    ordered = sorted(contract.clauses, key=lambda c: c.id)
    result = export_fair_contract_text(contract.title, ordered)
    return ExportFairContractResponse(**result)
