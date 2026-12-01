"""Contract endpoints: sample catalog, text/PDF analysis, trap-graph inspection, SSE progress, and deletion."""
from __future__ import annotations

import json

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import AuditEvent, Clause, Contract
from app.schemas import (
    AnalyzeTextRequest,
    ContractDetailResponse,
    ContractListItem,
    SampleContractSummary,
)
from app.services.pdf_parser import extract_pages_from_pdf, split_into_clauses, text_to_pages
from app.services.progress_bus import get_progress_events, record_progress
from app.services.risk_engine import analyze_contract_clauses, extract_financial_terms
from app.services.sample_contracts import SAMPLE_CONTRACTS, get_sample_by_id

router = APIRouter(prefix="/api/contracts", tags=["contracts"])


def _persist_analyzed_contract(
    db: Session,
    *,
    title: str,
    contract_type: str,
    pages: list[tuple[int, str]],
) -> Contract:
    """Internal helper (no route decorator): runs the analysis pipeline and saves Contract + Clauses."""
    full_text = "\n\n".join(f"--- PAGINA {num} ---\n{txt}" for num, txt in pages)

    contract = Contract(
        title=title.strip() or "Contract fără titlu",
        contract_type=contract_type,
        language="ro",
        raw_text=full_text,
        page_count=len(pages),
        safety_score=100,
        summary="Se analizează...",
    )
    db.add(contract)
    db.flush()  # Generates contract.id before committing so we can emit live progress events

    record_progress(contract.id, 20, "Am extras paginile documentului")
    raw_clauses = split_into_clauses(pages)

    record_progress(contract.id, 55, f"Am identificat {len(raw_clauses)} articole; extragem termenii financiari")
    financial_terms = extract_financial_terms(full_text)

    record_progress(contract.id, 80, "Evaluăm riscurile și construim graful capcanelor încrucișate")
    enriched_clauses, trap_edges, safety_score, summary = analyze_contract_clauses(raw_clauses, financial_terms)

    contract.financial_terms = financial_terms
    contract.trap_edges = trap_edges
    contract.safety_score = safety_score
    contract.summary = summary

    for item in enriched_clauses:
        db.add(
            Clause(
                contract_id=contract.id,
                clause_code=item["clause_code"],
                title=item["title"],
                page_number=item["page_number"],
                original_text=item["original_text"],
                risk_level=item["risk_level"],
                risk_category=item["risk_category"],
                plain_explanation=item["plain_explanation"],
                recommended_rewrite=item["recommended_rewrite"],
                estimated_exposure_eur=item["estimated_exposure_eur"],
                embedding=item["embedding"],
            )
        )

    db.add(
        AuditEvent(
            action="contract.analyzed",
            resource_type="contract",
            resource_id=contract.id,
            details={"title": contract.title, "safety_score": safety_score, "traps": len(trap_edges)},
        )
    )
    db.commit()
    record_progress(contract.id, 100, "Analiză finalizată cu succes!")

    return db.scalar(
        select(Contract).options(selectinload(Contract.clauses)).where(Contract.id == contract.id)
    )


@router.get("/samples", response_model=list[SampleContractSummary])
def list_sample_contracts() -> list[SampleContractSummary]:
    """Return the 3 built-in demo contracts (does not even touch the database!)."""
    return [SampleContractSummary(**{k: item[k] for k in SampleContractSummary.model_fields}) for item in SAMPLE_CONTRACTS]


@router.post("/analyze-text", response_model=ContractDetailResponse, status_code=status.HTTP_201_CREATED)
def analyze_contract_from_text(payload: AnalyzeTextRequest, db: Session = Depends(get_db)) -> ContractDetailResponse:
    """Analyze either one of the 3 built-in demo contracts (`sample_id`) or pasted contract text."""
    if payload.sample_id:
        sample = get_sample_by_id(payload.sample_id)
        if sample is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Demo contract not found.")
        title = payload.title or sample["title"]
        contract_type = sample["contract_type"]
        raw_text = sample["raw_text"]
    else:
        if not payload.raw_text or len(payload.raw_text.strip()) < 30:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Please provide either a valid sample_id or contract text (at least 30 characters).",
            )
        title = payload.title or "Contract analizat din text"
        contract_type = payload.contract_type
        raw_text = payload.raw_text

    pages = text_to_pages(raw_text)
    saved = _persist_analyzed_contract(db, title=title, contract_type=contract_type, pages=pages)
    return ContractDetailResponse.model_validate(saved)


@router.post("/upload-pdf", response_model=ContractDetailResponse, status_code=status.HTTP_201_CREATED)
async def upload_and_analyze_pdf(
    file: UploadFile = File(...),
    contract_type: str = Form(default="general"),
    db: Session = Depends(get_db),
) -> ContractDetailResponse:
    """Upload a binary .pdf file, extract its pages with pypdf, and run full risk & trap-graph analysis."""
    filename = file.filename or "document.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only .pdf files are supported.")

    pdf_bytes = await file.read()
    if not pdf_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded PDF file is empty.")

    try:
        pages = extract_pages_from_pdf(pdf_bytes)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not parse PDF file.") from exc

    clean_title = filename.rsplit(".", 1)[0].replace("_", " ").strip()
    saved = _persist_analyzed_contract(db, title=clean_title, contract_type=contract_type, pages=pages)
    return ContractDetailResponse.model_validate(saved)


@router.get("", response_model=list[ContractListItem])
def list_contracts(db: Session = Depends(get_db)) -> list[ContractListItem]:
    rows = db.scalars(select(Contract).order_by(Contract.id.desc())).all()
    return [ContractListItem.model_validate(row) for row in rows]


@router.get("/{contract_id}", response_model=ContractDetailResponse)
def get_contract_detail(contract_id: int, db: Session = Depends(get_db)) -> ContractDetailResponse:
    contract = db.scalar(
        select(Contract).options(selectinload(Contract.clauses)).where(Contract.id == contract_id)
    )
    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found.")
    return ContractDetailResponse.model_validate(contract)


@router.get("/{contract_id}/events")
def stream_contract_progress(contract_id: int) -> StreamingResponse:
    """Server-Sent Events (SSE) endpoint streaming real-time progress stages (20% -> 55% -> 80% -> 100%)."""
    events = get_progress_events(contract_id)

    def _event_generator():
        for ev in events:
            yield f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"

    return StreamingResponse(_event_generator(), media_type="text/event-stream")


@router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contract(contract_id: int, db: Session = Depends(get_db)) -> None:
    contract = db.scalar(select(Contract).where(Contract.id == contract_id))
    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found.")
    db.delete(contract)
    db.commit()
