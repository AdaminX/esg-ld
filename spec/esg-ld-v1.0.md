# ESG-LD v1.0 — ESG Linked Data Claims

## 1. Overview
ESG-LD defines a minimal data model for expressing ESG metrics as verifiable **Claims** linked to **Evidence** and **Provenance**.

### Goals
- verifiable, auditable ESG assertions
- privacy-preserving evidence references
- framework-agnostic interoperability
- incremental adoption

### Non-goals
- ESG scoring, ranking, certification
- mandated frameworks or ontologies
- blockchain/token systems

## 2. Core Objects

### 2.1 Claim (required)
A Claim is an immutable assertion about an ESG topic for an organization and period.

**Required fields**
- `type` = "Claim"
- `id`
- `org`
- `period.start`, `period.end`
- `topic`
- `value`
- `unit`
- `method`
- `provenance`
- `issued_at`

**Recommended fields**
- `evidence[]`
- `quality.confidence` (0..1)
- `quality.uncertainty` (0..1)
- `boundary` (scope, consolidation, geography)
- `signature`

### 2.2 Evidence (optional, strongly recommended)
Evidence describes the inputs used to support one or more Claims. Evidence items should be hash-addressable.

**Recommended fields**
- `items[].uri`
- `items[].hash` (sha256 recommended)
- `items[].mime`
- `items[].description`

Evidence **MAY** be private. Integrity is still verifiable via hashes.

### 2.3 Provenance (required)
Provenance records accountability and assurance.

**Required fields**
- `asserted_by.role`
- `asserted_by.id`
- `asserted_at`
- `assurance_level`

**Optional fields**
- `reviewed_by[]`
- `controls[]`

## 3. Immutability and Corrections

Claims MUST be immutable. Corrections MUST be published as a new Claim with:
- `supersedes` referencing the previous claim `id`

## 4. Identifiers
Identifiers SHOULD be stable URNs.
Suggested patterns:
- `urn:esgld:claim:{org}:{period}:{topic}`
- `urn:esgld:evidence:{org}:{name}:{period}`
- `urn:esgld:prov:{org}:{period}`

Organizations SHOULD use a stable identifier such as:
- LEI: `lei:...`
- DID: `did:...`

## 5. Topics
Topics are stable strings described in `topics-v1.0.md`.

## 6. Methods
`method` is an identifier to a method definition (internal or public). Method definitions are outside the core spec but encouraged.

## 7. Security
Signing and canonicalization guidance is in `security-model-v1.0.md`.
