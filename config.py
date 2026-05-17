"""
League Death Workout Overlay — Configuration
Edit these values to change how the overlay behaves.
"""

# ── League Live Client Data API ───────────────────────────────────────
# This runs locally on the streamer's machine while a game is active.
# No API key needed — it's the in-game endpoint.
LEAGUE_API_URL = "https://127.0.0.1:2999/liveclientdata/activeplayer"
LEAGUE_SCORES_URL = "https://127.0.0.1:2999/liveclientdata/playerscores"
LEAGUE_GAME_STATS_URL = "https://127.0.0.1:2999/liveclientdata/gamestats"

# How often to check for new deaths, in seconds
POLL_INTERVAL = 2

# ── Exercise rules ─────────────────────────────────────────────────────
# Each death adds this many reps. Three exercises so streamers can vary.
REPS_PER_DEATH = {
    "pushups":      5,
    "situps":       5,
    "jumping_jacks": 10,
}

# If total deaths in a game exceed this, trigger the silly punishment
BACKFLIP_THRESHOLD = 50
BACKFLIP_MESSAGE = "50+ deaths. You owe the stream a BACKFLIP."

# ── Server settings ────────────────────────────────────────────────────
# The overlay web page and backend talk over this local port
SERVER_PORT = 8080

# ── Sound effects ──────────────────────────────────────────────────────
# Files live in the /sounds folder. Add your own meme sounds here.
# The overlay plays one at random from this list on each death.
DEATH_SOUNDS = [
    "death1.mp3",
    "death2.mp3",
    "death3.mp3",
]

# Played once when the backflip threshold is crossed
BACKFLIP_SOUND = "backflip.mp3"
