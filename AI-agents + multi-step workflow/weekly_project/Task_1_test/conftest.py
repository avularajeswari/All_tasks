
import sys
from pathlib import Path

# Main project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Add required module directories
MODULE_PATHS = [
    PROJECT_ROOT,
    PROJECT_ROOT / "Multi-Step-Sales-Outreach-Agent" / "tools",
    PROJECT_ROOT / "Task_1_Risk_Levels",
]

for path in MODULE_PATHS:
    if path.exists():
        sys.path.insert(0, str(path))
