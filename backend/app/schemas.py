"""Pydantic request and response models (input validation + clean JSON output)."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    database_mode: str
    ai_provider: str


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# --- Brick 2: Contracts, Clauses & Cross-Clause Trap Graph ---


class SampleContractSummary(BaseModel):
    id: str
    title: str
    contract_type: str
    language: str
    description: str


class AnalyzeTextRequest(BaseModel):
    sample_id: str | None = None
    title: str | None = Field(default=None, max_length=255)
    contract_type: str = Field(default="general", max_length=64)
    raw_text: str | None = None


class ClauseResponse(BaseModel):
    id: int
    clause_code: str
    title: str
    page_number: int
    original_text: str
    risk_level: str
    risk_category: str
    plain_explanation: str
    recommended_rewrite: str
    estimated_exposure_eur: float

    model_config = ConfigDict(from_attributes=True)


class TrapEdgeResponse(BaseModel):
    source: str
    target: str
    severity: str
    title: str
    explanation: str


class ContractListItem(BaseModel):
    id: int
    title: str
    contract_type: str
    language: str
    page_count: int
    safety_score: int
    summary: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ContractDetailResponse(ContractListItem):
    raw_text: str
    financial_terms: dict[str, Any]
    trap_edges: list[TrapEdgeResponse]
    clauses: list[ClauseResponse]


# --- Brick 3: Deterministic Financial What-If Simulator ---


class WhatIfSimulationRequest(BaseModel):
    exit_at_month: int = Field(default=6, ge=1, le=120)
    late_payment_days: int = Field(default=0, ge=0, le=365)
    missed_renewal_window: bool = False
    unannounced_exit: bool = False


class CustomSimulationPreviewRequest(WhatIfSimulationRequest):
    monthly_amount_eur: float = Field(default=650.0, gt=0)
    contract_months: int = Field(default=12, ge=1, le=120)
    deposit_eur: float = Field(default=1300.0, ge=0)
    early_exit_penalty_eur: float = Field(default=1950.0, ge=0)
    daily_late_penalty_pct: float = Field(default=2.5, ge=0, le=100)
    risk_categories: list[str] = Field(
        default_factory=lambda: ["deposit_forfeiture", "unilateral_termination", "excessive_penalty"]
    )
    contract_type: str = "rental"


class SimulationBreakdownItem(BaseModel):
    label: str
    current_eur: float
    fair_eur: float
    explanation: str


class TimelineCurvePoint(BaseModel):
    month: int
    current_loss_eur: float
    fair_loss_eur: float


class WhatIfSimulationResponse(BaseModel):
    inputs: dict[str, Any]
    current_extra_loss_eur: float
    fair_extra_loss_eur: float
    money_saved_by_renegotiating_eur: float
    breakdown: list[SimulationBreakdownItem]
    timeline_curve: list[TimelineCurvePoint]
