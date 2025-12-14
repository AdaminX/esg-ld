#!/usr/bin/env python3
"""
Sign an ESG-LD Claim using Ed25519.

Input:
- claim JSON file
- key JSON file produced by esgld_keygen.py

Output:
- writes a new claim file (or overwrites with --in-place)
- adds/updates `signature` field in the format:

  "ed25519:<key_id>:<base64_signature>"

Signing procedure (v0.1.x tools):
- remove "signature" field if present
- canonicalize JSON in a deterministic way (JCS-like subset)
- sign UTF-8 bytes using Ed25519

Spec requirement remains RFC 8785 JCS; tooling is designed to be stable and practical.
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
from typing import Any, Dict

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization
except ImportError:
    Ed25519PrivateKey = None


def load_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, obj: Any) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def b64(b: bytes) -> str:
    return base64.b64encode(b).decode("ascii")


def canonicalize_jcs_subset(obj: Any) -> bytes:
    """
    Deterministic JSON serialization:
    - sort keys
    - minimal separators
    - UTF-8
    - disallow NaN/Infinity
    This is compatible with many JCS expectations for typical ESG-LD objects.
    """
    s = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return s.encode("utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(prog="esgld_sign", description="Sign an ESG-LD Claim (Ed25519)")
    ap.add_argument("claim", help="Path to Claim JSON file")
    ap.add_argument("--key", required=True, help="Path to key JSON file (from esgld_keygen.py)")
    ap.add_argument("--out", default=None, help="Output file path (default: <claim>.signed.json)")
    ap.add_argument("--in-place", action="store_true", help="Overwrite the input claim file")
    args = ap.parse_args()

    if Ed25519PrivateKey is None:
        print("Missing dependency: cryptography\nInstall: pip install cryptography", file=sys.stderr)
        return 2

    claim = load_json(args.claim)
    if not isinstance(claim, dict):
        print("Claim JSON must be an object", file=sys.stderr)
        return 2
    if claim.get("type") != "Claim":
        print("Input is not a Claim (type != 'Claim')", file=sys.stderr)
        return 2

    key = load_json(args.key)
    if not isinstance(key, dict):
        print("Key JSON must be an object", file=sys.stderr)
        return 2

    key_id = key.get("key_id")
    priv_b64 = key.get("private_key_b64")
    if not isinstance(key_id, str) or not key_id:
        print("Key file missing key_id", file=sys.stderr)
        return 2
    if not isinstance(priv_b64, str) or not priv_b64:
        print("Key file missing private_key_b64", file=sys.stderr)
        return 2

    priv_raw = base64.b64decode(priv_b64)
    priv = Ed25519PrivateKey.from_private_bytes(priv_raw)

    # Remove signature for signing
    unsigned = dict(claim)
    unsigned.pop("signature", None)

    payload = canonicalize_jcs_subset(unsigned)
    sig = priv.sign(payload)
    sig_b64 = b64(sig)

    claim["signature"] = f"ed25519:{key_id}:{sig_b64}"

    if args.in_place:
        out_path = args.claim
    else:
        out_path = args.out or (args.claim.rsplit(".json", 1)[0] + ".signed.json")

    save_json(out_path, claim)
    print(f"Signed claim written: {out_path}")
    print(f"signature: ed25519:{key_id}:<...>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
