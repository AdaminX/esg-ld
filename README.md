# ESG-LD (ESG Linked Data Claims)

**ESG-LD is a minimal, open protocol for expressing ESG metrics as verifiable claims.**
Instead of publishing ESG as narrative reports, ESG-LD publishes **Claims** that can be linked to:
- **Evidence** (inputs, hashed for integrity),
- **Method** (how it was computed),
- **Provenance** (who asserted it, when, and with what assurance).

This repo contains:
- a compact specification (`/spec`)
- JSON Schemas for validation (`/schema`)
- real-world style examples (`/examples`)

## Why ESG-LD exists

Most ESG data today is hard to compare and hard to trust:
- unclear boundaries and methods
- unverifiable inputs
- weak provenance
- reports locked in PDFs

ESG-LD makes ESG data:
- machine-readable
- auditable
- privacy-preserving (evidence can be private)
- framework-agnostic (GRI/ISSB/CSRD can map to it, not own it)

## Core objects

- **Claim**: the assertion (value + context)
- **Evidence**: references to inputs (URIs + hashes)
- **Provenance**: accountability (who asserted, reviews, assurance)

## Quick start

Validate examples with any JSON Schema validator using files in `/schema`.

- Claim schema: `schema/esg-ld-claim.schema.json`
- Evidence schema: `schema/esg-ld-evidence.schema.json`
- Provenance schema: `schema/esg-ld-provenance.schema.json`

### CLI verifier

Install dependency:

- `pip install jsonschema`

Run:

- `python3 tools/esgld.py examples/claim-scope1.json examples/evidence-energy-pack.json examples/provenance-limited-assurance.json -v`

### Reference server

```bash
cd registry/reference-server
pip install -r requirements.txt
uvicorn app:app --reload --port 8080
```

## Versioning

This repository follows semantic versioning for the spec and schemas:
- `v1.0` = first stable spec set

## Non-goals

ESG-LD does **not**:
- score companies
- certify compliance
- rank or benchmark
- mandate a reporting framework
- use blockchain

It provides a neutral substrate for verifiable ESG data exchange.

## Contributing

See `CONTRIBUTING.md`. The project is intentionally small; proposals should preserve simplicity.

## License

MIT (see `LICENSE`).
