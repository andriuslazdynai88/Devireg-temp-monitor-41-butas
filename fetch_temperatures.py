import asyncio
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from pydevismart import DeviSmartDevice
from pydevismart.manager import GridManager


async def main():
    raw = os.environ.get("DEVISMART_CONFIG", "")
    if not raw:
        raise SystemExit("Missing DEVISMART_CONFIG repository secret.")
    config = json.loads(raw)
    manager = GridManager(bytes.fromhex(config["privateKey"]))
    devices = [
        DeviSmartDevice(manager.grid, bytes.fromhex(room["devicePeerID"]), name=room.get("name", "Thermostat"))
        for room in config.get("rooms", [])
    ]
    if not devices:
        raise SystemExit("No thermostats found in the saved configuration.")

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
                "last_error": None if device.connected else device.last_error,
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
