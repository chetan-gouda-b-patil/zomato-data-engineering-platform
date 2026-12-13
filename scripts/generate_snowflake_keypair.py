import os
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


KEY_DIR = Path(__file__).resolve().parents[1] / "keys"

PRIVATE_KEY_PATH = KEY_DIR / "rsa_key.p8"
PUBLIC_KEY_PATH = KEY_DIR / "rsa_key.pub"


def main():
    KEY_DIR.mkdir(parents=True, exist_ok=True)

    if PRIVATE_KEY_PATH.exists() or PUBLIC_KEY_PATH.exists():
        raise FileExistsError(
            "RSA key files already exist. "
            "Aborting to prevent accidental key replacement."
        )

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )

    private_key_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    public_key_bytes = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    fd = os.open(PRIVATE_KEY_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(private_key_bytes)
    PUBLIC_KEY_PATH.write_bytes(public_key_bytes)

    print("[SUCCESS] RSA key pair generated")
    print(f"Private key: {PRIVATE_KEY_PATH}")
    print(f"Public key : {PUBLIC_KEY_PATH}")
    print("Key size   : 2048 bits")
    print("Algorithm  : RSA")


if __name__ == "__main__":
    main()