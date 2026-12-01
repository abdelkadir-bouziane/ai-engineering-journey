"""Make the Week 2 code folder importable (churn_data.py and data/customers.csv live there).

Every solution module imports this file first. Your own exercise files do not need it:
you write them inside your copy of the week's code folder, next to churn_data.py.
"""

import sys
from pathlib import Path

WEEK_CODE = (
    Path(__file__).resolve().parents[4]
    / "01-PHASE-1-AI-FOUNDATIONS"
    / "WEEK-02-MACHINE-LEARNING"
    / "code"
)
if str(WEEK_CODE) not in sys.path:
    sys.path.insert(0, str(WEEK_CODE))
