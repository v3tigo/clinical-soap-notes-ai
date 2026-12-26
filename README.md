# Healthcare AI: Clinical SOAP Notes & After-Visit Summary

Converts consultation transcripts into structured **SOAP** notes (`Subjective`, `Objective`, `Assessment`, `Plan`) plus a plain-language **Patient After-Visit Summary**, always enforcing `requires_clinician_signoff = true`.

```bash
pip install -e ".[dev]"
pytest -v
soap-generate --input samples/encounter_01.txt --dry-run
```


---

## Demo (Dry-Run Output)

**Command:**
```bash
PYTHONPATH=src python3 -m soap_notes.cli --input samples/encounter_01.txt --dry-run
```

**Captured Output (`output/soap_note.md`):**
```markdown
# SOAP Note — ENC-2026-001

**Mode:** `dry_run` | **Sign-off Required:** `True`

## Subjective
Patient reports 4 days of persistent dry cough and mild fatigue.

## Objective
Temp 37.2C, BP 118/76, SpO2 99% on room air, lungs clear.

## Assessment
Likely viral upper respiratory infection; no red flags.

## Plan
- Supportive hydration and rest.
- OTC honey/lozenges for cough.
- Return if fever > 38.5C or shortness of breath develops.

## Patient After-Visit Summary
Your exam and oxygen levels look reassuring. Rest, stay hydrated, and contact us if you develop a high fever or trouble breathing.
```

## Test Results

**Command:** `PYTHONPATH=src pytest tests -v`
```text
tests/test_soap_notes.py::test_dry_run_soap_requires_signoff PASSED [100%]
1 passed in 0.26s
```

## Limitations
- **Decision-Support Prototype Only:** Not a medical device; `requires_clinician_signoff` is always enforced before any note can be finalized.
- **Dry-Run Mode:** Local tests use `--dry-run` deterministic output; live LLM generation requires an `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` and a HIPAA-compliant BAA before processing real patient transcripts.
- **No EHR Integration:** Outputs local JSON and Markdown files; HL7/FHIR write-back is not implemented.
