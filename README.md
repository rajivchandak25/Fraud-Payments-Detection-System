# Fraud Detection API

Real-time fraud detection service built with FastAPI, serving a tuned XGBoost
classifier trained on the PaySim synthetic financial transactions dataset.

## Project structure

```
fraud_api/
├── .github/workflows/ci.yml         # test + docker-build on every push/PR
├── .env.example                     # documents config vars (safe to commit)
├── .gitignore
├── app/
│   ├── __init__.py
│   ├── best_fraud_model_tuned.pkl   # trained artifact (model + scaler + encoder + threshold)
│   ├── config.py                    # paths, app metadata
│   ├── exceptions.py                # custom exception types
│   ├── logger.py                    # logging setup
│   ├── main.py                      # FastAPI app + routes
│   ├── predictor.py                 # loads model once, runs inference
│   ├── preprocess.py                # raw request -> model-ready feature vector
│   └── schemas.py                   # pydantic request/response models
├── tests/
│   ├── test_api.py                  # endpoint tests (TestClient)
│   ├── test_predictor.py            # predict() unit test
│   └── test_preprocess.py           # preprocess() unit test
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── requirements.txt                 # pinned runtime deps
└── requirements-dev.txt             # + pytest/httpx for testing
```

## Endpoints

| Method | Path        | Purpose                                    |
|--------|-------------|---------------------------------------------|
| GET    | `/`         | Basic liveness message                      |
| GET    | `/health`   | Health check (Docker/K8s probes)            |
| GET    | `/version`  | App name + version                          |
| POST   | `/predict`  | Score a transaction for fraud               |
| GET    | `/docs`     | Interactive Swagger UI                      |

### Example request

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
        "step": 10,
        "amount": 5000,
        "type": "TRANSFER",
        "oldbalanceOrg": 10000,
        "newbalanceOrig": 5000,
        "oldbalanceDest": 0,
        "newbalanceDest": 5000
      }'
```

```json
{"fraud_probability": 0.5942, "threshold": 0.9159, "prediction": "Not Fraud"}
```

`type` must be one of: `CASH_IN`, `CASH_OUT`, `PAYMENT`, `TRANSFER`, `DEBIT`.
All amount/balance fields must be `>= 0`.

## Run locally (no Docker)

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

## Run the tests

```bash
python -m pytest tests/ -v
```
(Run from the `fraud_api/` root so the `app` package is importable.)

## Build & run with Docker

```bash
docker build -t fraud-detection-api .
docker run -p 8000:8000 fraud-detection-api
```

or with Docker Compose:

```bash
docker compose up --build
```

Then visit `http://localhost:8000/docs`.

## Configuration & secrets

All config lives in `app/config.py` as a `pydantic-settings` `Settings`
object, sourced from environment variables (with a `.env` file as a local
convenience). Nothing is hardcoded.

```bash
cp .env.example .env   # local dev only — .env is gitignored, never committed
```

| Variable      | Default                     | Notes                                    |
|---------------|------------------------------|-------------------------------------------|
| `ENVIRONMENT` | `development`                | `development` / `staging` / `production`  |
| `LOG_LEVEL`   | `INFO`                       | Standard Python logging levels            |
| `MODEL_PATH`  | `app/best_fraud_model_tuned.pkl` | Override to point at a different artifact |
| `API_KEY`     | unset                        | Reserved for the upcoming auth step       |

In Docker/AWS, none of this comes from `.env` — real environment variables
are injected by `docker run -e`, the `docker-compose.yml` `environment:`
block, or (later) the ECS task definition / Secrets Manager. `.env` never
gets copied into the image (see `.dockerignore`).

## CI

`.github/workflows/ci.yml` runs on every push/PR to `main`:
1. **test** — installs `requirements-dev.txt`, runs the full `pytest` suite.
2. **docker-build** — only runs if `test` passes; builds the image to catch
   Dockerfile breakage before it reaches anyone.

This is CI (integration verification) only — no deployment step yet. Once
the AWS side exists, a `deploy` job gets added that runs after
`docker-build` on pushes to `main`.

To activate it: push this repo to GitHub. No extra setup needed — the
workflow runs automatically.

## What was fixed to make this deployable

- **`main.py` only caught `ValueError`, but `predictor.py` only ever raises
  `PredictionError`.** Any real failure (bad model input, inference error)
  was falling through as an unhandled 500 instead of a clean error response.
  Fixed to catch `PredictionError`/`PreprocessingError` and return HTTP 400
  with the actual message.
- **Added `/health` and `/version` endpoints** — the response schemas already
  existed in `schemas.py` but weren't wired up. `/health` is used by the
  Docker `HEALTHCHECK`.
- **Added input validation** (`ge=0`) on amount/balance fields so obviously
  invalid transactions are rejected with a 422 before reaching the model.
- **`logger.py`** now respects `LOG_LEVEL` from `config.py` instead of a
  hardcoded value.
- **Re-serialized the model artifact** with the exact library versions
  pinned in `requirements.txt` (it was originally pickled with an older
  xgboost, which threw a cross-version compatibility warning on load).
- **Wrote real test cases in `test_api.py`**, which previously only set up
  a `TestClient` with no test functions.
- Added `Dockerfile`, `.dockerignore`, `docker-compose.yml`, and pinned
  `requirements.txt` / `requirements-dev.txt`, all verified by actually
  installing into a clean virtual environment and running the exact
  container command end-to-end.

## Notes

- The model artifact is baked into the image at build time (`app/` is
  copied wholesale). If you retrain, just replace
  `app/best_fraud_model_tuned.pkl` and rebuild.
- `PORT` is configurable via env var (defaults to `8000`) — set it if your
  deployment platform requires a specific port.
