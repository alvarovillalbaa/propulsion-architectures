"""Replay the matching research protocol using the repository's own solver."""

from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from matched_missions import main

    main()
