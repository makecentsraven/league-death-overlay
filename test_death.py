"""
Run this to simulate a death and test the overlay reacts correctly.
Make sure server.py is already running when you run this.
"""
import asyncio
import aiohttp

async def simulate_death():
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect('ws://localhost:8080/ws') as ws:
            # Send a fake death event directly to the overlay
            import json
            await ws.send_str(json.dumps({
                "type": "death",
                "new_deaths": 1,
                "state": {
                    "deaths": 1,
                    "in_game": True,
                    "reps": {
                        "pushups": 5,
                        "situps": 5,
                        "jumping_jacks": 10,
                    },
                    "backflip": False,
                },
                "sounds": ["death1.mp3"]
            }))
            print("Death event sent — check the overlay in your browser.")
            await asyncio.sleep(1)

asyncio.run(simulate_death())