"""Pair DEVIreg thermostats in GitHub Actions and store only encrypted config."""
import asyncio
import base64
import json
import os
import secrets
from pathlib import Path

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from pydevismart import create_private_key, pair_and_fetch_config
from pydevismart.manager import GridManager


def derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600_000)
    return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))


async def main():
    otp = os.environ["DEVISMART_PAIRING_CODE"].strip()
    password = os.environ["CONFIG_ENCRYPTION_PASSWORD"]
    if len(password) < 20:
        raise SystemExit("CONFIG_ENCRYPTION_PASSWORD must be at least 20 characters.")
    if not otp:
        raise SystemExit("Missing temporary DEVI pairing code.")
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
        token = Fernet(derive_key(password, salt)).encrypt(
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
