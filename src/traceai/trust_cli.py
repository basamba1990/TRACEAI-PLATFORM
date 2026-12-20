"""Recipient-side offline verification CLI; it never loads private keys."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .trust import TrustStore, verify_signed_package


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify a signed TRACEAI package using recipient-local trust evidence.")
    commands = parser.add_subparsers(dest="command", required=True)
    verify = commands.add_parser("verify", help="verify an archive and its detached DSSE envelope offline")
    verify.add_argument("archive", type=Path)
    verify.add_argument("envelope", type=Path)
    verify.add_argument("trust_store", type=Path, help="recipient-local JSON with public X.509 credentials")
    verify.add_argument("--verifier-id", required=True)
    verify.add_argument("--verifier-organization-id", required=True)
    verify.add_argument("--verifier-organization-name", required=True)
    args = parser.parse_args()
    try:
        trust_store = TrustStore.from_json_file(args.trust_store)
        result = verify_signed_package(
            args.archive, args.envelope, trust_store,
            {"actor_id": args.verifier_id, "actor_role": "independent_verifier",
             "organization_id": args.verifier_organization_id,
             "organization_name": args.verifier_organization_name},
        )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result.get("result") == "SIGNATURE_AND_INTEGRITY_VERIFIED_WITH_LIMITS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
