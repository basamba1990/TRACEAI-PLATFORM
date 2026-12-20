import base64
import json
import sys
import zipfile
from datetime import datetime, timezone

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.x509.oid import NameOID

from traceai.evidence_package import create_package
from traceai.trust import TrustRecord, TrustStore, sign_evidence_package, verify_signed_package

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
GOOD_CHECKED = "2026-12-20T11:00:00Z"
GOOD_NEXT = "2026-12-21T11:00:00Z"
VERIFIER_B = {
    "actor_id": "reviewer-b",
    "actor_role": "independent_verifier",
    "organization_id": "TEST-ORG-B",
    "organization_name": "Fictional Organization B",
}
SIGNER_A = {
    "actor_id": "signer-a",
    "actor_role": "dossier_signer",
    "organization_id": "TEST-ORG-A",
    "organization_name": "Fictional Organization A",
}


def make_certificate(private_key, common_name, not_before="2026-01-01T00:00:00Z",
                    not_after="2027-12-31T23:59:59Z"):
    subject = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "ZZ"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "EXPERIMENTAL TEST ONLY"),
        x509.NameAttribute(NameOID.COMMON_NAME, common_name),
    ])
    start = datetime.fromisoformat(not_before.replace("Z", "+00:00")).replace(tzinfo=None)
    end = datetime.fromisoformat(not_after.replace("Z", "+00:00")).replace(tzinfo=None)
    return (
        x509.CertificateBuilder()
        .subject_name(subject).issuer_name(subject)
        .public_key(private_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(start).not_valid_after(end)
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(x509.KeyUsage(digital_signature=True, content_commitment=False,
                                     key_encipherment=False, data_encipherment=False,
                                     key_agreement=False, key_cert_sign=False, crl_sign=False,
                                     encipher_only=None, decipher_only=None), critical=True)
        .sign(private_key, algorithm=None)
    )


def trust_record(certificate, organization_id, *, identity_status="EXPERIMENTAL_UNVERIFIED",
                 revocation_status="GOOD", roles=("dossier_signer",),
                 checked_at=GOOD_CHECKED, next_update=GOOD_NEXT):
    return TrustRecord.from_dict({
        "certificate_pem": certificate.public_bytes(serialization.Encoding.PEM).decode("ascii"),
        "organization_id": organization_id,
        "organization_name": f"Fictional Organization {organization_id[-1]}",
        "identity_status": identity_status,
        "authorized_roles": list(roles),
        "authorization_basis": "EXPERIMENTAL recipient-local allowlist only",
        "authority_status": "NOT_RECOGNIZED",
        "revocation": {
            "status": revocation_status, "source": "synthetic test trust record",
            "checked_at": checked_at, "next_update": next_update,
        },
    })


@pytest.fixture
def scenario(tmp_path):
    key_a = Ed25519PrivateKey.generate()
    cert_a = make_certificate(key_a, "Fictional Organization A signing key")
    key_b = Ed25519PrivateKey.generate()
    cert_b = make_certificate(key_b, "Fictional Organization B verifier key")
    source = tmp_path / "input"
    source.mkdir()
    (source / "evidence.csv").write_text("time,value\n2026-12-20T10:00:00Z,21.5\n", encoding="utf-8")
    archive = tmp_path / "evidence.zip"
    envelope = tmp_path / "evidence.dsse.json"
    create_package(source, archive, title="Synthetic evidence only")
    sign_evidence_package(
        archive, envelope, key_a, SIGNER_A,
        attributed_actors=[{"actor_id": "operator-a", "actor_role": "experiment_operator",
                            "organization_id": "TEST-ORG-A", "organization_name": "Fictional Organization A"}],
    )
    store = TrustStore.from_records([
        trust_record(cert_a, "TEST-ORG-A"), trust_record(cert_b, "TEST-ORG-B", roles=()),
    ])
    return {"key_a": key_a, "cert_a": cert_a, "key_b": key_b, "cert_b": cert_b,
            "archive": archive, "envelope": envelope, "store": store, "tmp": tmp_path}


def test_org_a_signs_and_org_b_independently_verifies_with_separate_identity_claims(scenario):
    result = verify_signed_package(scenario["archive"], scenario["envelope"],
                                   scenario["store"], VERIFIER_B, now=NOW)
    assert result["result"] == "SIGNATURE_AND_INTEGRITY_VERIFIED_WITH_LIMITS"
    assert result["signature"]["status"] == "VALID"
    assert result["package_integrity"]["status"] == "VERIFIED"
    assert result["signer_identity"]["status"] == "EXPERIMENTAL_UNVERIFIED"
    assert result["authorization"]["status"] == "AUTHORIZED_BY_RECIPIENT_LOCAL_POLICY"
    assert result["certificate"]["status"] == "VALID_AT_VERIFICATION_TIME"
    assert result["certificate"]["chain_validation"] == "NOT_EVALUATED"
    assert result["revocation"]["status"] == "GOOD_RECIPIENT_SUPPLIED_FRESH_STATUS"
    assert result["independence"]["status"] == "DECLARED_DIFFERENT_ORGANIZATION_NOT_PROVEN"
    assert result["verifier"]["organization_id"] == "TEST-ORG-B"
    assert result["signer_claims"]["actor_role"] == "dossier_signer"
    assert result["attributed_actors"][0]["actor_role"] == "experiment_operator"
    assert result["limitations"]


def test_tampered_signature_is_rejected(scenario):
    envelope = json.loads(scenario["envelope"].read_text())
    signature = bytearray(base64.b64decode(envelope["signatures"][0]["sig"]))
    signature[0] ^= 1
    envelope["signatures"][0]["sig"] = base64.b64encode(signature).decode("ascii")
    changed = scenario["tmp"] / "tampered.dsse.json"
    changed.write_text(json.dumps(envelope), encoding="utf-8")
    result = verify_signed_package(scenario["archive"], changed, scenario["store"], VERIFIER_B, now=NOW)
    assert result["signature"]["status"] == "INVALID"
    assert result["result"] == "REJECTED_INVALID_SIGNATURE"


def test_wrong_key_id_does_not_validate_signature(scenario):
    envelope = json.loads(scenario["envelope"].read_text())
    key_b_id = scenario["store"].from_records([trust_record(scenario["cert_b"], "TEST-ORG-B")]).records.keys()
    envelope["signatures"][0]["keyid"] = next(iter(key_b_id))
    changed = scenario["tmp"] / "wrong-key.dsse.json"
    changed.write_text(json.dumps(envelope), encoding="utf-8")
    result = verify_signed_package(scenario["archive"], changed, scenario["store"], VERIFIER_B, now=NOW)
    assert result["signature"]["status"] == "INVALID"
    assert result["result"] == "REJECTED_INVALID_SIGNATURE"


def test_archive_payload_change_fails_integrity_before_signature_acceptance(scenario):
    changed = scenario["tmp"] / "altered.zip"
    with zipfile.ZipFile(scenario["archive"]) as source, zipfile.ZipFile(changed, "w", zipfile.ZIP_DEFLATED) as target:
        for item in source.infolist():
            data = source.read(item.filename)
            if item.filename == "source-data/evidence.csv":
                data = data.replace(b"21.5", b"99.9")
            target.writestr(item.filename, data)
    result = verify_signed_package(changed, scenario["envelope"], scenario["store"], VERIFIER_B, now=NOW)
    assert result["result"] == "PACKAGE_INTEGRITY_FAILED"
    assert result["package_integrity"]["status"] == "REJECTED"


def test_expired_certificate_is_rejected_by_recipient_policy(scenario):
    expired = make_certificate(scenario["key_a"], "Fictional Organization A expired key",
                              not_before="2024-01-01T00:00:00Z", not_after="2025-01-01T00:00:00Z")
    expired_store = TrustStore.from_records([trust_record(expired, "TEST-ORG-A")])
    result = verify_signed_package(scenario["archive"], scenario["envelope"], expired_store, VERIFIER_B, now=NOW)
    assert result["signature"]["status"] == "VALID"
    assert result["certificate"]["status"] == "EXPIRED"
    assert result["result"] == "REJECTED_BY_RECIPIENT_POLICY"


def test_revoked_certificate_is_rejected(scenario):
    revoked_store = TrustStore.from_records([trust_record(scenario["cert_a"], "TEST-ORG-A", revocation_status="REVOKED")])
    result = verify_signed_package(scenario["archive"], scenario["envelope"], revoked_store, VERIFIER_B, now=NOW)
    assert result["signature"]["status"] == "VALID"
    assert result["revocation"]["status"] == "REVOKED"
    assert result["result"] == "REJECTED_BY_RECIPIENT_POLICY"


def test_key_rotation_accepts_new_key_when_recipient_updates_local_trust(scenario):
    old_id = next(key_id for key_id, record in scenario["store"].records.items()
                  if record.organization_id == "TEST-ORG-A")
    new_key = Ed25519PrivateKey.generate()
    new_cert = make_certificate(new_key, "Fictional Organization A replacement key")
    new_record = trust_record(new_cert, "TEST-ORG-A")
    new_store = TrustStore.from_records([new_record, trust_record(scenario["cert_b"], "TEST-ORG-B", roles=())])
    new_envelope = scenario["tmp"] / "rotated.dsse.json"
    signed = sign_evidence_package(scenario["archive"], new_envelope, new_key, SIGNER_A)
    assert signed["key_id"] != old_id
    result = verify_signed_package(scenario["archive"], new_envelope, new_store, VERIFIER_B, now=NOW)
    assert result["signature"]["status"] == "VALID"
    assert result["result"] == "SIGNATURE_AND_INTEGRITY_VERIFIED_WITH_LIMITS"


def test_unknown_identity_key_is_reported_without_claiming_verification(scenario):
    store_with_only_b = TrustStore.from_records([trust_record(scenario["cert_b"], "TEST-ORG-B", roles=())])
    result = verify_signed_package(scenario["archive"], scenario["envelope"], store_with_only_b, VERIFIER_B, now=NOW)
    assert result["signature"]["status"] == "UNVERIFIABLE_UNKNOWN_KEY"
    assert result["signer_identity"]["status"] == "NOT_VERIFIABLE"
    assert result["result"] == "UNVERIFIED_NO_RECIPIENT_TRUSTED_KEY"


def test_trust_store_rejects_unsubstantiated_verified_identity_status(scenario):
    with pytest.raises(ValueError, match="only unverified identity statuses"):
        trust_record(scenario["cert_a"], "TEST-ORG-A", identity_status="VERIFIED")


def test_stale_revocation_status_is_indeterminate_not_good(scenario):
    stale = TrustStore.from_records([trust_record(
        scenario["cert_a"], "TEST-ORG-A", checked_at="2026-12-18T00:00:00Z",
        next_update="2026-12-19T00:00:00Z",
    )])
    result = verify_signed_package(scenario["archive"], scenario["envelope"], stale, VERIFIER_B, now=NOW)
    assert result["revocation"]["status"] == "UNKNOWN_STALE_OR_UNDATED"
    assert result["result"] == "INDETERMINATE_TRUST_STATUS"


def test_signer_claim_must_match_recipient_organization_record(scenario):
    mismatched = TrustStore.from_records([trust_record(scenario["cert_a"], "TEST-ORG-OTHER")])
    result = verify_signed_package(scenario["archive"], scenario["envelope"], mismatched, VERIFIER_B, now=NOW)
    assert result["signature"]["status"] == "VALID"
    assert result["signer_identity"]["status"] == "IDENTITY_CLAIM_MISMATCH"
    assert result["result"] == "REJECTED_BY_RECIPIENT_POLICY"


def test_recipient_cli_reads_public_trust_store_and_emits_own_report(scenario, monkeypatch, capsys):
    from traceai.trust_cli import main

    cert_pem = scenario["cert_a"].public_bytes(serialization.Encoding.PEM).decode("ascii")
    trust_config = {
        "schema": "traceai.trust-store/0.1.0",
        "credentials": [{
            "certificate_pem": cert_pem,
            "organization_id": "TEST-ORG-A",
            "organization_name": "Fictional Organization A",
            "identity_status": "EXPERIMENTAL_UNVERIFIED",
            "authorized_roles": ["dossier_signer"],
            "authorization_basis": "EXPERIMENTAL test allowlist",
            "authority_status": "NOT_RECOGNIZED",
            "revocation": {"status": "GOOD", "source": "synthetic fixture",
                           "checked_at": GOOD_CHECKED, "next_update": GOOD_NEXT},
        }],
    }
    trust_path = scenario["tmp"] / "recipient-trust.json"
    trust_path.write_text(json.dumps(trust_config), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", [
        "traceai-trust", "verify", str(scenario["archive"]), str(scenario["envelope"]), str(trust_path),
        "--verifier-id", "reviewer-b", "--verifier-organization-id", "TEST-ORG-B",
        "--verifier-organization-name", "Fictional Organization B",
    ])
    assert main() == 0
    report = json.loads(capsys.readouterr().out)
    assert report["result"] == "SIGNATURE_AND_INTEGRITY_VERIFIED_WITH_LIMITS"
    assert report["verifier"]["organization_id"] == "TEST-ORG-B"
