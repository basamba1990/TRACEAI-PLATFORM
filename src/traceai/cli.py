"""CLI for local, non-metrological evidence capture."""
import argparse
import json
from pathlib import Path
from .evidence import write_manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a TRACEAI source evidence manifest.")
    parser.add_argument("source", type=Path, help="Original source file (read-only)")
    parser.add_argument("--output", type=Path, required=True, help="Manifest JSON path")
    args = parser.parse_args()
    try:
        manifest = write_manifest(args.source, args.output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
