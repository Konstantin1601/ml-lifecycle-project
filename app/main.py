import json
import logging
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.config import APP_VERSION
from app.model import load_model, load_version

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("routing_service")

app = FastAPI(title="Routing Service")


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


class PredictResponse(BaseModel):
    request_id: str
    label: str
    version: str
    latency_ms: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/version")
def version():
    info = load_version()
    return {"app_version": APP_VERSION, "model_version": info.get("version", "unknown"), "best_model": info.get("best_model")}


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="text must not be empty")

    request_id = str(uuid.uuid4())
    start = time.time()
    try:
        model = load_model()
        label = model.predict([text])[0]
    except Exception as e:
        logger.exception("prediction error request_id=%s", request_id)
        raise HTTPException(status_code=500, detail="model error")

    latency_ms = round((time.time() - start) * 1000, 2)
    info = load_version()
    model_version = info.get("version", "unknown")

    logger.info(json.dumps({
        "request_id": request_id,
        "version": model_version,
        "label": label,
        "latency_ms": latency_ms,
        "text_len": len(text),
        "status": "ok",
    }, ensure_ascii=False))

    return PredictResponse(
        request_id=request_id,
        label=label,
        version=model_version,
        latency_ms=latency_ms,
    )