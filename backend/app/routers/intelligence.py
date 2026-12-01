"""Endpoints for Grounded RAG Q&A (with page/clause citations) and Semantic v1/v2 Contract Diff."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import Contract
from app.schemas import (
    AskContractRequest,
    AskContractResponse,
    CompareVersionsRequest,
    CompareVersionsResponse,
)
from app.services.diff_engine import DEMO_DIFF_PAIR, compare_contract_versions
from app.services.rag_engine import answer_contract_question

router = APIRouter(tags=["intelligence"])


@router.post("/api/contracts/{contract_id}/ask", response_model=AskContractResponse)
def ask_contract_grounded(
    contract_id: int,
    payload: AskContractRequest,
    db: Session = Depends(get_db),
) -> AskContractResponse:
    """Answer a natural-language question strictly from the contract's clauses, returning exact citations."""
    contract = db.scalar(
        select(Contract).options(selectinload(Contract.clauses)).where(Contract.id == contract_id)
    )
    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found.")

    result = answer_contract_question(payload.question, contract.clauses)
    return AskContractResponse(**result)


@router.get("/api/contracts/compare/demo-pair")
def get_demo_diff_pair() -> dict[str, str]:
    """Return the built-in v1 vs v2 rental contract pair for instant 1-click demos."""
    return DEMO_DIFF_PAIR


@router.post("/api/contracts/compare", response_model=CompareVersionsResponse)
def compare_two_contract_versions(payload: CompareVersionsRequest) -> CompareVersionsResponse:
    """Compare Version 1 and Version 2 of a contract and highlight sneaky legal & financial changes."""
    if payload.use_demo_pair:
        text_a = DEMO_DIFF_PAIR["version_a_text"]
        text_b = DEMO_DIFF_PAIR["version_b_text"]
    else:
        if not payload.version_a_text or not payload.version_b_text:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Provide both version_a_text and version_b_text (or set use_demo_pair=true).",
            )
        text_a = payload.version_a_text
        text_b = payload.version_b_text

    result = compare_contract_versions(text_a, text_b)
    return CompareVersionsResponse(**result)
