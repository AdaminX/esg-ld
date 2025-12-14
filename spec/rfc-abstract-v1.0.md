# ESG-LD v1.0 — Abstract & Rationale (RFC-style)

## Abstract
ESG-LD defines a minimal, framework-agnostic data model for expressing ESG metrics as verifiable **Claims**
linked to **Evidence** and **Provenance**. ESG-LD enables ESG data to be exchanged as machine-readable objects
that can be audited, compared, and archived without relying on narrative reports or opaque vendor formats.
ESG-LD is intentionally small: it does not score, rank, certify, or mandate reporting frameworks. It provides
a neutral substrate for verifiable ESG assertions.

## Problem
ESG disclosures are widely produced but difficult to trust and difficult to compare because:
- boundaries and calculation methods are often unclear or inconsistent,
- source inputs are rarely linked or verifiable,
- provenance (accountability and assurance) is inconsistent,
- data is frequently trapped in PDFs or proprietary platforms.

These conditions create high friction for auditors, regulators, investors, and customers.

## Approach
ESG-LD treats each ESG datapoint as a **Claim**:
- a specific assertion (value + unit + period + topic),
- optionally linked to **Evidence** (inputs referenced by URIs and bound by hashes),
- linked to **Provenance** (who asserted it, when, and what assurance applies),
- optionally signed using modern cryptography for tamper detection.

ESG-LD is designed to be adopted incrementally:
- a simple spreadsheet export can be expressed as Claims on day one,
- Evidence hashing and signatures can be added as maturity increases,
- verification can be performed offline without network access.

## Non-Goals
ESG-LD does not attempt to:
- define “goodness” or moral scoring,
- create universal ESG ontologies,
- mandate particular frameworks (GRI/ISSB/CSRD/TCFD),
- build a centralized registry requirement,
- use blockchain or token-based systems.

## Design Principles
- **Claims over reports**: publish auditable assertions rather than narratives.
- **Evidence-first**: link to inputs; hashes bind integrity even if inputs are private.
- **Accountability**: provenance is explicit; assurance is described, not implied.
- **Privacy by default**: evidence can remain private while remaining integrity-verifiable.
- **Boring by design**: JSON + REST + hashes + signatures; easy to implement anywhere.

## Expected Outcomes
If widely adopted, ESG-LD:
- reduces verification cost by standardizing what must be shown to support a claim,
- enables continuous ESG disclosures with preserved audit trails,
- makes methodological differences explicit, reducing apples-to-oranges comparisons,
- discourages greenwashing by making unsupported claims visibly low-quality.
