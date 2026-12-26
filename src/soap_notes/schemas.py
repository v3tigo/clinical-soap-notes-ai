"""Pydantic schemas for structured SOAP notes and patient after-visit summaries."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class SOAPNote(BaseModel):
    subjective: str
    objective: str
    assessment: str
    plan: list[str] = Field(default_factory=list)
    follow_up_days: int = Field(default=14, ge=0)
    patient_after_visit_summary: str
    requires_clinician_signoff: bool = True
    confidence: float = Field(..., ge=0.0, le=1.0)


class SOAPEnvelope(BaseModel):
    encounter_id: str
    mode: Literal["live", "dry_run"]
    soap: SOAPNote
