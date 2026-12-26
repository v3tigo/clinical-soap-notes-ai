from __future__ import annotations

from soap_notes.generator import SOAPGenerator


def test_dry_run_soap_requires_signoff() -> None:
    gen = SOAPGenerator(dry_run=True)
    env = gen.generate("ENC-1", "Patient has a 3-day cough. Vitals normal.")
    assert env.soap.requires_clinician_signoff is True
    assert len(env.soap.plan) >= 1
    assert env.soap.patient_after_visit_summary
