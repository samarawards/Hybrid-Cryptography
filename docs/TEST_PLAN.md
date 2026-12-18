# Test Plan

| ID | Scenario | Expected result |
|---|---|---|
| T01 | Valid text package | Exact plaintext is recovered |
| T02 | Binary and empty files | Exact bytes, including empty content, are recovered |
| T03 | Ciphertext alteration | RSA-PSS verification fails before decryption |
| T04 | Metadata alteration | RSA-PSS verification fails |
| T05 | Wrong sender public key | Sender fingerprint check fails |
| T06 | Wrong recipient private key | Recipient fingerprint check fails |
| T07 | Missing/extra package field | Parser rejects the package |
| T08 | Invalid nonce length | Parser rejects the package |
| T09 | Path-traversal filename | Parser rejects the package |
| T10 | Passphrase-protected RSA key storage | Key is encrypted at rest; wrong passphrase is rejected; correct passphrase loads the key |

Run `python -m unittest discover -s tests -v`. Expected results and the actual execution log are captured in `results/test_results.txt`.
