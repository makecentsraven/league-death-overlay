# League Death Workout Overlay

A stream overlay that counts your League of Legends deaths and turns them
into exercise reps. Built for Twitch, YouTube, and Kick.

## How it works

While you play League, the game runs a local data API on your machine.
This tool reads your death count from it, and:

- Shows a live death counter on stream
- Plays a random meme sound each time you die
- Tracks how many push-ups, sit-ups, and jumping jacks you owe
- Triggers a "BACKFLIP" alert if you die 50+ times in one game
- Shows a workout summary when the game ends

No Riot API key needed — it uses the local in-game endpoint.

## Setup

1. Install Python 3.11+
2. Install the one dependency:
   ```
   pip install aiohttp
   ```
3. Put 4 sound files in the `/sounds` folder:
   - `death1.mp3`, `death2.mp3`, `death3.mp3` — played on death
   - `backflip.mp3` — played at the 50-death milestone

## Running it

1. Start the server:
   ```
   python server.py
   ```
2. In OBS, add a **Browser Source**
3. Set the URL to: `http://localhost:8080`
4. Set width 360, height 400 (adjust to taste)
5. Start a League game — the counter tracks automatically

## Customising

Open `config.py` to change:
- Reps per death for each exercise
- The backflip threshold
- How often it checks for deaths
- Which sound files play

## Roadmap

- v2: Global leaderboard with competing streamers
- v2: Webcam rep-tracking to verify exercises are actually done
- v2: CS2 support via Game State Integration
