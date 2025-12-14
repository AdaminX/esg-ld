#!/usr/bin/env python3
"""
ESG-LD CLI (v0.1.x) — minimal verifier

What it does (offline, no network):
- loads ESG-LD JSON objects (Claim/Evidence/Provenance)
- validates them against the local JSON Schemas in ./schema/
- performs basic integrity checks:
  - Evidence item hash formatting (sha256:...)
  - Evidence file hashing for local file paths (optional)
  - Claim references (evidence/provenance IDs present in provided bundle)
- prints a clean summary and exits non-zero on failure

What it does NOT do yet:
- signature verification (planned for v0.1.2+)
- remote URI fetching (deliberately avoided)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import hashlib
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
import base64

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
except ImportError:
    Ed25519PublicKey = None

# jsonschema is a common dependency. If it's missing, we show a friendly error.
try:
    import jsonschema
except ImportError:
    jsonschema = None


SCHEMA_FILES = {
    "Claim": "esg-ld-claim.schema.json",
    "Evidence": "esg-ld-evidence.schema.json",
    "Provenance": "esg-ld-provenance.schema.json",
}


@dataclass
class CheckResult:
    ok: bool
    warnings: List[str]
    errors: List[str]


def eprint(*args: Any) -> None:
    print(*args, file=sys.stderr)


def load_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def canonicalize_jcs_subset(obj: Any) -> bytes:
    s = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return s.encode("utf-8")


def verify_claim_signature_if_possible(claim: Dict[str, Any], key_obj: Optional[Dict[str, Any]]) -> CheckResult:
    warnings: List[str] = []
    errors: List[str] = []

    sig_str = claim.get("signature")
    if sig_str is None:
        return CheckResult(ok=True, warnings=["Claim.signature is absent (allowed)."], errors=[])
    if not isinstance(sig_str, str) or not sig_str:
        return CheckResult(ok=False, warnings=[], errors=["Claim.signature must be a non-empty string if present."])

    if key_obj is None:
        return CheckResult(ok=True, warnings=["Signature present but no --key provided; skipped verification."], errors=[])

    if Ed25519PublicKey is None:
        return CheckResult(ok=False, warnings=[], errors=["cryptography missing; cannot verify verification."])

    parts = sig_str.split(":")
    if len(parts) < 3 or parts[0].lower() != "ed25519":
        return CheckResult(ok=False, warnings=[], errors=["Unsupported/invalid signature format."])

    sig_b64 = ":".join(parts[2:])
    pub_b64 = key_obj.get("public_key_b64")
    if not isinstance(pub_b64, str) or not pub_b64:
        return CheckResult(ok=False, warnings=[], errors=["Key JSON missing public_key_b64."])

    try:
        pub_raw = base64.b64decode(pub_b64)
        sig = base64.b64decode(sig_b64)
        pub = Ed25519PublicKey.from_public_bytes(pub_raw)
    except Exception as ex:
        return CheckResult(ok=False, warnings=[], errors=[f"Failed to parse key/signature: {ex}"])

    unsigned = dict(claim)
    unsigned.pop("signature", None)
    payload = canonicalize_jcs_subset(unsigned)

    try:
        pub.verify(sig, payload)
        return CheckResult(ok=True, warnings=["Signature verified (Ed25519)."], errors=[])
    except InvalidSignature:
        return CheckResult(ok=False, warnings=[], errors=["Signature invalid (Ed25519)."])


def schema_dir_from_this_file() -> str:
    # repo layout: tools/esgld.py and schema/*.json
    here = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.abspath(os.path.join(here, ".."))
    return os.path.join(repo_root, "schema")


def load_schema(schema_dir: str, schema_filename: str) -> Dict[str, Any]:
    path = os.path.join(schema_dir, schema_filename)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Schema not found: {path}")
    return load_json(path)


def validate_with_schema(obj: Dict[str, Any], schema: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Returns (ok, errors[])
    """
    if jsonschema is None:
        return (False, ["Python dependency missing: jsonschema. Install with: pip install jsonschema"])
    validator = jsonschema.Draft202012Validator(schema)
    errors = []
    for err in sorted(validator.iter_errors(obj), key=str):
        # concise path output
        path = ".".join([str(p) for p in err.path]) if err.path else "<root>"
        errors.append(f"{path}: {err.message}")
    return (len(errors) == 0, errors)


