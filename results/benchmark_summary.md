# Benchmark Summary

This is an actual local run of `benchmarks/benchmark.py`, recorded in `results/benchmark.json`. It used RSA-3072 keys, five repetitions per size, and measured the complete package encryption and decryption paths (AES-GCM, RSA-OAEP, RSA-PSS signing/verification, and JSON/Base64 processing).

## Environment
- Timestamp: 2026-12-20 04:41:22 UTC
- Python 3.14.4
- cryptography 51.0.1
- Windows 11 (build 10.0.26300)
- Processor: AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD
- 12 logical CPUs
- RSA key size: 3072 bits

## Measurements

| Input size | JSON package size | Encrypt mean | Decrypt mean | Encrypt throughput | Decrypt throughput |
|---:|---:|---:|---:|---:|---:|
| 1 KiB | 2,928 B | 2.198 ms | 2.080 ms | 0.444 MiB/s | 0.469 MiB/s |
| 100 KiB | 138,100 B | 2.683 ms | 2.767 ms | 36.399 MiB/s | 35.296 MiB/s |
| 1 MiB | 1,399,670 B | 13.921 ms | 14.799 ms | 71.832 MiB/s | 67.570 MiB/s |

## Interpretation

The fixed RSA and envelope-processing overhead is proportionally significant for a 1 KiB input. At larger sizes, measured throughput increases because AES-GCM processes more bytes while asymmetric operations contribute a comparatively fixed component. The JSON/Base64 container increases package size to about 1.33 MiB for a 1 MiB input, consistent with Base64 expansion plus metadata and signature overhead. These are machine-specific observations from five runs, not a general performance guarantee. No confidence intervals or cross-machine comparisons are claimed.
