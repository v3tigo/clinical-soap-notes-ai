# Healthcare AI: Clinical SOAP Notes & After-Visit Summary

Converts consultation transcripts into structured **SOAP** notes (`Subjective`, `Objective`, `Assessment`, `Plan`) plus a plain-language **Patient After-Visit Summary**, always enforcing `requires_clinician_signoff = true`.

```bash
pip install -e ".[dev]"
pytest -v
soap-generate --input samples/encounter_01.txt --dry-run
```
