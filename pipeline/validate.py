import json
import sys
from pathlib import Path

ACCURACY_THRESHOLD = 0.80


def main():
    summary_path = Path("artifacts/reports/summary.json")
    if not summary_path.exists():
        print("summary.json not found, run evaluate first")
        sys.exit(1)

    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    best_name = summary["best"]
    best_metrics = summary["results"][best_name]["metrics"]
    accuracy = best_metrics["accuracy"]

    print(f"best model: {best_name}")
    print(f"accuracy: {accuracy} (threshold: {ACCURACY_THRESHOLD})")

    if accuracy < ACCURACY_THRESHOLD:
        print("QUALITY GATE: FAILED")
        sys.exit(1)

    print("QUALITY GATE: PASSED")


if __name__ == "__main__":
    main()