"""Allows: python -m healthwatch targets.toml"""

import sys

from .cli import main

sys.exit(main())
