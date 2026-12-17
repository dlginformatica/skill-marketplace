#!/usr/bin/env python3
"""Avvio di Claude Bridge: `python cbridge.py <comando>` (vedi `--help`)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cbridge.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
