import json
import shutil
from pathlib import Path

import pandas as pd
from joblib import dump

from pipeline.evaluate import build_baseline, build_candidate


def main():
    summary = json.loads(Path("artifacts/reports/summary.json").read_text(encoding="utf-8"))
    best_name = summary["best"]

    df = pd.read_csv("artifacts/data/train.csv")
    builder = build_candidate if best_name == "candidate" else build_baseline
    model = builder()
    model.fit(df["text"], df["label"])

    out_dir = Path("artifacts/model")
    out_dir.mkdir(parents=True, exist_ok=True)
    dump(model, out_dir / "model.joblib")

    version = {
        "version": "v1",
        "best_model": best_name,
        "metrics": summary["results"][best_name]["metrics"],
    }
    (out_dir / "version.json").write_text(json.dumps(version, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"published {best_name} -> {out_dir}")


if __name__ == "__main__":
    main()