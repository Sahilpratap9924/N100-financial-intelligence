import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.screener.presets import turnaround_watch

df = turnaround_watch()

assert (df["revenue_cagr_3y"] >= 10).all()

print("Turnaround Watch Passed")
