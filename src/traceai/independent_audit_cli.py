from __future__ import annotations
import argparse, json
from pathlib import Path
from .independent_audit import audit_package_independently

def main() -> int:
    parser = argparse.ArgumentParser(description="Run TRACEAI's experimental independent evidence audit")
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    report = audit_package_independently(args.archive)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report["overall"] == "CONFIRMED" else 1
if __name__ == "__main__": raise SystemExit(main())
