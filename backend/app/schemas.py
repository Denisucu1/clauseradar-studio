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
