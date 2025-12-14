# ESG-LD Security Model v1.0

## 1. Threat model (what we care about)
- claims being altered after publication
- evidence references being swapped
- impersonation of claim issuers
- ambiguous signing due to JSON formatting differences

## 2. Hashing
Evidence items SHOULD include:
- `hash` using `sha256:<hex>`

The hash binds the referenced material to the Evidence record even if the URI is private or access-controlled.

## 3. Signatures
Claims MAY include a `signature` field. Recommended:
- Ed25519 signatures over a canonicalized JSON representation of the Claim object.

## 4. Canonicalization
Implementations MUST define a deterministic JSON canonicalization procedure.
For v1.0, the requirement is conceptual; reference implementations may use:
- RFC 8785 (JSON Canonicalization Scheme, JCS)

## 5. Key identity
`asserted_by.id` should be a stable identifier (DID recommended). Key discovery is implementation-specific.

## 6. Supersession integrity
When `supersedes` is used, verifiers should:
- verify the new claim signature (if present)
- preserve and display both claims in audit trails
