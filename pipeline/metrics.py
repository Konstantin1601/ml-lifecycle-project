import json
from pathlib import Path

from sklearn.metrics import accuracy_score, f1_score


def load_eval(path: str = "eval/eval_set.jsonl") -> list[dict]:
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def compute_metrics(y_true: list[str], y_pred: list[str]) -> dict:
    pairs = [(t, p) for t, p in zip(y_true, y_pred) if t != "invalid"]
    t_true = [t for t, _ in pairs]
    t_pred = [p for _, p in pairs]
    return {
        "accuracy": round(float(accuracy_score(t_true, t_pred)), 4),
        "macro_f1": round(float(f1_score(t_true, t_pred, average="macro", zero_division=0)), 4),
        "n": len(t_true),
    }


def summarize_errors(rows: list[dict], y_pred: list[str], limit: int = 5) -> list[dict]:
    errors = []
    for r, pred in zip(rows, y_pred):
        if pred != r["expected"]:
            errors.append({
                "id": r["id"],
                "input": r["input"],
                "expected": r["expected"],
                "predicted": pred,
                "case_type": r.get("case_type", "normal"),
            })
    return errors[:limit]