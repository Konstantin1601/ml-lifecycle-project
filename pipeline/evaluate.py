import json
import os
import mlflow
import mlflow.sklearn
import pandas as pd

from pathlib import Path
from mlflow.models import infer_signature
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC
from pipeline.metrics import compute_metrics, load_eval, summarize_errors


def build_baseline() -> Pipeline:
    return Pipeline([
        ("vec", CountVectorizer()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42)),
    ])


def build_candidate() -> Pipeline:
    return Pipeline([
        ("vec", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)),
        ("clf", LinearSVC(random_state=42, dual="auto")),
    ])


def run_eval(model: Pipeline, rows: list[dict]) -> tuple[list[str], dict]:
    X = [r["input"] for r in rows]
    y_true = [r["expected"] for r in rows]
    # для invalid-кейсов модель должна что-то вернуть. метрику считаем по всем
    y_pred = model.predict(X).tolist()
    metrics = compute_metrics(y_true, y_pred)
    return y_pred, metrics


def main():
    mlruns_dir = Path("mlruns").resolve()
    os.environ["MLFLOW_TRACKING_URI"] = mlruns_dir.as_uri()
    mlflow.set_experiment("routing_baseline_vs_candidate")

    df = pd.read_csv("artifacts/data/train.csv")
    rows = load_eval("eval/eval_set.jsonl")

    reports_dir = Path("artifacts/reports")
    reports_dir.mkdir(parents=True, exist_ok=True)

    results = {}
    for name, builder in [("baseline", build_baseline), ("candidate", build_candidate)]:
        model = builder()
        model.fit(df["text"], df["label"])
        y_pred, metrics = run_eval(model, rows)
        errors = summarize_errors(rows, y_pred)

        with mlflow.start_run(run_name=name):
            mlflow.log_params({
                "model_type": type(model.named_steps["clf"]).__name__,
                "vectorizer": type(model.named_steps["vec"]).__name__,
                "train_rows": len(df),
                "eval_cases": len(rows),
            })
            mlflow.log_metrics(metrics)

            report_path = reports_dir / f"{name}_report.json"
            report = {"name": name, "metrics": metrics, "errors": errors, "predictions": list(zip([r["id"] for r in rows], y_pred))}
            report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            mlflow.log_artifact(str(report_path))

            results[name] = {"metrics": metrics, "errors": errors, "report_path": str(report_path)}

    best_name = max(results, key=lambda k: (results[k]["metrics"]["accuracy"], results[k]["metrics"]["macro_f1"]))

    best_model = (build_candidate() if best_name == "candidate" else build_baseline())
    best_model.fit(df["text"], df["label"])

    with mlflow.start_run(run_name=f"{best_name}_registered") as run:
        signature = infer_signature(df["text"].tolist()[:5], best_model.predict(df["text"].tolist()[:5]).tolist())
        mlflow.sklearn.log_model(
            sk_model=best_model,
            artifact_path="model",
            registered_model_name="routing_model",
            signature=signature,
        )
        mlflow.set_tag("selected_model", best_name)
        mlflow.set_tag("eval_version", "eval_set_v1")
        mlflow.log_metric("accuracy", results[best_name]["metrics"]["accuracy"])

    summary = {"best": best_name, "results": results}
    (reports_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()