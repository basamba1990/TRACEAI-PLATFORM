"""CLI producer and offline recipient for TRACEAI evidence packages."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from .evidence_package import create_package, verify_package_archive


def main() -> int:
    parser = argparse.ArgumentParser(description="Create or independently verify a portable TRACEAI evidence package.")
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create", help="create a ZIP evidence package")
    create.add_argument("source_dir", type=Path)
    create.add_argument("archive", type=Path)
    create.add_argument("--title", default="TRACEAI evidence package")
    verify = sub.add_parser("verify", help="verify a package offline")
    verify.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        result = (create_package(args.source_dir, args.archive, title=args.title)
                  if args.command == "create" else verify_package_archive(args.archive))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["status"] in ("RECORDED", "VERIFIED") else 1


if __name__ == "__main__":
    raise SystemExit(main())
