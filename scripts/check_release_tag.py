#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check that a release tag matches VERSION")
    parser.add_argument("tag", nargs="?", default=os.environ.get("GITHUB_REF_NAME"))
    return parser.parse_args()


def main() -> int:
    arguments = parse_arguments()
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    expected = f"v{version}"
    if arguments.tag != expected:
        print(f"Release tag {arguments.tag!r} does not match VERSION {version}; expected {expected}", file=sys.stderr)
        return 1
    print(f"Release tag {arguments.tag} matches VERSION {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
