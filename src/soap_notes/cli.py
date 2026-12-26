"""CLI to convert consultation transcript to JSON + Markdown SOAP note."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from soap_notes.generator import SOAPGenerator


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate structured SOAP note from transcript.")
    parser.add_argument("--input", default="samples/encounter_01.txt")
    parser.add_argument("--encounter-id", default="ENC-2026-001")
    parser.add_argument("--output-json", default="output/soap_note.json")
    parser.add_argument("--output-md", default="output/soap_note.md")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    transcript = Path(args.input).read_text(encoding="utf-8")
    gen = SOAPGenerator.from_env(force_dry_run=args.dry_run)
    env = gen.generate(args.encounter_id, transcript)

    json_path = Path(args.output_json)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(env.model_dump_json(indent=2), encoding="utf-8")

    md = (
        f"# SOAP Note — {env.encounter_id}\n\n"
        f"**Mode:** `{env.mode}` | "
        f"**Sign-off Required:** `{env.soap.requires_clinician_signoff}`\n\n"
        f"## Subjective\n{env.soap.subjective}\n\n"
        f"## Objective\n{env.soap.objective}\n\n"
        f"## Assessment\n{env.soap.assessment}\n\n"
        f"## Plan\n" + "\n".join(f"- {item}" for item in env.soap.plan) + "\n\n"
        f"## Patient After-Visit Summary\n{env.soap.patient_after_visit_summary}\n"
    )
    Path(args.output_md).write_text(md, encoding="utf-8")
    print(f"Generated SOAP note -> {args.output_json} & {args.output_md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
