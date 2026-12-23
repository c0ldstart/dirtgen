"""Allow running with `python -m dirtgen`."""

from dirtgen.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