def type_of(obj: Dict[str, Any]) -> str:
    t = obj.get("type", "")
    if not isinstance(t, str):
        return ""
    return t


def index_bundle(objects: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Build an id->object map for cross-reference checks.
    """
    m: Dict[str, Dict[str, Any]] = {}
    for o in objects:
        oid = o.get("id")
        if isinstance(oid, str) and oid:
            m[oid] = o
    return m


def looks_like_sha256(h: str) -> bool:
    if not isinstance(h, str):
        return False
    if not h.startswith("sha256:"):
        return False
    hexpart = h.split("sha256:", 1)[1]
    if len(hexpart) < 16:
        return False
    try:
        int(hexpart, 16)
        return True
    except ValueError:
        return False


def check_claim_refs(claim: Dict[str, Any], bundle_index: Dict[str, Dict[str, Any]]) -> CheckResult:
    warnings: List[str] = []
    errors: List[str] = []

    evidence_ids = claim.get("evidence", [])
    if evidence_ids is not None and not isinstance(evidence_ids, list):
        errors.append("Claim.evidence must be an array of strings if present.")
    else:
        for eid in evidence_ids or []:
            if not isinstance(eid, str):
                errors.append("Claim.evidence contains a non-string id.")
                continue
            if eid not in bundle_index:
                warnings.append(f"Evidence referenced but not provided in bundle: {eid}")

    prov_id = claim.get("provenance")
    if isinstance(prov_id, str) and prov_id:
        if prov_id not in bundle_index:
            warnings.append(f"Provenance referenced but not provided in bundle: {prov_id}")
    else:
        errors.append("Claim.provenance is required and must be a string.")

    supersedes = claim.get("supersedes")
    if supersedes is not None:
        if not isinstance(supersedes, str) or not supersedes:
            errors.append("Claim.supersedes must be a non-empty string if present.")
        elif supersedes not in bundle_index:
            warnings.append(f"Claim.supersedes referenced but not provided in bundle: {supersedes}")

    sig = claim.get("signature")
    if sig is None:
        warnings.append("Claim.signature is absent (allowed).")
    else:
        if not isinstance(sig, str) or not sig:
            errors.append("Claim.signature must be a non-empty string if present.")

    ok = (len(errors) == 0)
    return CheckResult(ok=ok, warnings=warnings, errors=errors)


def check_evidence_integrity(evidence: Dict[str, Any], verify_files: bool) -> CheckResult:
    warnings: List[str] = []
    errors: List[str] = []

    items = evidence.get("items", [])
    if not isinstance(items, list) or len(items) == 0:
        errors.append("Evidence.items must be a non-empty array.")
        return CheckResult(ok=False, warnings=warnings, errors=errors)

    for i, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f"Evidence.items[{i}] must be an object.")
            continue
        uri = item.get("uri")
        h = item.get("hash")
        if not isinstance(uri, str) or not uri:
            errors.append(f"Evidence.items[{i}].uri must be a non-empty string.")
        if not isinstance(h, str) or not h:
            errors.append(f"Evidence.items[{i}].hash must be a non-empty string.")
        elif not looks_like_sha256(h):
            errors.append(f"Evidence.items[{i}].hash must look like sha256:<hex>")

        # Optional: if verify_files is enabled and uri is a local file, hash it.
        if verify_files and isinstance(uri, str):
            local_path = None

            # Accept: file:/abs/path, file:///abs/path, ./relative, /abs
            if uri.startswith("file://"):
                # file:///abs/path or file://localhost/abs/path - we keep it simple
                local_path = uri.replace("file://", "", 1)
                if local_path.startswith("/localhost/"):
                    local_path = local_path.replace("/localhost/", "/", 1)
            elif uri.startswith("/") or uri.startswith("./") or uri.startswith("../"):
                local_path = uri

            if local_path:
                local_path = os.path.abspath(local_path)
                if not os.path.exists(local_path):
                    warnings.append(f"Local evidence file not found for hashing: {local_path}")
                else:
                    computed = sha256_file(local_path)
                    if isinstance(h, str) and looks_like_sha256(h) and computed.lower() != h.lower():
                        errors.append(
                            f"Evidence hash mismatch for {local_path}: expected {h}, computed {computed}"
                        )

    ok = (len(errors) == 0)
    return CheckResult(ok=ok, warnings=warnings, errors=errors)


def print_result(title: str, result: CheckResult, verbose: bool) -> None:
    status = "OK" if result.ok else "FAIL"
    print(f"{title}: {status}")
    if verbose or (not result.ok):
        for w in result.warnings:
            print(f"  [warn] {w}")
        for e in result.errors:
            print(f"  [err ] {e}")


def main() -> int:
    ap = argparse.ArgumentParser(
        prog="esgld",
        description="ESG-LD verifier (schemas + basic integrity checks)",
    )
    ap.add_argument("paths", nargs="+", help="JSON file(s). May be single objects or a bundle array.")
    ap.add_argument("--schema-dir", default=schema_dir_from_this_file(),
                    help="Directory containing JSON Schemas (default: ./schema)")
    ap.add_argument("--verify-files", action="store_true",
                    help="If enabled, hash local evidence files referenced via file:// or local paths.")
    ap.add_argument("--key", default=None,
                    help="Optional key JSON (public key) to verify Claim.signature (Ed25519).")
    ap.add_argument("-v", "--verbose", action="store_true", help="Verbose output.")
    args = ap.parse_args()

    schema_dir = args.schema_dir
    if not os.path.isdir(schema_dir):
        eprint(f"Schema dir not found: {schema_dir}")
        return 2

    # Load schemas
    schemas: Dict[str, Dict[str, Any]] = {}
    try:
        for typ, fn in SCHEMA_FILES.items():
            schemas[typ] = load_schema(schema_dir, fn)
    except Exception as ex:
        eprint(f"Failed to load schemas: {ex}")
        return 2

    # Load objects (support bundles: file may contain a single object OR an array of objects)
    objects: List[Dict[str, Any]] = []
    for p in args.paths:
        try:
            data = load_json(p)
        except Exception as ex:
            eprint(f"Failed to parse JSON: {p}: {ex}")
            return 2

        if isinstance(data, list):
            for item in data:
                if not isinstance(item, dict):
                    eprint(f"Bundle contains non-object item in {p}")
                    return 2
                objects.append(item)
        elif isinstance(data, dict):
            objects.append(data)
        else:
            eprint(f"Unsupported JSON root (must be object or array): {p}")
            return 2

    if len(objects) == 0:
        eprint("No ESG-LD objects loaded.")
        return 2

    key_obj = None
    if args.key:
        try:
            key_obj = load_json(args.key)
        except Exception as ex:
            eprint(f"Failed to read key JSON: {ex}")
            return 2
        if not isinstance(key_obj, dict):
            eprint("Key JSON must be an object.")
            return 2

    # Index for cross-reference checks
    idx = index_bundle(objects)

    total_errors = 0
    total_warnings = 0

    # Validate and check each object
    for obj in objects:
        typ = type_of(obj)
        oid = obj.get("id", "<no-id>")
        if typ not in schemas:
            total_errors += 1
            print(f"{typ or '<missing type>'} {oid}: FAIL")
            print("  [err ] Unknown or missing type. Expected one of: Claim, Evidence, Provenance")
            continue

        ok, errs = validate_with_schema(obj, schemas[typ])
        result = CheckResult(ok=ok, warnings=[], errors=errs)

        # Add extra checks
        if typ == "Claim":
            ref_result = check_claim_refs(obj, idx)
            result.warnings.extend(ref_result.warnings)
            result.errors.extend(ref_result.errors)
            result.ok = result.ok and ref_result.ok

            sig_result = verify_claim_signature_if_possible(obj, key_obj)
            result.warnings.extend(sig_result.warnings)
            result.errors.extend(sig_result.errors)
            result.ok = result.ok and sig_result.ok
        elif typ == "Evidence":
            ev_result = check_evidence_integrity(obj, verify_files=args.verify_files)
            result.warnings.extend(ev_result.warnings)
            result.errors.extend(ev_result.errors)
            result.ok = result.ok and ev_result.ok

        total_errors += len(result.errors)
        total_warnings += len(result.warnings)

        print_result(f"{typ} {oid}", result, verbose=args.verbose)

    # Summary
    print("")
    print(f"Summary: {len(objects)} object(s), {total_errors} error(s), {total_warnings} warning(s)")

    # Non-zero if any errors
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
