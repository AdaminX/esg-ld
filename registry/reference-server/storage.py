from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Tuple

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def _load(path: str) -> List[Dict[str, Any]]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return [x for x in data if isinstance(x, dict)]
    return []


def load_all() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    claims = _load(os.path.join(DATA_DIR, "claims.json"))
    evidence = _load(os.path.join(DATA_DIR, "evidence.json"))
    provenance = _load(os.path.join(DATA_DIR, "provenance.json"))
    return claims, evidence, provenance


def index_by_id(items: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for it in items:
        _id = it.get("id")
        if isinstance(_id, str) and _id:
            out[_id] = it
    return out


def filter_claims(
    claims: List[Dict[str, Any]],
    org: Optional[str] = None,
    topic: Optional[str] = None,
    period_start: Optional[str] = None,
    period_end: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Very simple filtering:
    - org exact match
    - topic exact match
    - period overlap check (string ISO dates, YYYY-MM-DD)
    """
    def overlaps(c: Dict[str, Any]) -> bool:
        p = c.get("period") or {}
        start = p.get("start")
        end = p.get("end")
        if not isinstance(start, str) or not isinstance(end, str):
            return False

        # If query doesn't specify boundaries, accept.
        if period_start is None and period_end is None:
            return True

        qs = period_start or "0000-01-01"
        qe = period_end or "9999-12-31"

        # Overlap if not (claim ends before query starts OR claim starts after query ends)
        return not (end < qs or start > qe)

    out = []
    for c in claims:
        if not isinstance(c, dict):
            continue
        if c.get("type") != "Claim":
            continue
        if org is not None and c.get("org") != org:
            continue
        if topic is not None and c.get("topic") != topic:
            continue
        if not overlaps(c):
            continue
        out.append(c)
    return out
