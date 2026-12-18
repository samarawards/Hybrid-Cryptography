#!/usr/bin/env python3
"""Reproducible local benchmark for full package encrypt/decrypt operations."""
from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import cryptography
from cryptography.hazmat.primitives.asymmetric import rsa

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from secure_share.crypto import decrypt_bytes, encrypt_bytes  # noqa: E402


def measure(size: int, iterations: int, recipient_private, sender) -> dict:
    recipient = recipient_private.public_key()
    payload = bytes((i * 31 + 7) % 256 for i in range(size))
    enc_times = []
    dec_times = []
    package_bytes = 0
    for _ in range(iterations):
        started = time.perf_counter()
        envelope = encrypt_bytes(payload, f"benchmark_{size}.bin", recipient, sender)
        enc_times.append(time.perf_counter() - started)
        package_bytes = len(json.dumps(envelope, separators=(",", ":")).encode("utf-8"))

        started = time.perf_counter()
        _, recovered = decrypt_bytes(envelope, recipient_private, sender.public_key())
        dec_times.append(time.perf_counter() - started)
        if recovered != payload:
            raise RuntimeError("Benchmark round-trip validation failed")

    enc_avg = statistics.mean(enc_times)
    dec_avg = statistics.mean(dec_times)
    return {
        "input_bytes": size,
        "package_json_bytes": package_bytes,
        "iterations": iterations,
        "encrypt_mean_ms": round(enc_avg * 1000, 3),
        "decrypt_mean_ms": round(dec_avg * 1000, 3),
        "encrypt_mib_per_s": round((size / (1024 * 1024)) / enc_avg, 3) if enc_avg else None,
        "decrypt_mib_per_s": round((size / (1024 * 1024)) / dec_avg, 3) if dec_avg else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=5)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "benchmark.json")
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error("--iterations must be >= 1")

    print("Generating temporary 3072-bit RSA benchmark keys...")
    sender = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    recipient_private = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    sizes = [1024, 1024 * 100, 1024 * 1024]
    results = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "python": sys.version.split()[0],
            "cryptography": cryptography.__version__,
            "platform": platform.platform(),
            "processor": platform.processor() or "not reported",
            "logical_cpu_count": os.cpu_count(),
            "rsa_key_bits": 3072,
        },
        "method": "Mean end-to-end package encryption/decryption time; includes AES-GCM, RSA-OAEP, RSA-PSS, signature verification, and JSON/Base64 envelope processing. One temporary key pair reused for these benchmark trials; each file encryption still generates a fresh AES key and nonce.",
        "measurements": [measure(size, args.iterations, recipient_private, sender) for size in sizes],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    print(f"Saved: {args.output}")
