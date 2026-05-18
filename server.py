"""
League Death Workout Overlay — Backend Server

What this does:
1. Polls the League of Legends Live Client Data API for your death count
2. Detects when a new death happens
3. Pushes that event to the browser overlay over a websocket
4. Serves the overlay web page for OBS to display

Run this with:  python server.py
Then add http://localhost:8080 as a Browser Source in OBS.
"""

import asyncio
import json
import urllib.request
import ssl
from aiohttp import web

from config import (
    LEAGUE_SCORES_URL, LEAGUE_GAME_STATS_URL,
    POLL_INTERVAL, SERVER_PORT, REPS_PER_DEATH,
    BACKFLIP_THRESHOLD, BACKFLIP_MESSAGE, DEATH_SOUNDS, BACKFLIP_SOUND
)

# The League API uses a self-signed certificate on localhost.
# This context lets us connect to it without certificate errors.
# This is safe — it only ever talks to 127.0.0.1, your own machine.
SSL_CONTEXT = ssl.create_default_context()
SSL_CONTEXT.check_hostname = False
SSL_CONTEXT.verify_mode = ssl.CERT_NONE


# ── Game state — tracked while the server runs ────────────────────────
class GameState:
    def __init__(self):
        self.reset()

    def reset(self):
        self.deaths = 0
        self.in_game = False
        self.backflip_triggered = False
        self.test_mode = False
        

    def to_dict(self):
        """Package current state for sending to the overlay."""
        total_reps = {
            name: self.deaths * per_death
            for name, per_death in REPS_PER_DEATH.items()
        }
        return {
            "deaths": self.deaths,
            "in_game": self.in_game,
            "reps": total_reps,
            "backflip": self.deaths >= BACKFLIP_THRESHOLD,
        }


state = GameState()

# All connected overlay browsers — usually just one (OBS)
connected_overlays = set()


def fetch_league_data(url: str):
    """
    Query a League Live Client endpoint.
    Returns parsed JSON, or None if no game is running.
    """
    try:
        request = urllib.request.Request(url)
        with urllib.request.urlopen(
            request, context=SSL_CONTEXT, timeout=2
        ) as response:
            return json.loads(response.read().decode())
    except Exception:
        # No game running, or League not open — this is normal
        return None

async def test_death_handler(request):
    """Hit this URL to simulate a death — for testing only."""
    from config import DEATH_SOUNDS, REPS_PER_DEATH
    state.deaths += 1
    state.in_game = True
    state.test_mode = True
    reps = {k: state.deaths * v for k, v in REPS_PER_DEATH.items()}
    await broadcast({
        "type": "death",
        "new_deaths": 1,
        "state": {
            "deaths": state.deaths,
            "in_game": True,
            "reps": reps,
            "backflip": state.deaths >= 50,
        },
        "sounds": DEATH_SOUNDS,
    })
    return web.Response(text=f"Death simulated. Total: {state.deaths}")

async def broadcast(message: dict):
    """Send a message to every connected overlay browser."""
    if not connected_overlays:
        return
    data = json.dumps(message)
    for ws in list(connected_overlays):
        try:
            await ws.send_str(data)
        except Exception:
            connected_overlays.discard(ws)


async def poll_league():
    """
    The main loop. Runs forever in the background.
    Checks the League API every POLL_INTERVAL seconds.
    """
    print("Polling for League games...")

    while True:
        scores = fetch_league_data(LEAGUE_SCORES_URL)

        if scores is None:
            # No active game
            if state.in_game and not state.test_mode:
                # Game just ended — send the summary
                print(f"Game ended. Final deaths: {state.deaths}")
                await broadcast({
                    "type": "game_end",
                    "state": state.to_dict(),
                })
                state.reset()
            await asyncio.sleep(POLL_INTERVAL)
            continue

        # A game is running
        if not state.in_game:
            print("Game detected — tracking deaths.")
            state.in_game = True

        current_deaths = scores.get("deaths", 0)

        # Did the player die since last check?
        if current_deaths > state.deaths:
            new_deaths = current_deaths - state.deaths
            state.deaths = current_deaths
            print(f"Death detected. Total: {state.deaths}")

            await broadcast({
                "type": "death",
                "new_deaths": new_deaths,
                "state": state.to_dict(),
                "sounds": DEATH_SOUNDS,
            })

            # Check for the backflip milestone
            if (state.deaths >= BACKFLIP_THRESHOLD
                    and not state.backflip_triggered):
                state.backflip_triggered = True
                await broadcast({
                    "type": "backflip",
                    "message": BACKFLIP_MESSAGE,
                    "sound": BACKFLIP_SOUND,
                })

        await asyncio.sleep(POLL_INTERVAL)


# ── Web routes ─────────────────────────────────────────────────────────

async def serve_overlay(request):
    """Serve the overlay HTML page."""
    return web.FileResponse('./overlay.html')


async def websocket_handler(request):
    """
    Handle the websocket connection from the overlay browser.
    This is how the backend pushes death events to the page in real time.
    """
    ws = web.WebSocketResponse()
    await ws.prepare(request)

    connected_overlays.add(ws)
    print("Overlay connected.")

    # Send current state immediately so the overlay isn't blank
    await ws.send_str(json.dumps({
        "type": "sync",
        "state": state.to_dict(),
    }))

    try:
        async for msg in ws:
            # The overlay can send messages back — used later for
            # the "mark exercise complete" button
            if msg.type == web.WSMsgType.TEXT:
                data = json.loads(msg.data)
                print(f"Overlay says: {data}")
    finally:
        connected_overlays.discard(ws)
        print("Overlay disconnected.")

    return ws


async def start_background_tasks(app):
    """Start the League polling loop when the server starts."""
    app['poller'] = asyncio.create_task(poll_league())


async def cleanup_background_tasks(app):
    """Stop the polling loop cleanly when the server stops."""
    app['poller'].cancel()


def main():
    app = web.Application()
    app.router.add_get('/', serve_overlay)
    app.router.add_get('/ws', websocket_handler)
    # Serve the sounds folder so the overlay can play audio files
    app.router.add_static('/sounds/', path='./sounds', name='sounds')

    app.on_startup.append(start_background_tasks)
    app.on_cleanup.append(cleanup_background_tasks)

    print(f"\nLeague Death Workout Overlay")
    print(f"Overlay running at: http://localhost:{SERVER_PORT}")
    print(f"Add that URL as a Browser Source in OBS.\n")
    app.router.add_get('/test-death', test_death_handler)  # For testing without League
    web.run_app(app, port=SERVER_PORT)


if __name__ == "__main__":
    main()
