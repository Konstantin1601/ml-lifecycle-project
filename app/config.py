import os
from pathlib import Path

MODEL_PATH = Path(os.getenv("MODEL_PATH", "artifacts/model/model.joblib"))
VERSION_PATH = Path(os.getenv("VERSION_PATH", "artifacts/model/version.json"))
APP_VERSION = os.getenv("APP_VERSION", "v1")