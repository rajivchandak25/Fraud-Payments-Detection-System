from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .schemas import (
    Transaction,
    PredictionResponse,
    HealthResponse,
    VersionResponse,
)
from .predictor import predict, model
from .exceptions import PredictionError, PreprocessingError
from .logger import logger

app = FastAPI(
    title=settings.app_name,
    description=settings.api_description,
    version=settings.api_version,
)

STATIC_DIR = Path(__file__).parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", tags=["General"], response_class=FileResponse)
def home():
    """Serves the frontend interactive UI."""
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "Fraud Detection API is Running"}



@app.get("/health", response_model=HealthResponse, tags=["General"])
def health():
    """
    Health check endpoint for Docker/Kubernetes probes.
    """
    return HealthResponse(
        status="ok",
        model_loaded=model is not None,
        version=settings.api_version,
    )


@app.get("/version", response_model=VersionResponse, tags=["General"])
def version():
    """Returns API name and version metadata."""
    return VersionResponse(
        app_name=settings.app_name,
        version=settings.api_version,
    )


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
def predict_transaction(transaction: Transaction):
    """
    Predict whether a transaction is fraudulent.

    Returns the fraud probability, the decision threshold used,
    and the final Fraud / Not Fraud verdict.
    """

    try:
        return predict(transaction)

    except (PredictionError, PreprocessingError) as e:
        # Raised by predictor.py / preprocess.py for bad input data
        # or inference failures. Treated as a client-side error since
        # it stems from the submitted transaction.
        logger.error(f"Prediction request rejected: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
