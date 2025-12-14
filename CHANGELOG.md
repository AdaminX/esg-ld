# Changelog

## v0.1.3
- Add RFC-style abstract & rationale (spec/rfc-abstract-v1.0.md)
- Add minimal FastAPI reference registry server (registry/reference-server/)
- Seed reference server with example data objects

## v0.1.2
- Specify canonicalization (RFC 8785 JCS) in spec
- Add Ed25519 key generation tool (tools/esgld_keygen.py)
- Add Claim signing tool (tools/esgld_sign.py)
- Add signature verification tool (tools/esgld_verify_sig.py)
- Optional signature verification support in tools/esgld.py via --key

## v0.1.1
- Add minimal CLI verifier (tools/esgld.py)
- Add OpenAPI reference for optional Claim Registry (registry/openapi.yaml)

## v0.1.0
- Initial publication of ESG-LD repository
- Draft specification set (v1.0 documents)
- JSON Schemas for Claim, Evidence, Provenance
- Example objects and governance docs
