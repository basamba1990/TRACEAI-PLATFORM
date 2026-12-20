"""Experimental local trust prototype for signed TRACEAI evidence packages.

Private keys are accepted as live objects and are never serialized or written.
The verifier checks a DSSE Ed25519 signature, package integrity, a locally
pinned X.509 certificate's validity interval, and recipient-supplied trust data.
It does not validate a PKI chain, prove organizational identity, or contact a
revocation service.
"""
from __future__ import annotations

import base64
import hashlib
import json
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from .evidence_package import PACKAGE_FILE, MANIFEST_FILE, verify_package_archive

SIGNED_MANIFEST_TYPE = "application/vnd.traceai.signed-manifest.v1+json"
TRUST_STORE_SCHEMA = "traceai.trust-store/0.1.0"
SIGNED_BODY_SCHEMA = "traceai.signed-manifest/0.1.0"
ALLOWED_ACTOR_ROLES = {
    "data_producer", "model_producer", "experiment_operator",
    "validation_responsible", "dossier_signer", "independent_verifier",
    "recipient_organization",
}


def _json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _parse_json(raw: bytes) -> Any:
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f"invalid JSON constant: {value}")))


def _aware_datetime(value: str | datetime, field: str) -> datetime:
    parsed = value if isinstance(value, datetime) else datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc)


def _datetime_text(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _key_id(public_key: Ed25519PublicKey) -> str:
    public_der = public_key.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    return "sha256:" + hashlib.sha256(public_der).hexdigest()


def dsse_pae(payload_type: str, payload: bytes) -> bytes:
    """Return the DSSE v1 pre-authentication encoding for exact input bytes."""
    type_bytes = payload_type.encode("utf-8")
    return (b"DSSEv1 " + str(len(type_bytes)).encode("ascii") + b" " + type_bytes +
            b" " + str(len(payload)).encode("ascii") + b" " + payload)


def _validate_actor(actor: Mapping[str, Any], *, require_organization: bool = True) -> dict[str, str]:
    required = ("actor_id", "actor_role") + (("organization_id", "organization_name") if require_organization else ())
    if not isinstance(actor, Mapping):
        raise ValueError("actor claim must be an object")
    normalized: dict[str, str] = {}
    for field in required:
        value = actor.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"actor claim {field} must be a non-empty string")
        normalized[field] = value.strip()
    if normalized["actor_role"] not in ALLOWED_ACTOR_ROLES:
        raise ValueError("unsupported actor_role")
    return normalized


@dataclass(frozen=True)
class TrustRecord:
    """Recipient-local public certificate pin and explicit trust assertions."""
    certificate: x509.Certificate
    organization_id: str | None
    organization_name: str | None
    identity_status: str
    authorized_roles: frozenset[str]
    authorization_basis: str
    authority_status: str
    revocation_status: str
    revocation_source: str | None
    revocation_checked_at: datetime | None
    revocation_next_update: datetime | None

    @property
    def key_id(self) -> str:
        key = self.certificate.public_key()
        if not isinstance(key, Ed25519PublicKey):
            raise ValueError("only Ed25519 credentials are supported by this prototype")
        return _key_id(key)

    @classmethod
    def from_dict(cls, record: Mapping[str, Any]) -> "TrustRecord":
        pem = record.get("certificate_pem")
        if not isinstance(pem, str) or "PRIVATE KEY" in pem:
            raise ValueError("trust record must contain a public X.509 certificate, not a private key")
        certificate = x509.load_pem_x509_certificate(pem.encode("ascii"))
        revocation = record.get("revocation", {})
        if not isinstance(revocation, dict):
            raise ValueError("revocation record must be an object")
        role_list = record.get("authorized_roles", [])
        if not isinstance(role_list, list) or any(role not in ALLOWED_ACTOR_ROLES for role in role_list):
            raise ValueError("authorized_roles contains an unsupported role")
        identity_status = record.get("identity_status", "UNVERIFIED")
        authority_status = record.get("authority_status", "NOT_RECOGNIZED")
        if not isinstance(identity_status, str) or not isinstance(authority_status, str):
            raise ValueError("identity_status and authority_status must be strings")
        if identity_status not in {"UNVERIFIED", "EXPERIMENTAL_UNVERIFIED", "NOT_VERIFIABLE"}:
            raise ValueError("only unverified identity statuses are accepted")
        organization_id = record.get("organization_id")
        organization_name = record.get("organization_name")
        if organization_id is not None and not isinstance(organization_id, str):
            raise ValueError("organization_id must be a string or null")
        if organization_name is not None and not isinstance(organization_name, str):
            raise ValueError("organization_name must be a string or null")
        auth_basis = record.get("authorization_basis", "No authorization evidence supplied")
        revocation_status = revocation.get("status", "UNKNOWN")
        if revocation_status not in ("GOOD", "REVOKED", "UNKNOWN"):
            raise ValueError("revocation status must be GOOD, REVOKED, or UNKNOWN")
        checked = revocation.get("checked_at")
        next_update = revocation.get("next_update")
        return cls(
            certificate=certificate,
            organization_id=organization_id,
            organization_name=organization_name,
            identity_status=identity_status,
            authorized_roles=frozenset(role_list),
            authorization_basis=str(auth_basis),
            authority_status=authority_status,
            revocation_status=revocation_status,
            revocation_source=revocation.get("source"),
            revocation_checked_at=_aware_datetime(checked, "revocation.checked_at") if checked else None,
            revocation_next_update=_aware_datetime(next_update, "revocation.next_update") if next_update else None,
        )


