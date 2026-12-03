"""Run once on your own computer to pair DEVIreg Smart and create devismart.json."""
import asyncio
import json
from pathlib import Path

from pydevismart import create_private_key, pair_and_fetch_config
from pydevismart.manager import GridManager


async def main():
    otp = input("Enter the temporary code from DEVI Smart > Settings > Share house: ").strip()
    if not otp:
        raise SystemExit("No pairing code entered.")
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
        Path("devismart.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
        print(f"Saved devismart.json; found {len(house.rooms)} thermostat(s).")
        print("IMPORTANT: Treat this file as a password. Do not upload it to GitHub or send it in chat.")
    finally:
        await manager.close()


if __name__ == "__main__":
    asyncio.run(main())
