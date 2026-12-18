# Threat Model and Security Requirements

## System context

SFS transfers an encrypted package from one sender to one intended recipient. The adversary may observe, copy, replay, replace, or modify the package while it is stored or transferred. The adversary may know the algorithms and public keys. The sender and recipient private keys are assumed to remain secret, and both parties obtain the other party's public key through an independently authenticated channel.

## Assets
- Plaintext file contents.
- Sender and recipient private keys.
- Per-file AES-256 key.
- Integrity and authenticity of the package metadata and encrypted payload.

## Adversary capabilities
- Read and retain the `.sfs` package.
- Modify JSON metadata, nonce, wrapped key, ciphertext, or signature.
- Substitute an attacker's public key or attempt to use a different recipient private key.
- Replay a previously valid package.
- Attempt malformed input to trigger parser or cryptographic errors.

## Security requirements and controls

| Requirement | Design control | Evidence |
|---|---|---|
| File confidentiality | Fresh random 256-bit AES key per file; AES-GCM encryption | Successful round-trip; wrong recipient is rejected |
| Payload and metadata integrity | GCM authentication tag; metadata included as AAD | Tampering tests |
| Sender authentication | RSA-PSS/SHA-256 signature over canonical package content; sender fingerprint compared with trusted public key | Valid signature and wrong-sender tests |
| Recipient key binding | SHA-256 fingerprint of recipient public key is checked before unwrap | Wrong-recipient test |
| Key confidentiality | RSA-OAEP/SHA-256 wraps the AES key | End-to-end recipient decryption |
| Parser robustness | Exact field set, format/version, Base64, nonce-length, metadata validation | Malformed-field and nonce tests |
| Safe output behavior | No overwrite by default; basename-only filename metadata | Path-traversal and output policy |

## Trust assumptions
1. Public keys are authenticated out of band. A fingerprint received through the same untrusted channel as the package is not a trust anchor.
2. Private keys are protected by the operating system and preferably encrypted using a strong passphrase.
3. The Python runtime, the `cryptography` package, and the host operating system are not compromised.
4. The recipient verifies the expected sender key rather than accepting an arbitrary supplied key.

## Residual risks and limitations
- A compromised private key enables impersonation or decryption for packages protected by that key. Key rotation and revocation are operational processes not implemented here.
- Replay is not prevented. A production protocol would require a trusted message identifier, recipient-side replay database, expiration policy, and authenticated clock assumptions.
- The implementation uses whole-file memory buffers and a JSON/Base64 container. Very large input files can exhaust memory.
- The filename is signed and path separators are rejected, but filenames and other metadata remain visible.
- RSA is not post-quantum. The design is a teaching prototype, not a recommendation for long-lived high-value data.
- There is no certificate path validation or identity proof. RSA-PSS verifies key possession only.
- No network protocol, secure deletion, malware scanning, or endpoint hardening is provided.
