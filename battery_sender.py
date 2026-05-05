"""Compatibility wrapper for the packaged BattLED Buddy CLI."""

from battled_buddy.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
