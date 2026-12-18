# Architecture and Package Format

## Component view

```mermaid
flowchart LR
    A[Sender input file] --> B[Generate random 256-bit AES key]
    B --> C[AES-256-GCM encrypts file]
    B --> D[RSA-OAEP wraps AES key]
    C --> E[Build canonical package]
    D --> E
    E --> F[RSA-PSS signs package]
    F --> G[Encrypted .sfs JSON package]
    G --> H[Recipient verifies sender fingerprint and signature]
    H --> I[Recipient RSA-OAEP unwraps AES key]
    I --> J[AES-GCM authenticates and decrypts]
    J --> K[Recovered file]
```

## Package fields

| Field | Purpose | Confidential? |
|---|---|---|
| `format`, `version` | Container identification | No |
| `algorithms` | Algorithm suite identifiers | No |
| `metadata.filename`, `size_bytes`, `created_utc` | File metadata | No |
| `metadata.sender_fingerprint` | SHA-256 identity reference for sender public key | No |
| `metadata.recipient_fingerprint` | SHA-256 identity reference for recipient public key | No |
| `nonce` | 96-bit AES-GCM nonce | No |
| `wrapped_key` | AES key encrypted with recipient RSA-OAEP public key | Cryptographically protected |
| `ciphertext` | AES-256-GCM output including authentication tag | Yes |
| `signature` | RSA-PSS signature over all previous fields | No |

The GCM additional authenticated data (AAD) is canonical JSON containing `format`, `version`, `algorithms`, and `metadata`. The RSA-PSS signature covers the canonical JSON serialization of every envelope field except `signature`, including the nonce, wrapped key, and ciphertext. Canonical JSON uses sorted keys and compact separators so both parties sign and verify identical bytes.

## Processing sequence

1. Sender loads recipient's trusted RSA public key and its own RSA private key.
2. Sender generates a fresh random 32-byte AES key and 12-byte random nonce.
3. Sender AES-GCM encrypts the file with the canonical header as AAD.
4. Sender RSA-OAEP encrypts the AES key using SHA-256 and MGF1-SHA-256.
5. Sender signs the full package body using RSA-PSS, SHA-256, MGF1-SHA-256, and maximum salt length.
6. Recipient validates the structure and sender fingerprint, then verifies RSA-PSS before decryption.
7. Recipient checks its own public-key fingerprint, unwraps the AES key, and runs AES-GCM authenticated decryption.
8. The program writes plaintext only after all checks succeed.

## Algorithm parameters
- AES key: 256 bits.
- AES-GCM nonce: 96 bits (12 bytes), freshly generated for each fresh per-file key.
- GCM tag: 128 bits (provided by the `cryptography` AESGCM API).
- RSA: 3072-bit keys generated with public exponent 65537.
- RSA-OAEP: SHA-256, MGF1-SHA-256, label `None`.
- RSA-PSS: SHA-256, MGF1-SHA-256, maximum salt length.
- Public-key fingerprint: SHA-256 over DER SubjectPublicKeyInfo.

Because every file uses a fresh independently generated AES key, the random nonce is paired with a new key for each encryption. A production system must still manage key/nonce generation and key lifetimes carefully, especially if the architecture changes to reuse a content-encryption key.
