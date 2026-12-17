"""Local-only archive processing. No service entry points or broker clients."""

from pathlib import Path
import sys

# Older research modules use absolute sibling imports.
CODE = Path(__file__).resolve().parents[1] / "code"
sys.path.insert(0, str(CODE))
