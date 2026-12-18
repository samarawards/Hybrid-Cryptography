"""Cryptographic operations for the Secure File Sharing prototype.

The format is intentionally small and intended for educational evaluation,
not production deployment. See docs/THREAT_MODEL.md for assumptions.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

FORMAT = "SFS1"
VERSION = 1
AES_KEY_BYTES = 32
GCM_NONCE_BYTES = 12
MIN_RSA_BITS = 2048


class SecureShareError(Exception):
    """Base class for expected application errors."""


class PackageFormatError(SecureShareError):
    """Raised when a package is malformed or unsupported."""


class SignatureVerificationError(SecureShareError):
    """Raised when sender authentication cannot be established."""


class DecryptionError(SecureShareError):
    """Raised when the recipient cannot decrypt/authenticate the payload."""


def _canonical_json(data: dict[str, Any]) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _b64e(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii")


def _b64d(value: Any, field: str) -> bytes:
    if not isinstance(value, str):
        raise PackageFormatError(f"Field '{field}' must be a Base64 string.")
    try:
        return base64.b64decode(value.encode("ascii"), validate=True)
    except (ValueError, UnicodeEncodeError, binascii.Error) as exc:
        raise PackageFormatError(f"Field '{field}' is not valid Base64.") from exc


def _public_der(public_key: rsa.RSAPublicKey) -> bytes:
    return public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )


def key_fingerprint(public_key: rsa.RSAPublicKey) -> str:
    """Return a SHA-256 fingerprint of a public key's DER representation."""
    return hashlib.sha256(_public_der(public_key)).hexdigest()


def generate_rsa_keypair(
    private_path: str | Path,
    public_path: str | Path,
    passphrase: str | None = None,
    key_size: int = 3072,
) -> None:
    """Generate an RSA key pair; private key is encrypted when passphrase is set."""
    if key_size < 3072:
        raise ValueError("New keys must be at least 3072 bits.")
    private_file = Path(private_path)
    public_file = Path(public_path)
    if private_file.exists() or public_file.exists():
        raise FileExistsError("Refusing to overwrite an existing key file.")
    private_file.parent.mkdir(parents=True, exist_ok=True)
    public_file.parent.mkdir(parents=True, exist_ok=True)

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=key_size)
    encryption = (
        serialization.BestAvailableEncryption(passphrase.encode("utf-8"))
        if passphrase
        else serialization.NoEncryption()
    )
    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=encryption,
    )
    public_bytes = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    _write_exclusive(private_file, private_bytes, private=True)
    _write_exclusive(public_file, public_bytes, private=False)


def _write_exclusive(path: Path, data: bytes, private: bool = False) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    fd = os.open(path, flags, 0o600 if private else 0o644)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
    except Exception:
        try:
            path.unlink(missing_ok=True)
        finally:
            raise


def load_public_key(path: str | Path) -> rsa.RSAPublicKey:
    try:
        key = serialization.load_pem_public_key(Path(path).read_bytes())
    except (OSError, ValueError, TypeError) as exc:
        raise SecureShareError(f"Could not load public key: {path}") from exc
    if not isinstance(key, rsa.RSAPublicKey) or key.key_size < MIN_RSA_BITS:
        raise SecureShareError(f"Public key must be RSA with at least {MIN_RSA_BITS} bits.")
    return key


def load_private_key(path: str | Path, passphrase: str | None = None) -> rsa.RSAPrivateKey:
    password = passphrase.encode("utf-8") if passphrase else None
    try:
        key = serialization.load_pem_private_key(Path(path).read_bytes(), password=password)
    except (OSError, ValueError, TypeError) as exc:
        raise SecureShareError(f"Could not load private key (check path/passphrase): {path}") from exc
    if not isinstance(key, rsa.RSAPrivateKey) or key.key_size < MIN_RSA_BITS:
        raise SecureShareError(f"Private key must be RSA with at least {MIN_RSA_BITS} bits.")
    return key


