#!/usr/bin/env python3
"""Main entry point for the Word Learning Tool."""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from ui.cli import main

if __name__ == "__main__":
    main()