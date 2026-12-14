import json
from functools import lru_cache

import joblib

from app.config import MODEL_PATH, VERSION_PATH


@lru_cache(maxsize=1)
def load_model():
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def load_version() -> dict:
    if VERSION_PATH.exists():
        return json.loads(VERSION_PATH.read_text(encoding="utf-8"))
    return {"version": "unknown"}