def _header(envelope: dict[str, Any]) -> dict[str, Any]:
    return {
        "format": envelope["format"],
        "version": envelope["version"],
        "algorithms": envelope["algorithms"],
        "metadata": envelope["metadata"],
    }


def _signed_content(envelope: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in envelope.items() if key != "signature"}


def _validate_envelope(envelope: Any) -> dict[str, Any]:
    if not isinstance(envelope, dict):
        raise PackageFormatError("Package root must be a JSON object.")
    required = {"format", "version", "algorithms", "metadata", "nonce", "wrapped_key", "ciphertext", "signature"}
    if set(envelope.keys()) != required:
        raise PackageFormatError("Package fields do not match the SFS1 format.")
    if envelope.get("format") != FORMAT or envelope.get("version") != VERSION:
        raise PackageFormatError("Unsupported package format or version.")
    expected_algorithms = {
        "content_encryption": "AES-256-GCM",
        "key_encryption": "RSA-OAEP-SHA256",
        "signature": "RSA-PSS-SHA256",
        "digest": "SHA-256",
    }
    if envelope.get("algorithms") != expected_algorithms:
        raise PackageFormatError("Unsupported or unexpected algorithm identifiers.")
    metadata = envelope.get("metadata")
    if not isinstance(metadata, dict):
        raise PackageFormatError("Metadata must be a JSON object.")
    metadata_fields = {"filename", "size_bytes", "created_utc", "sender_fingerprint", "recipient_fingerprint"}
    if set(metadata.keys()) != metadata_fields:
        raise PackageFormatError("Metadata fields do not match the SFS1 format.")
    filename = metadata.get("filename")
    if (not isinstance(filename, str) or not filename or len(filename) > 255
            or Path(filename).name != filename or "/" in filename or "\\" in filename):
        raise PackageFormatError("Unsafe or invalid filename metadata.")
    if (not isinstance(metadata.get("size_bytes"), int) or isinstance(metadata.get("size_bytes"), bool)
            or metadata["size_bytes"] < 0):
        raise PackageFormatError("Invalid size_bytes metadata.")
    for key in ("sender_fingerprint", "recipient_fingerprint"):
        value = metadata.get(key)
        if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise PackageFormatError(f"Invalid {key} metadata.")
    _b64d(envelope.get("nonce"), "nonce")
    _b64d(envelope.get("wrapped_key"), "wrapped_key")
    _b64d(envelope.get("ciphertext"), "ciphertext")
    _b64d(envelope.get("signature"), "signature")
    if len(_b64d(envelope["nonce"], "nonce")) != GCM_NONCE_BYTES:
        raise PackageFormatError("AES-GCM nonce must be 12 bytes.")
    return envelope


def encrypt_bytes(
    plaintext: bytes,
    filename: str,
    recipient_public_key: rsa.RSAPublicKey,
    sender_private_key: rsa.RSAPrivateKey,
) -> dict[str, Any]:
    """Encrypt bytes for a recipient and authenticate the sender with RSA-PSS."""
    if not isinstance(plaintext, bytes):
        raise TypeError("plaintext must be bytes")
    safe_name = Path(filename).name
    if not safe_name or len(safe_name) > 255 or "/" in filename or "\\" in filename:
        raise ValueError("filename must be a simple filename up to 255 characters")
    if recipient_public_key.key_size < MIN_RSA_BITS or sender_private_key.key_size < MIN_RSA_BITS:
        raise ValueError("RSA keys must be at least 2048 bits")

    file_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(GCM_NONCE_BYTES)
    created = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    metadata = {
        "filename": safe_name,
        "size_bytes": len(plaintext),
        "created_utc": created,
        "sender_fingerprint": key_fingerprint(sender_private_key.public_key()),
        "recipient_fingerprint": key_fingerprint(recipient_public_key),
    }
    envelope: dict[str, Any] = {
        "format": FORMAT,
        "version": VERSION,
        "algorithms": {
            "content_encryption": "AES-256-GCM",
            "key_encryption": "RSA-OAEP-SHA256",
            "signature": "RSA-PSS-SHA256",
            "digest": "SHA-256",
        },
        "metadata": metadata,
        "nonce": _b64e(nonce),
        "wrapped_key": "",
        "ciphertext": "",
    }
    aad = _canonical_json(_header(envelope))
    ciphertext = AESGCM(file_key).encrypt(nonce, plaintext, aad)
    wrapped_key = recipient_public_key.encrypt(
        file_key,
        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
    )
    envelope["wrapped_key"] = _b64e(wrapped_key)
    envelope["ciphertext"] = _b64e(ciphertext)
    signature = sender_private_key.sign(
        _canonical_json(_signed_content(envelope)),
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
        hashes.SHA256(),
    )
    envelope["signature"] = _b64e(signature)
    return envelope


