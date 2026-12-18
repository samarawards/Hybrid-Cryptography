# Benchmark Summary

This is an actual local run of `benchmarks/benchmark.py`, not a modeled estimate. The benchmark used RSA-3072 keys, five repetitions per size, and measured the complete package encryption and decryption paths (AES-GCM, RSA-OAEP, RSA-PSS signing/verification, and JSON/Base64 processing).

## Environment
- Timestamp: 2026-12-18 09:08:37 UTC
- Python 3.13.5
- cryptography 46.0.4
- Linux x86_64, kernel 6.18.64, glibc 2.41
- 5 logical CPUs reported by the runtime (processor model not exposed)

## Measurements

| Input size | JSON package size | Encrypt mean | Decrypt mean | Encrypt throughput | Decrypt throughput |
|---:|---:|---:|---:|---:|---:|
| 1 KiB | 2,928 B | 1.808 ms | 1.283 ms | 0.540 MiB/s | 0.761 MiB/s |
| 100 KiB | 138,100 B | 2.660 ms | 2.761 ms | 36.713 MiB/s | 35.373 MiB/s |
| 1 MiB | 1,399,670 B | 23.129 ms | 20.101 ms | 43.236 MiB/s | 49.748 MiB/s |

## Interpretation

The fixed RSA and envelope-processing overhead is proportionally significant for a 1 KiB input. At larger sizes, the measured throughput increases because AES-GCM processes more bytes while the asymmetric operations remain approximately fixed-cost. The JSON/Base64 container increases package size to about 1.33 MiB for a 1 MiB input, consistent with Base64 expansion plus metadata and signature overhead. These are machine-specific observations from a small sample, not a general performance guarantee. No confidence intervals or cross-machine comparisons are claimed.
