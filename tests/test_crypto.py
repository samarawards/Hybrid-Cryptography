import copy
import tempfile
import unittest
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import rsa

from secure_share.crypto import (
    DecryptionError,
    PackageFormatError,
    SignatureVerificationError,
    decrypt_bytes,
    encrypt_bytes,
    generate_rsa_keypair,
    load_private_key,
    load_public_key,
    SecureShareError,
    verify_envelope,
)


class SecureShareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.alice_private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.bob_private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.mallory_private = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    def make_package(self, data=b"confidential test payload", name="report.txt"):
        return encrypt_bytes(data, name, self.bob_private.public_key(), self.alice_private)

    def test_round_trip_text(self):
        data = b"Confidential report: Q4 planning."
        package = self.make_package(data)
        name, recovered = decrypt_bytes(package, self.bob_private, self.alice_private.public_key())
        self.assertEqual(name, "report.txt")
        self.assertEqual(recovered, data)

    def test_round_trip_binary_and_empty_file(self):
        for data in (bytes(range(256)) * 4, b""):
            package = self.make_package(data, "binary.bin")
            _, recovered = decrypt_bytes(package, self.bob_private, self.alice_private.public_key())
            self.assertEqual(recovered, data)

    def test_tampered_ciphertext_is_rejected(self):
        package = self.make_package()
        changed = copy.deepcopy(package)
        changed["ciphertext"] = changed["ciphertext"][:-4] + ("AAAA" if changed["ciphertext"][-4:] != "AAAA" else "BBBB")
        with self.assertRaises(SignatureVerificationError):
            decrypt_bytes(changed, self.bob_private, self.alice_private.public_key())

    def test_wrong_sender_public_key_is_rejected(self):
        package = self.make_package()
        with self.assertRaises(SignatureVerificationError):
            verify_envelope(package, self.mallory_private.public_key())

    def test_wrong_recipient_private_key_is_rejected(self):
        package = self.make_package()
        with self.assertRaises(DecryptionError):
            decrypt_bytes(package, self.mallory_private, self.alice_private.public_key())

    def test_metadata_tampering_is_rejected(self):
        package = self.make_package()
        changed = copy.deepcopy(package)
        changed["metadata"]["filename"] = "important.txt"
        with self.assertRaises(SignatureVerificationError):
            verify_envelope(changed, self.alice_private.public_key())

    def test_missing_or_extra_field_is_rejected(self):
        package = self.make_package()
        changed = copy.deepcopy(package)
        del changed["nonce"]
        with self.assertRaises(PackageFormatError):
            verify_envelope(changed, self.alice_private.public_key())
        changed = self.make_package()
        changed["unexpected"] = "value"
        with self.assertRaises(PackageFormatError):
            verify_envelope(changed, self.alice_private.public_key())

    def test_invalid_nonce_length_is_rejected(self):
        package = self.make_package()
        changed = copy.deepcopy(package)
        changed["nonce"] = "AA=="
        with self.assertRaises(PackageFormatError):
            verify_envelope(changed, self.alice_private.public_key())

    def test_filename_path_traversal_is_rejected(self):
        package = self.make_package()
        changed = copy.deepcopy(package)
        changed["metadata"]["filename"] = "../../stolen.txt"
        with self.assertRaises(PackageFormatError):
            verify_envelope(changed, self.alice_private.public_key())
        changed["metadata"]["filename"] = "..\\stolen.txt"
        with self.assertRaises(PackageFormatError):
            verify_envelope(changed, self.alice_private.public_key())

    def test_passphrase_protected_keypair_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            private_path = Path(tmp) / "owner_private.pem"
            public_path = Path(tmp) / "owner_public.pem"
            generate_rsa_keypair(private_path, public_path, passphrase="CorrectHorseBatteryStaple!", key_size=3072)
            self.assertIn(b"ENCRYPTED PRIVATE KEY", private_path.read_bytes()[:80])
            with self.assertRaises(SecureShareError):
                load_private_key(private_path, "wrong-passphrase")
            loaded_private = load_private_key(private_path, "CorrectHorseBatteryStaple!")
            loaded_public = load_public_key(public_path)
            self.assertEqual(loaded_private.public_key().public_numbers(), loaded_public.public_numbers())


if __name__ == "__main__":
    unittest.main(verbosity=2)
