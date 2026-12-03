import asyncio
import base64
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from pydevismart import DeviSmartDevice
from pydevismart.manager import GridManager


def load_config():
    password = os.environ["CONFIG_ENCRYPTION_PASSWORD"]
    envelope = json.loads(Path("docs/devismart.enc").read_text(encoding="utf-8"))
    salt = base64.b64decode(envelope["salt"])
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600_000)
    key = base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))
    return json.loads(Fernet(key).decrypt(envelope["token"].encode("ascii")))


async def main():
    config = load_config()
    manager = GridManager(bytes.fromhex(config["privateKey"]))
    devices = [
        DeviSmartDevice(manager.grid, bytes.fromhex(room["devicePeerID"]), name=room.get("name", "Thermostat"))
        for room in config.get("rooms", [])
    ]
    if not devices:
        raise SystemExit("No thermostats found in encrypted configuration.")
    try:
        for device in devices:
            await device.start()
        ready = await asyncio.gather(*(device.wait_for_state(35) for device in devices))
        for device, is_ready in zip(devices, ready):
            if is_ready and device.connected:
                try:
                    await device.refresh()
                except Exception as exc:
                    device.last_error = str(exc)
        await asyncio.sleep(4)
        result = {
            "updated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "thermostats": [],
        }
        for device, is_ready in zip(devices, ready):
            state = device.state
            result["thermostats"].append({
                "name": device.name,
                "connected": bool(device.connected and is_ready),
                "room_temperature": state.temperature_room,
                "floor_temperature": state.temperature_floor,
                "current_temperature": state.current_temperature,
                "target_temperature": state.target_temperature,
                "heating": state.heating,
                "control_state": state.control_state_name,
            })
        Path("docs/data.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        if not any(item["connected"] for item in result["thermostats"]):
            raise SystemExit("No thermostat returned a live state; refusing to publish an all-offline update.")
    finally:
        for device in devices:
            await device.stop()
        await manager.close()


if __name__ == "__main__":
    asyncio.run(main())
