from __future__ import annotations

import argparse
import getpass
import json
import sys
from pathlib import Path

from . import __version__
from .crypto import (
    SecureShareError,
    decrypt_bytes,
    encrypt_bytes,
    generate_rsa_keypair,
    key_fingerprint,
    load_package,
    load_private_key,
    load_public_key,
    save_package,
    save_plaintext,
    verify_envelope,
)


def _passphrase_from_args(args: argparse.Namespace, confirm: bool = False) -> str | None:
    if getattr(args, "no_passphrase", False):
        print("WARNING: private key will be stored without passphrase protection.", file=sys.stderr)
        return None
    value = getpass.getpass("Private-key passphrase (leave empty for no passphrase): ")
    if not value:
        print("WARNING: private key will be stored without passphrase protection.", file=sys.stderr)
        return None
    if confirm:
        again = getpass.getpass("Confirm passphrase: ")
        if value != again:
            raise ValueError("Passphrases do not match.")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="secure-share",
        description="Hybrid-encryption prototype for authenticated file sharing.",
    )
    parser.add_argument("--version", action="version", version=f"secure-share {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    keygen = sub.add_parser("keygen", help="Generate RSA encryption/signature key pair")
    keygen.add_argument("--out-dir", type=Path, required=True)
    keygen.add_argument("--name", required=True, help="Key owner label, e.g. alice")
    keygen.add_argument("--no-passphrase", action="store_true", help="Store private key unencrypted (not recommended)")

    encrypt = sub.add_parser("encrypt", help="Encrypt and sign a file for a recipient")
    encrypt.add_argument("input", type=Path)
    encrypt.add_argument("--recipient-public", type=Path, required=True)
    encrypt.add_argument("--sender-private", type=Path, required=True)
    encrypt.add_argument("--out", type=Path, required=True)
    encrypt.add_argument("--passphrase", action="store_true", help="Prompt for sender private-key passphrase")
    encrypt.add_argument("--force", action="store_true")

    decrypt = sub.add_parser("decrypt", help="Verify sender and decrypt a package")
    decrypt.add_argument("package", type=Path)
    decrypt.add_argument("--recipient-private", type=Path, required=True)
    decrypt.add_argument("--sender-public", type=Path, required=True)
    decrypt.add_argument("--out", type=Path, required=True, help="Output file path")
    decrypt.add_argument("--passphrase", action="store_true", help="Prompt for recipient private-key passphrase")
    decrypt.add_argument("--force", action="store_true")

    verify = sub.add_parser("verify", help="Verify package signature without decrypting")
    verify.add_argument("package", type=Path)
    verify.add_argument("--sender-public", type=Path, required=True)

    inspect = sub.add_parser("inspect", help="Display non-secret package metadata")
    inspect.add_argument("package", type=Path)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "keygen":
            passphrase = _passphrase_from_args(args, confirm=True)
            private_path = args.out_dir / f"{args.name}_private.pem"
            public_path = args.out_dir / f"{args.name}_public.pem"
            generate_rsa_keypair(private_path, public_path, passphrase=passphrase)
            print(f"Generated private key: {private_path}")
            print(f"Generated public key:  {public_path}")
            print("Share only the public key. Keep the private key confidential.")
            return 0

        if args.command == "encrypt":
            recipient = load_public_key(args.recipient_public)
            password = getpass.getpass("Sender private-key passphrase: ") if args.passphrase else None
            sender = load_private_key(args.sender_private, password)
            data = args.input.read_bytes()
            envelope = encrypt_bytes(data, args.input.name, recipient, sender)
            save_package(envelope, args.out, force=args.force)
            print(f"Encrypted and signed {len(data)} bytes -> {args.out}")
            print(f"Sender fingerprint: {envelope['metadata']['sender_fingerprint']}")
            return 0

        if args.command == "decrypt":
            envelope = load_package(args.package)
            password = getpass.getpass("Recipient private-key passphrase: ") if args.passphrase else None
            recipient = load_private_key(args.recipient_private, password)
            sender = load_public_key(args.sender_public)
            filename, plaintext = decrypt_bytes(envelope, recipient, sender)
            save_plaintext(plaintext, args.out, force=args.force)
            print(f"Signature verified. Decrypted {len(plaintext)} bytes -> {args.out}")
            print(f"Original filename metadata: {filename}")
            return 0

        if args.command == "verify":
            envelope = load_package(args.package)
            sender = load_public_key(args.sender_public)
            verify_envelope(envelope, sender)
            print("VALID: package signature and sender fingerprint verified.")
            return 0

        if args.command == "inspect":
            envelope = load_package(args.package)
            print(json.dumps({
                "format": envelope["format"],
                "version": envelope["version"],
                "algorithms": envelope["algorithms"],
                "metadata": envelope["metadata"],
            }, indent=2))
            return 0

    except (SecureShareError, OSError, ValueError, FileExistsError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
