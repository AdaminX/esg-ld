#!/usr/bin/env python3
"""
Generate an Ed25519 keypair for ESG-LD signing.

Outputs a JSON file containing:
- key_id (string)
- alg ("Ed25519")
- public_key_b64
- private_key_b64

Security note:
- Keep the private key secret.
- Do NOT commit private keys to GitHub.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import secrets
import sys

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization
except ImportError:
    Ed25519PrivateKey = None


def b64(b: bytes) -> str:
    return base64.b64encode(b).decode("ascii")


def main() -> int:
    ap = argparse.ArgumentParser(prog="esgld_keygen", description="Generate Ed25519 keypair (JSON output)")
    ap.add_argument("--out", required=True, help="Output key file path (JSON).")
    ap.add_argument("--key-id", default=None, help="Optional key id (defaults to random).")
    args = ap.parse_args()

    if Ed25519PrivateKey is None:
        print("Missing dependency: cryptography\nInstall: pip install cryptography", file=sys.stderr)
        return 2

    key_id = args.key_id or f"key-{secrets.token_hex(8)}"

    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()

    priv_raw = priv.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    pub_raw = pub.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )

    out = {
        "key_id": key_id,
        "alg": "Ed25519",
        "public_key_b64": b64(pub_raw),
        "private_key_b64": b64(priv_raw),
    }

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    print(f"Wrote key file: {args.out}")
    print(f"key_id: {key_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
