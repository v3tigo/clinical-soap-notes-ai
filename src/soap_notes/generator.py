"""LLM SOAP note generator with markdown export and clinician sign-off gating."""

from __future__ import annotations

import json
import os
import time
from typing import Any

import requests
from pydantic import ValidationError

from soap_notes.schemas import SOAPEnvelope, SOAPNote

SYSTEM_PROMPT = """You are a clinical documentation assistant.
Convert the consultation transcript into a structured SOAP note and return ONLY valid JSON:
- "subjective": patient-reported symptoms, onset, and history
- "objective": vitals, exam findings, or measurements stated in transcript
- "assessment": clinician's working impression (never invent diagnoses not discussed)
- "plan": array of concrete next steps (medications, labs, lifestyle, return precautions)
- "follow_up_days": integer >= 0
- "patient_after_visit_summary": warm, plain-language summary for the patient
- "requires_clinician_signoff": true
- "confidence": float 0.0-1.0
"""


def _extract_json(raw: str) -> dict[str, Any]:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    return json.loads(cleaned)


class SOAPGenerator:
    def __init__(
        self,
        api_key: str = "",
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4o-mini",
        dry_run: bool = False,
    ) -> None:
        self.api_key = api_key.strip()
        self.base_url = base_url.strip().rstrip("/")
        self.model = model.strip()
        self.dry_run = dry_run or not bool(self.api_key)
        self.session = requests.Session()

    @classmethod
    def from_env(cls, force_dry_run: bool = False) -> SOAPGenerator:
        return cls(
            api_key=os.getenv("LLM_API_KEY", ""),
            base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"),
            model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            dry_run=force_dry_run,
        )

    def generate(self, encounter_id: str, transcript: str) -> SOAPEnvelope:
        if self.dry_run:
            note = SOAPNote(
                subjective="Patient reports 4 days of persistent dry cough and mild fatigue.",
                objective="Temp 37.2C, BP 118/76, SpO2 99% on room air, lungs clear.",
                assessment="Likely viral upper respiratory infection; no red flags.",
                plan=[
                    "Supportive hydration and rest.",
                    "OTC honey/lozenges for cough.",
                    "Return if fever > 38.5C or shortness of breath develops.",
                ],
                follow_up_days=7,
                patient_after_visit_summary=(
                    "Your exam and oxygen levels look reassuring. Rest, stay hydrated, "
                    "and contact us if you develop a high fever or trouble breathing."
                ),
                requires_clinician_signoff=True,
                confidence=0.91,
            )
            return SOAPEnvelope(encounter_id=encounter_id, mode="dry_run", soap=note)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": transcript[:8000]},
        ]
        last_err: Exception | None = None
        for attempt in range(1, 4):
            try:
                resp = self.session.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "response_format": {"type": "json_object"},
                        "temperature": 0.1,
                        "messages": messages,
                    },
                    timeout=30,
                )
                resp.raise_for_status()
                content = resp.json()["choices"][0]["message"]["content"]
                note = SOAPNote.model_validate(_extract_json(content))
                note.requires_clinician_signoff = True
                return SOAPEnvelope(encounter_id=encounter_id, mode="live", soap=note)
            except (json.JSONDecodeError, ValidationError, requests.RequestException) as err:
                last_err = err
                if attempt < 3:
                    time.sleep(attempt)
        raise RuntimeError(f"SOAP note generation failed: {last_err}")
