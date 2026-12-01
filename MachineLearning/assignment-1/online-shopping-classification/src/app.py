"""Serve a fitted purchase-intention classifier through a JSON API."""

import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from time import perf_counter

import joblib
import pandas as pd
from fastapi import FastAPI, Request
from pydantic import BaseModel

from src.session import Session

MODEL_PATH = Path(__file__).resolve().parents[1] / "artifacts" / "model.joblib"
LOGGER = logging.getLogger("uvicorn.error")

class Prediction(BaseModel):
    purchase_score: float
    purchase_flag: bool
    threshold: float
    model: str
    model_version: str


@asynccontextmanager
async def lifespan(application):
    application.state.bundle = joblib.load(MODEL_PATH)
    yield


app = FastAPI(title="Online Shoppers Purchase Intention", lifespan=lifespan)


@app.middleware("http")
async def log_request(request: Request, call_next):
    started = perf_counter()
    response = await call_next(request)
    LOGGER.info(json.dumps({
        "path": request.url.path,
        "status": response.status_code,
        "latency_ms": round((perf_counter() - started) * 1000, 2),
        "outside_training_range": getattr(request.state, "outside_training_range", []),
        "unseen_categories": getattr(request.state, "unseen_categories", []),
        "purchase_flag": getattr(request.state, "purchase_flag", None),
    }))
    return response


@app.get("/health")
def health(request: Request):
    return {"status": "ok", "model_version": request.app.state.bundle["version"]}


@app.post("/predict", response_model=Prediction)
def predict(session: Session, request: Request):
    bundle = request.app.state.bundle
    values = session.model_dump()
    request.state.outside_training_range = [
        name for name, (low, high) in bundle["ranges"].items() if not low <= values[name] <= high
    ]
    request.state.unseen_categories = [
        name for name, seen in bundle["categories"].items() if values[name] not in seen
    ]
    frame = pd.DataFrame([values], columns=bundle["features"])
    score = float(bundle["pipeline"].predict_proba(frame)[0, 1])
    threshold = bundle["threshold"]
    request.state.purchase_flag = score >= threshold
    return Prediction(
        purchase_score=score,
        purchase_flag=request.state.purchase_flag,
        threshold=threshold,
        model=bundle["model"],
        model_version=bundle["version"],
    )
