# ESG-LD Canonicalization v1.0

## Purpose
ESG-LD signatures must be computed over a deterministic byte representation of a JSON object.
Without canonicalization, innocuous formatting differences (whitespace, key order, etc.) break verification.

## Normative requirement
Implementations that sign or verify ESG-LD objects MUST canonicalize JSON using:

- **RFC 8785 — JSON Canonicalization Scheme (JCS)**

The signature MUST be computed over:
- UTF-8 encoded canonical JSON bytes of the object being signed.

## What is signed
For ESG-LD v1.0:
- The signature covers the entire Claim object **excluding** the `signature` field itself.

In other words:
1. Remove `signature` if present
2. Canonicalize (RFC 8785 JCS)
3. Sign the resulting UTF-8 bytes

## Notes on numbers
RFC 8785 defines strict rules for number representation.

To minimize cross-language edge cases in early implementations, signers SHOULD prefer:
- integers (e.g., 8421)
- or strings (e.g., "8421.00")
for `value` when high precision decimals are required.

## Reference tooling
The v0.1.x reference tools in this repository implement a "JCS-compatible subset" sufficient for most
ESG-LD objects, but full RFC 8785 compliance may require dedicated libraries in each language.
The canonicalization rule in the spec remains RFC 8785.
