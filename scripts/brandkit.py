"""Compatibility entry point for version 2 clients."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from brandingoal import *

if __name__ == "__main__":
    raise SystemExit(cli())