@dataclass(frozen=True)
class TrustStore:
    records: Mapping[str, TrustRecord]

    @classmethod
    def from_records(cls, records: Iterable[TrustRecord]) -> "TrustStore":
        indexed: dict[str, TrustRecord] = {}
        for record in records:
            key_id = record.key_id
            if key_id in indexed:
                raise ValueError(f"duplicate trusted key id: {key_id}")
            indexed[key_id] = record
        return cls(indexed)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "TrustStore":
        if data.get("schema") != TRUST_STORE_SCHEMA or not isinstance(data.get("credentials"), list):
            raise ValueError(f"trust store schema must be {TRUST_STORE_SCHEMA}")
        return cls.from_records(TrustRecord.from_dict(row) for row in data["credentials"])

    @classmethod
    def from_json_file(cls, path: str | Path) -> "TrustStore":
        raw = Path(path).read_bytes()
        if len(raw) > 5 * 1024 * 1024:
            raise ValueError("trust store exceeds 5 MiB")
        data = _parse_json(raw)
        if not isinstance(data, dict):
            raise ValueError("trust store must be a JSON object")
        return cls.from_dict(data)


def _signature_payload(manifest_bytes: bytes, package_id: str, signer: Mapping[str, Any],
                       attributed_actors: list[Mapping[str, Any]]) -> bytes:
    normalized_signer = _validate_actor(signer)
    normalized_actors = [_validate_actor(actor, require_organization=False) | {
        key: str(actor[key]).strip() for key in ("organization_id", "organization_name")
        if isinstance(actor.get(key), str) and actor[key].strip()
    } for actor in attributed_actors]
    body = {
        "schema": SIGNED_BODY_SCHEMA,
        "package_id": package_id,
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "signer": normalized_signer,
        "attributed_actors": normalized_actors,
    }
    return _json_bytes(body)


