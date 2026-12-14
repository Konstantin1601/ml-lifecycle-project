import subprocess
import sys


def run_step(module: str) -> None:
    print(f"\n=== {module} ===")
    result = subprocess.run([sys.executable, "-m", module])
    if result.returncode != 0:
        print(f"step failed: {module}")
        sys.exit(result.returncode)


def main():
    for module in ["pipeline.prepare", "pipeline.evaluate", "pipeline.validate", "pipeline.publish"]:
        run_step(module)
    print("\npipeline finished")


if __name__ == "__main__":
    main()