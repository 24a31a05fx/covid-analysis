"""Run the full COVID-19 analysis pipeline."""

from pathlib import Path
import subprocess
import sys


PROJECT_ROOT = Path(__file__).resolve().parent

STEPS = [
    ("Exploratory data analysis", PROJECT_ROOT / "notebooks" / "01_eda.py"),
    ("Cleaning and metrics", PROJECT_ROOT / "notebooks" / "02_cleaning_analysis.py"),
    ("Visualizations", PROJECT_ROOT / "notebooks" / "03_visualizations.py"),
]


def run_step(title: str, script_path: Path) -> None:
    print(f"\n{title}", flush=True)
    print("-" * len(title), flush=True)

    result = subprocess.run([sys.executable, str(script_path)], cwd=PROJECT_ROOT)
    if result.returncode != 0:
        raise SystemExit(f"Pipeline stopped: {script_path.name} failed.")


def main() -> None:
    (PROJECT_ROOT / "data").mkdir(exist_ok=True)
    (PROJECT_ROOT / "outputs").mkdir(exist_ok=True)

    print("COVID-19 analysis pipeline", flush=True)
    print("=" * 28, flush=True)

    for title, script_path in STEPS:
        run_step(title, script_path)

    print("\nPipeline complete. Charts are available in outputs/.", flush=True)


if __name__ == "__main__":
    main()