def sign_evidence_package(archive_path: str | Path, envelope_path: str | Path,
                          private_key: Ed25519PrivateKey, signer: Mapping[str, Any], *,
                          attributed_actors: Iterable[Mapping[str, Any]] = ()) -> dict[str, Any]:
    """Sign a package manifest digest in DSSE PAE; never serialize the private key."""
    if not isinstance(private_key, Ed25519PrivateKey):
        raise ValueError("signer must supply a live Ed25519PrivateKey object")
    actor_rows = list(attributed_actors)
    with zipfile.ZipFile(archive_path, "r") as archive:
        manifest_bytes = archive.read(MANIFEST_FILE)
        package = _parse_json(archive.read(PACKAGE_FILE))
    if not isinstance(package, dict) or not isinstance(package.get("package_id"), str):
        raise ValueError("evidence package has invalid package identity")
    payload = _signature_payload(manifest_bytes, package["package_id"], signer, actor_rows)
    key_id = _key_id(private_key.public_key())
    signature = private_key.sign(dsse_pae(SIGNED_MANIFEST_TYPE, payload))
    envelope = {
        "payloadType": SIGNED_MANIFEST_TYPE,
        "payload": base64.b64encode(payload).decode("ascii"),
        "signatures": [{"keyid": key_id, "sig": base64.b64encode(signature).decode("ascii")}],
    }
    output = Path(envelope_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(_json_bytes(envelope))
    return {"status": "SIGNED_EXPERIMENTAL", "key_id": key_id,
            "payload_sha256": hashlib.sha256(payload).hexdigest(), "private_key_persisted": False}


def _decode_b64(value: Any, field: str) -> bytes:
    if not isinstance(value, str) or not value or len(value) > 2_000_000:
        raise ValueError(f"{field} must be a non-empty base64 string")
    if len(value) % 4 == 1:
        raise ValueError(f"{field} has invalid base64 length")
    padded = value + "=" * ((-len(value)) % 4)
    try:
        return base64.b64decode(padded, altchars=b"-_", validate=True)
    except (ValueError, base64.binascii.Error) as exc:
        raise ValueError(f"{field} is invalid base64") from exc


def _revocation_assessment(record: TrustRecord, now: datetime) -> str:
    if record.revocation_status == "REVOKED":
        return "REVOKED"
    if record.revocation_status != "GOOD":
        return "UNKNOWN"
    if (record.revocation_checked_at is None or record.revocation_next_update is None or
            record.revocation_checked_at > now or record.revocation_next_update < now):
        return "UNKNOWN_STALE_OR_UNDATED"
    return "GOOD_RECIPIENT_SUPPLIED_FRESH_STATUS"


def _base_report(verifier: Mapping[str, Any], now: datetime) -> dict[str, Any]:
    verifier_claim = _validate_actor(verifier)
    return {
        "report_schema": "traceai.trust-verification-report/0.1.0",
        "created_at": _datetime_text(now),
        "verifier": verifier_claim,
        "package_integrity": {"status": "NOT_EVALUATED"},
        "signature": {"status": "NOT_EVALUATED"},
        "signer_identity": {"status": "NOT_EVALUATED"},
        "authorization": {"status": "NOT_EVALUATED"},
        "certificate": {"status": "NOT_EVALUATED", "chain_validation": "NOT_EVALUATED"},
        "revocation": {"status": "NOT_EVALUATED"},
        "authority": {"status": "NOT_EVALUATED"},
        "independence": {"status": "NOT_EVALUATED"},
        "limitations": [
            "Experimental identities and credentials only.",
            "No PKI certification-path validation or live CRL/OCSP check.",
            "The verification report is not signed; verifier identity and independence are not proven.",
            "No scientific or metrological validity is inferred from a signature.",
        ],
    }


def verify_signed_package(archive_path: str | Path, envelope_path: str | Path,
                          trust_store: TrustStore, verifier: Mapping[str, Any], *,
                          now: datetime | str | None = None) -> dict[str, Any]:
    """Verify signature and Phase 7 archive; return B's axis-by-axis report."""
    verify_time = _aware_datetime(now or datetime.now(timezone.utc), "verification time")
    report = _base_report(verifier, verify_time)
    try:
        package_integrity = verify_package_archive(archive_path)
        report["package_integrity"] = {"status": package_integrity.get("status"),
                                       "checks": package_integrity.get("checks", {}),
                                       "issues": package_integrity.get("issues", [])}
        if package_integrity.get("status") != "VERIFIED":
            report["result"] = "PACKAGE_INTEGRITY_FAILED"
            report["signature"]["status"] = "NOT_EVALUATED"
            return report
        with zipfile.ZipFile(archive_path, "r") as archive:
            manifest_bytes = archive.read(MANIFEST_FILE)
            package = _parse_json(archive.read(PACKAGE_FILE))
        raw_envelope = Path(envelope_path).read_bytes()
        if len(raw_envelope) > 2 * 1024 * 1024:
            raise ValueError("DSSE envelope exceeds 2 MiB")
        envelope = _parse_json(raw_envelope)
        if not isinstance(envelope, dict) or envelope.get("payloadType") != SIGNED_MANIFEST_TYPE:
            raise ValueError("unsupported DSSE payloadType")
        payload = _decode_b64(envelope.get("payload"), "payload")
        signatures = envelope.get("signatures")
        if not isinstance(signatures, list) or len(signatures) != 1 or not isinstance(signatures[0], dict):
            raise ValueError("prototype requires exactly one DSSE signature")
        signature_entry = signatures[0]
        key_id = signature_entry.get("keyid")
        if not isinstance(key_id, str) or not key_id:
            raise ValueError("DSSE keyid is required for local key selection")
        signature = _decode_b64(signature_entry.get("sig"), "signature")
        record = trust_store.records.get(key_id)
        if record is None:
            report["signature"] = {"status": "UNVERIFIABLE_UNKNOWN_KEY", "key_id": key_id}
            report["signer_identity"] = {"status": "NOT_VERIFIABLE"}
            report["result"] = "UNVERIFIED_NO_RECIPIENT_TRUSTED_KEY"
            return report
        public_key = record.certificate.public_key()
        if not isinstance(public_key, Ed25519PublicKey) or _key_id(public_key) != key_id:
            raise ValueError("local certificate key does not match DSSE keyid or algorithm")
        try:
            public_key.verify(signature, dsse_pae(SIGNED_MANIFEST_TYPE, payload))
            signature_status = "VALID"
        except InvalidSignature:
            signature_status = "INVALID"
        report["signature"] = {"status": signature_status, "algorithm": "Ed25519",
                               "key_id": key_id, "payload_type": SIGNED_MANIFEST_TYPE}
        if signature_status != "VALID":
            report["result"] = "REJECTED_INVALID_SIGNATURE"
            return report

        signed_body = _parse_json(payload)
        if not isinstance(signed_body, dict) or signed_body.get("schema") != SIGNED_BODY_SCHEMA:
            raise ValueError("unsupported signed-manifest payload schema")
        signer = _validate_actor(signed_body.get("signer"))
        report["signer_claims"] = signer
        report["attributed_actors"] = signed_body.get("attributed_actors", [])
        if signed_body.get("package_id") != package.get("package_id") or signed_body.get("manifest_sha256") != hashlib.sha256(manifest_bytes).hexdigest():
            report["result"] = "REJECTED_SIGNED_CLAIM_MISMATCH"
            return report
        if record.organization_id != signer["organization_id"]:
            report["signer_identity"] = {"status": "IDENTITY_CLAIM_MISMATCH"}
            report["result"] = "REJECTED_BY_RECIPIENT_POLICY"
            return report
        report["signer_identity"] = {"status": record.identity_status}
        role_ok = signer["actor_role"] in record.authorized_roles
        report["authorization"] = {"status": "AUTHORIZED_BY_RECIPIENT_LOCAL_POLICY" if role_ok else "NOT_AUTHORIZED", "basis": record.authorization_basis}
        cert = record.certificate
        cert_valid = cert.not_valid_before_utc <= verify_time <= cert.not_valid_after_utc
        report["certificate"] = {"status": "VALID_AT_VERIFICATION_TIME" if cert_valid else "EXPIRED", "chain_validation": "NOT_EVALUATED"}
        revocation = _revocation_assessment(record, verify_time)
        report["revocation"] = {"status": revocation}
        report["authority"] = {"status": record.authority_status}
        report["independence"] = {"status": "DECLARED_DIFFERENT_ORGANIZATION_NOT_PROVEN" if signer["organization_id"] != verifier["organization_id"] else "SAME_ORGANIZATION_NOT_INDEPENDENT"}
        if not role_ok or not cert_valid or revocation == "REVOKED":
            report["result"] = "REJECTED_BY_RECIPIENT_POLICY"
        elif revocation != "GOOD_RECIPIENT_SUPPLIED_FRESH_STATUS":
            report["result"] = "INDETERMINATE_TRUST_STATUS"
        else:
            report["result"] = "SIGNATURE_AND_INTEGRITY_VERIFIED_WITH_LIMITS"
        return report
    except (OSError, KeyError, TypeError, ValueError) as exc:
        report["result"] = "VERIFICATION_ERROR"
        report["limitations"].append(f"Verifier could not complete the report: {exc}")
        return report
