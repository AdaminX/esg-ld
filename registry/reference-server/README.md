# ESG-LD Reference Registry (Minimal)

This is a tiny reference server to demonstrate the ESG-LD registry API shape.
It is intentionally minimal (not production-ready).

## Run

From this directory:

```bash
pip install -r requirements.txt
uvicorn app:app --reload --port 8080
```

## Endpoints

* `GET /health`
* `GET /claims?org=&topic=&period_start=&period_end=`
* `GET /claims/{id}`
* `POST /claims`
* `GET /evidence/{id}`
* `POST /evidence`
* `GET /provenance/{id}`
* `POST /provenance`

## Try it quickly

```bash
curl -s http://localhost:8080/health | jq .
curl -s "http://localhost:8080/claims?topic=E.S1.GHG.Scope1" | jq .
```

## Data

This server loads objects from `./data/*.json` on startup:

* `claims.json`
* `evidence.json`
* `provenance.json`

Edit those files and restart the server.
