"""CLI for technical evidence verification only."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .evidence_verifier import verify_package


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify a TRACEAI evidence manifest and its source file.")
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    report = verify_package(args.manifest, args.source)
    print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report.status == "VERIFIED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