def verify_envelope(envelope: dict[str, Any], sender_public_key: rsa.RSAPublicKey) -> None:
    """Verify envelope structure, trusted sender fingerprint, and RSA-PSS signature."""
    _validate_envelope(envelope)
    if key_fingerprint(sender_public_key) != envelope["metadata"]["sender_fingerprint"]:
        raise SignatureVerificationError("Sender public key fingerprint does not match the package.")
    try:
        sender_public_key.verify(
            _b64d(envelope["signature"], "signature"),
            _canonical_json(_signed_content(envelope)),
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
            hashes.SHA256(),
        )
    except InvalidSignature as exc:
        raise SignatureVerificationError("Signature verification failed; package may be altered.") from exc


def decrypt_bytes(
    envelope: dict[str, Any],
    recipient_private_key: rsa.RSAPrivateKey,
    sender_public_key: rsa.RSAPublicKey,
) -> tuple[str, bytes]:
    """Verify sender before decrypting and return (original filename, plaintext)."""
    verify_envelope(envelope, sender_public_key)
    if key_fingerprint(recipient_private_key.public_key()) != envelope["metadata"]["recipient_fingerprint"]:
        raise DecryptionError("Recipient private key does not match this package.")
    try:
        file_key = recipient_private_key.decrypt(
            _b64d(envelope["wrapped_key"], "wrapped_key"),
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
        )
        if len(file_key) != AES_KEY_BYTES:
            raise DecryptionError("Unwrapped file key has an invalid length.")
        plaintext = AESGCM(file_key).decrypt(
            _b64d(envelope["nonce"], "nonce"),
            _b64d(envelope["ciphertext"], "ciphertext"),
            _canonical_json(_header(envelope)),
        )
    except (ValueError, InvalidTag) as exc:
        raise DecryptionError("Decryption/authentication failed.") from exc
    except Exception as exc:
        # Avoid leaking low-level RSA/AEAD details to the CLI user.
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise
        raise DecryptionError("Decryption failed; check recipient key and package integrity.") from exc
    if len(plaintext) != envelope["metadata"]["size_bytes"]:
        raise DecryptionError("Decrypted size does not match signed metadata.")
    return envelope["metadata"]["filename"], plaintext


def load_package(path: str | Path) -> dict[str, Any]:
    try:
        raw = Path(path).read_text(encoding="utf-8")
        envelope = json.loads(raw)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PackageFormatError(f"Could not read package: {path}") from exc
    return _validate_envelope(envelope)


def save_package(envelope: dict[str, Any], path: str | Path, force: bool = False) -> None:
    _validate_envelope(envelope)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and not force:
        raise FileExistsError(f"Output already exists: {target} (use --force to overwrite)")
    data = (json.dumps(envelope, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    _atomic_write(target, data, force=force)


def _atomic_write(target: Path, data: bytes, force: bool = False) -> None:
    import tempfile

    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.", dir=str(target.parent))
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if not force and target.exists():
            raise FileExistsError(f"Output already exists: {target} (use --force to overwrite)")
        os.replace(temp_name, target)
    except Exception:
        Path(temp_name).unlink(missing_ok=True)
        raise


def save_plaintext(data: bytes, path: str | Path, force: bool = False) -> None:
    target = Path(path)
    if target.exists() and not force:
        raise FileExistsError(f"Output already exists: {target} (use --force to overwrite)")
    _atomic_write(target, data, force=force)
