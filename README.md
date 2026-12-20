# Secure File Sharing System (SFS)

**Individual Cryptography and Information Security final project**  
**Author:** Samara Wardasadiya  
**Student ID:** `F1D02410023`  
**GitHub URL:** https://github.com/samarawards/Hybrid-Cryptography  
**Release:** `v1.0.0`  
**Course:** Cryptography and Information Security (MKL1304132)  
**Project topic:** Secure File Sharing System (RTM suggested topic no. 3)

> **Status:** Runnable educational prototype, repository published at https://github.com/samarawards/Hybrid-Cryptography. The recorded Windows 11 test and benchmark evidence is included under `results/`. Re-run the tests on the assessment machine before submission.

## 1. Overview

SFS is a command-line prototype that allows a sender to create an encrypted file package for a recipient. It uses hybrid encryption:

1. **AES-256-GCM** encrypts the file contents and authenticates the public metadata.
2. **RSA-OAEP with SHA-256** encrypts (wraps) the one-time AES file key for the recipient.
3. **RSA-PSS with SHA-256** signs the package so a recipient can authenticate the sender and detect package modification.
4. **SHA-256** derives stable fingerprints for public-key identification.

The recipient verifies the sender's signature and key fingerprint before attempting decryption. The recipient then checks its own public-key fingerprint, unwraps the AES key, and authenticates/decrypts the file. The sender public key must be obtained through a trusted out-of-band channel; a key embedded in the package would not establish identity.

## 2. Security scope

### In scope
- Confidentiality of file contents against parties without the recipient's private key.
- Detection of ciphertext, wrapped-key, and metadata modification.
- Sender authentication relative to a trusted sender public key.
- Rejection of a package addressed to another recipient key.
- Reproducible functional and negative tests.

### Out of scope / limitations
- No user accounts, network transport, persistent server, access-control database, revocation service, certificate authority, or multi-recipient envelope.
- No protection if sender or recipient private keys are stolen, or if an endpoint is compromised.
- No forward secrecy or post-quantum security. RSA is used to match the assignment's suggested mechanisms and for a clear hybrid-encryption demonstration.
- The prototype reads a whole file into memory and stores Base64 ciphertext in JSON, so it is not optimized for very large files. The benchmark is limited to the tested data sizes.
- A valid signature proves possession of the corresponding private key, not the real-world identity of its owner. Public-key fingerprints must be authenticated out of band.
- No anti-replay or message-expiry service is implemented. A recipient can receive the same valid package more than once.
- This is an academic prototype, not a production file-transfer service.

## 3. Requirements

- Python 3.10 or later
- `cryptography` Python package (installed from `requirements.txt`)

## 4. Installation

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
```

Run commands from the repository root. Alternatively, use `python -m secure_share.cli` with `PYTHONPATH=src` if the package has not been installed in editable mode.

## 5. User manual

### 5.1 Generate keys

Generate a key pair for Alice (sender) and Bob (recipient). The program prompts for a private-key passphrase. Press Enter only for a deliberate unencrypted-key demonstration.

```bash
secure-share keygen --out-dir keys/alice --name alice
secure-share keygen --out-dir keys/bob --name bob
```

Each key pair contains a PKCS#8 private key and a SubjectPublicKeyInfo public key. The private key file is created with owner-only permissions on POSIX systems. Share public keys only. Transfer and verify public-key fingerprints through a trusted channel before use.

### 5.2 Encrypt and sign a file

```bash
secure-share encrypt examples/sample.txt --recipient-public keys/bob/bob_public.pem --sender-private keys/alice/alice_private.pem --passphrase --out output/sample.sfs
```

The `--passphrase` flag prompts for Alice's private-key passphrase. The resulting `.sfs` file contains the encrypted data, wrapped file key, metadata, and digital signature.

### 5.3 Verify a package without decrypting

```bash
secure-share verify output/sample.sfs --sender-public keys/alice/alice_public.pem
```

A successful verification prints `VALID`. This verifies the envelope signature and confirms that the trusted sender public key matches the signed sender fingerprint. It does not decrypt the file.

### 5.4 Decrypt a package

```bash
secure-share decrypt output/sample.sfs --recipient-private keys/bob/bob_private.pem --sender-public keys/alice/alice_public.pem --passphrase --out recovered/sample.txt
```

The output file is written only after signature verification and successful authenticated decryption. Existing output files are not overwritten unless `--force` is supplied.

### 5.5 Inspect non-secret metadata

```bash
secure-share inspect output/sample.sfs
```

This prints format, algorithms, filename, file size, UTC creation time, and public-key fingerprints. It does not print the AES file key or plaintext.

## 6. Tests and evidence

Run unit tests:

```bash
python -m unittest discover -s tests -v
```

Run benchmark:

```bash
python benchmarks/benchmark.py --iterations 5 --output results/benchmark.json
```

The committed `results/test_results.txt`, `results/benchmark.json`, and `results/benchmark_summary.md` record a Windows 11 run using Python 3.14.4 and cryptography 51.0.1. The recorded test run passed all 10 tests in 0.548 seconds. The benchmark used RSA-3072 keys and five repetitions per input size. Re-run both scripts on the assessment machine because performance depends on hardware and software versions.

Test coverage includes valid text/binary/empty-file round trips, ciphertext tampering, metadata tampering, wrong sender key, wrong recipient key, malformed package fields, invalid nonce length, and path-traversal metadata.

## 7. Repository structure

```text
secure_file_sharing/
├── src/secure_share/       # cryptographic core and CLI
├── tests/                  # functional and negative unit tests
├── benchmarks/             # reproducible benchmark script
├── docs/                   # threat model, architecture, test plan
├── examples/               # non-sensitive sample input
├── results/                # actual local test and benchmark evidence
├── paper/                  # editable Word paper source and four-page conference PDF
├── README.md
├── requirements.txt
├── pyproject.toml
└── .gitignore
```

## 8. Reproducibility and AI-use disclosure

The implementation and documentation were prepared with AI assistance. The student must review the cryptographic design, understand every command and source file, reproduce the tests, verify the citations, and make any required corrections before submission. AI assistance does not replace responsibility for the accuracy of code, sources, or results.

## 9. Conference paper files

The `paper/` directory contains the editable `Secure_File_Sharing_Conference_Paper.docx`, its four-page PDF export, and the build script. The paper records student ID F1D02410023 and the published GitHub repository URL.

## 10. GitHub publication

The repository is published at https://github.com/samarawards/Hybrid-Cryptography. The `main` branch tracks `origin/main`. Ensure the final updated files are committed and pushed before submission.

## 11. References

The protocol choices are based on the standards and implementation guidance listed in the conference paper and in `docs/REFERENCES.md`.
