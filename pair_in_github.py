"""Pair DEVIreg thermostats and store only encrypted configuration."""
import asyncio
import base64
import json
import os
import secrets
from pathlib import Path

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from pydevismart import create_private_key, pair_and_fetch_config
from pydevismart.manager import GridManager


def derive_key(password: str, salt: bytes, length: int = 32) -> bytes:
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=length, salt=salt, iterations=600_000)
    return kdf.derive(password.encode("utf-8"))


def decrypt_pairing_code(value: str, password: str) -> str:
    """Decrypt v1:salt:nonce:ciphertext produced by docs/pair-code.html."""
    try:
        version, salt_text, nonce_text, ciphertext_text = value.strip().split(":")
        if version != "v1":
            raise ValueError("Unsupported encrypted-code format.")
        decode = lambda item: base64.urlsafe_b64decode(item + "=" * (-len(item) % 4))
        salt, nonce, ciphertext = map(decode, (salt_text, nonce_text, ciphertext_text))
        plaintext = AESGCM(derive_key(password, salt)).decrypt(nonce, ciphertext, b"DEVI-pairing-code-v1")
        return plaintext.decode("utf-8").strip()
    except Exception as exc:
        raise SystemExit("Could not decrypt the pairing code. Check the password and encrypted input.") from exc


async def main():
    password = os.environ["CONFIG_ENCRYPTION_PASSWORD"]
    if len(password) < 20:
        raise SystemExit("CONFIG_ENCRYPTION_PASSWORD must be at least 20 characters.")
    encrypted_code = os.environ.get("DEVISMART_PAIRING_CODE_ENCRYPTED", "")
    if not encrypted_code:
        raise SystemExit("Missing encrypted pairing code. Start the workflow with its encrypted_code input.")
    otp = decrypt_pairing_code(encrypted_code, password)
    if not otp:
        raise SystemExit("The decrypted pairing code is empty.")

    key = create_private_key()
    manager = GridManager(key)
    try:
        grid = await manager.grid()
        house = await pair_and_fetch_config(grid, otp, "Temperature monitor")
        config = {
            "privateKey": key.hex(),
            "peerId": grid.peer_id_hex,
            "userName": "Temperature monitor",
            "houseName": house.house_name,
            "homePeerId": house.house_peer_id,
            "rooms": [
                {"name": room.name, "devicePeerID": room.peer_id, "zone": room.zone}
                for room in house.rooms
            ],
        }
        salt = secrets.token_bytes(16)
        token = Fernet(base64.urlsafe_b64encode(derive_key(password, salt))).encrypt(
            json.dumps(config, separators=(",", ":")).encode("utf-8")
        )
        envelope = {
            "format": "fernet-pbkdf2-sha256",
            "salt": base64.b64encode(salt).decode("ascii"),
            "token": token.decode("ascii"),
        }
        Path("docs/devismart.enc").write_text(json.dumps(envelope, indent=2), encoding="utf-8")
        print(f"Pairing completed. Found {len(house.rooms)} thermostat(s). Encrypted configuration saved.")
    finally:
        await manager.close()


if __name__ == "__main__":
    asyncio.run(main())
