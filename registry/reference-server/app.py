from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from storage import load_all, index_by_id, filter_claims

app = FastAPI(
    title="ESG-LD Reference Registry (Minimal)",
    version="0.1.3",
    description=(
        "A minimal reference server for publishing/querying ESG-LD objects.\n"
        "This is intentionally simple and not a production-grade registry.\n"
        "It demonstrates the API shape and object handling."
    ),
)

# In-memory store for reference server (loaded from JSON files at startup)
CLAIMS: List[Dict[str, Any]] = []
EVIDENCE: List[Dict[str, Any]] = []
PROVENANCE: List[Dict[str, Any]] = []

IDX_CLAIMS: Dict[str, Dict[str, Any]] = {}
IDX_EVIDENCE: Dict[str, Dict[str, Any]] = {}
IDX_PROV: Dict[str, Dict[str, Any]] = {}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def rebuild_indexes() -> None:
    global IDX_CLAIMS, IDX_EVIDENCE, IDX_PROV
    IDX_CLAIMS = index_by_id(CLAIMS)
    IDX_EVIDENCE = index_by_id(EVIDENCE)
    IDX_PROV = index_by_id(PROVENANCE)


@app.on_event("startup")
def startup() -> None:
    global CLAIMS, EVIDENCE, PROVENANCE
    CLAIMS, EVIDENCE, PROVENANCE = load_all()
    rebuild_indexes()


@app.get("/health")
def health() -> Dict[str, Any]:
    return {
        "ok": True,
        "time": now_iso(),
        "counts": {
            "claims": len(CLAIMS),
            "evidence": len(EVIDENCE),
            "provenance": len(PROVENANCE),
        },
    }


# ---- Claims ----

@app.get("/claims")
def get_claims(
    org: Optional[str] = Query(default=None),
    topic: Optional[str] = Query(default=None),
    period_start: Optional[str] = Query(default=None, description="YYYY-MM-DD"),
    period_end: Optional[str] = Query(default=None, description="YYYY-MM-DD"),
    limit: int = Query(default=50, ge=1, le=500),
    cursor: Optional[str] = Query(default=None, description="Not implemented in reference server"),
) -> Dict[str, Any]:
    # cursor not implemented: this is a minimal server
    results = filter_claims(CLAIMS, org=org, topic=topic, period_start=period_start, period_end=period_end)
    return {"items": results[:limit], "next_cursor": None}


@app.get("/claims/{claim_id}")
def get_claim_by_id(claim_id: str) -> Dict[str, Any]:
    c = IDX_CLAIMS.get(claim_id)
    if not c:
        raise HTTPException(status_code=404, detail="Claim not found")
    return c


@app.post("/claims", status_code=201)
def post_claim(claim: Dict[str, Any]) -> JSONResponse:
    # Minimal validation: we accept the object if it looks like a Claim and has an id.
    if claim.get("type") != "Claim":
        raise HTTPException(status_code=400, detail="Body must be an ESG-LD Claim (type=Claim)")
    cid = claim.get("id")
    if not isinstance(cid, str) or not cid:
        raise HTTPException(status_code=400, detail="Claim.id is required")

    # Immutability policy in reference server:
    # - if ID exists already, reject (immutable)
    if cid in IDX_CLAIMS:
        raise HTTPException(status_code=409, detail="Claim.id already exists (immutable store)")

    CLAIMS.append(claim)
    rebuild_indexes()

    receipt = {"id": cid, "stored_at": now_iso(), "digest": None, "supersedes": claim.get("supersedes")}
    return JSONResponse(content=receipt, status_code=201, media_type="application/esg-ld+json")


# ---- Evidence ----

@app.get("/evidence/{evidence_id}")
def get_evidence_by_id(evidence_id: str) -> Dict[str, Any]:
    e = IDX_EVIDENCE.get(evidence_id)
    if not e:
        raise HTTPException(status_code=404, detail="Evidence not found")
    return e


@app.post("/evidence", status_code=201)
def post_evidence(evidence: Dict[str, Any]) -> JSONResponse:
    if evidence.get("type") != "Evidence":
        raise HTTPException(status_code=400, detail="Body must be an ESG-LD Evidence (type=Evidence)")
    eid = evidence.get("id")
    if not isinstance(eid, str) or not eid:
        raise HTTPException(status_code=400, detail="Evidence.id is required")
    if eid in IDX_EVIDENCE:
        raise HTTPException(status_code=409, detail="Evidence.id already exists (immutable store)")

    EVIDENCE.append(evidence)
    rebuild_indexes()

    receipt = {"id": eid, "stored_at": now_iso(), "digest": None}
    return JSONResponse(content=receipt, status_code=201, media_type="application/esg-ld+json")


# ---- Provenance ----

@app.get("/provenance/{prov_id}")
def get_provenance_by_id(prov_id: str) -> Dict[str, Any]:
    p = IDX_PROV.get(prov_id)
    if not p:
        raise HTTPException(status_code=404, detail="Provenance not found")
    return p


@app.post("/provenance", status_code=201)
def post_provenance(prov: Dict[str, Any]) -> JSONResponse:
    if prov.get("type") != "Provenance":
        raise HTTPException(status_code=400, detail="Body must be an ESG-LD Provenance (type=Provenance)")
    pid = prov.get("id")
    if not isinstance(pid, str) or not pid:
        raise HTTPException(status_code=400, detail="Provenance.id is required")
    if pid in IDX_PROV:
        raise HTTPException(status_code=409, detail="Provenance.id already exists (immutable store)")

    PROVENANCE.append(prov)
    rebuild_indexes()

    receipt = {"id": pid, "stored_at": now_iso(), "digest": None}
    return JSONResponse(content=receipt, status_code=201, media_type="application/esg-ld+json")
