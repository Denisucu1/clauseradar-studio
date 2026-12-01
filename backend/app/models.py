"""Database tables: Users, Contracts, Clauses, and AuditEvents."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    """A registered user (tenant, employee, freelancer, or legal reviewer)."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="member", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    contracts: Mapped[list["Contract"]] = relationship(back_populates="owner", cascade="all, delete-orphan")


class Contract(Base):
    """An uploaded or demo contract together with its safety score and extracted financial parameters."""

    __tablename__ = "contracts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    contract_type: Mapped[str] = mapped_column(String(64), default="general", nullable=False)
    language: Mapped[str] = mapped_column(String(16), default="ro", nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    page_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # 0 = extreme danger, 100 = completely balanced & safe
    safety_score: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)

    # Extracted financial parameters for the deterministic What-If Simulator & Trap Graph
    financial_terms: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    trap_edges: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    owner: Mapped["User | None"] = relationship(back_populates="contracts")
    clauses: Mapped[list["Clause"]] = relationship(back_populates="contract", cascade="all, delete-orphan")


class Clause(Base):
    """A single article/section extracted from a contract, scored and indexed for grounded search."""

    __tablename__ = "clauses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    contract_id: Mapped[int] = mapped_column(ForeignKey("contracts.id", ondelete="CASCADE"), index=True, nullable=False)
    clause_code: Mapped[str] = mapped_column(String(40), nullable=False)  # e.g. "Art. 5.2"
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    page_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    original_text: Mapped[str] = mapped_column(Text, nullable=False)

    # Risk classification: "safe" (green) | "warning" (amber) | "critical" (red)
    risk_level: Mapped[str] = mapped_column(String(20), default="safe", nullable=False)
    risk_category: Mapped[str] = mapped_column(String(64), default="general", nullable=False)
    plain_explanation: Mapped[str] = mapped_column(Text, default="", nullable=False)
    recommended_rewrite: Mapped[str] = mapped_column(Text, default="", nullable=False)

    # Semantic vector stored cleanly so grounded search works on both SQLite and PostgreSQL/pgvector
    embedding: Mapped[list[float]] = mapped_column(JSON, default=list, nullable=False)
    estimated_exposure_eur: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    contract: Mapped["Contract"] = relationship(back_populates="clauses")


class AuditEvent(Base):
    """Immutable activity log recording uploads, analyses, and simulations."""

    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(40), nullable=False)
    resource_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
