#!/usr/bin/env python3
"""
Verify an ESG-LD Claim signature (Ed25519).

Inputs:
- claim JSON file (must have "signature" field)
- key JSON file OR public key JSON

Signature format:
  "ed25519:<key_id>:<base64_signature>"

Verification procedure (v0.1.x tools):
- parse signature
- remove "signature" field
- canonicalize (JCS-like subset)
- verify using Ed25519 public key

Exit codes:
- 0: valid
- 1: invalid signature
- 2: usage / parsing error
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
from typing import Any

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import serialization
except ImportError:
    Ed25519PublicKey = None


def load_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def canonicalize_jcs_subset(obj: Any) -> bytes:
    s = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return s.encode("utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(prog="esgld_verify_sig", description="Verify an ESG-LD Claim signature (Ed25519)")
    ap.add_argument("claim", help="Path to Claim JSON file")
    ap.add_argument("--key", required=True, help="Key JSON file (from esgld_keygen.py). Public key is sufficient.")
    args = ap.parse_args()

    if Ed25519PublicKey is None:
        print("Missing dependency: cryptography\nInstall: pip install cryptography", file=sys.stderr)
        return 2

    claim = load_json(args.claim)
    if not isinstance(claim, dict):
        print("Claim JSON must be an object", file=sys.stderr)
        return 2
    if claim.get("type") != "Claim":
        print("Input is not a Claim (type != 'Claim')", file=sys.stderr)
        return 2

    sig_str = claim.get("signature")
    if not isinstance(sig_str, str) or not sig_str:
        print("Claim.signature missing", file=sys.stderr)
        return 2

    parts = sig_str.split(":")
    if len(parts) < 3:
        print("Invalid signature format. Expected: ed25519:<key_id>:<b64sig>", file=sys.stderr)
        return 2

    alg = parts[0].lower()
    key_id = parts[1]
    sig_b64 = ":".join(parts[2:])  # allow ':' inside b64 variants (rare, but safe)

    if alg != "ed25519":
        print(f"Unsupported signature alg: {alg}", file=sys.stderr)
        return 2

    key = load_json(args.key)
    if not isinstance(key, dict):
        print("Key JSON must be an object", file=sys.stderr)
        return 2

    pub_b64 = key.get("public_key_b64")
    if not isinstance(pub_b64, str) or not pub_b64:
        print("Key file missing public_key_b64", file=sys.stderr)
        return 2

    pub_raw = base64.b64decode(pub_b64)
    pub = Ed25519PublicKey.from_public_bytes(pub_raw)

    unsigned = dict(claim)
    unsigned.pop("signature", None)

    payload = canonicalize_jcs_subset(unsigned)
    sig = base64.b64decode(sig_b64)

    try:
        pub.verify(sig, payload)
        print("OK: signature valid")
        print(f"key_id: {key_id}")
        return 0
    except InvalidSignature:
        print("FAIL: signature invalid", file=sys.stderr)
        print(f"key_id: {key_id}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
