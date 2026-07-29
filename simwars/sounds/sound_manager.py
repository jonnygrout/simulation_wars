import time
import vlc
from simwars.paths import SOUND_DIR

def buy_aragorn(sleep=False):
    player = vlc.MediaPlayer(SOUND_DIR / "#Aragorn.wav")
    player.play()
    if sleep:
        time.sleep(13)

def buy_gandalf(sleep=False):
    player = vlc.MediaPlayer(SOUND_DIR / "#Gandalf.wav")
    player.play()
    if sleep:
        time.sleep(4)

def background_gondolin(sleep=False):
    player = vlc.MediaPlayer(SOUND_DIR / "Gondolin_background.wav")
    player.play()

def play_ring():
    player = vlc.MediaPlayer(SOUND_DIR / "Ring_Intro.wav")
    player.play()

creature_keys = ["Gandalf", "Aragorn"]
regions = [
    "Goblin town",
    "Harad",
    "Mirkwood",
    "Isengard",
    "Rohan",
    "Gondor",
    "Khazad-dum",
    "Numenor",
    "Gondolin",
    "Mordor",
]

creature_music = {
    key: globals()[f"buy_{key.lower()}"]
    for key in creature_keys
}

region_backgrounds = {
    key.replace(" ", "_").lower(): globals().get(f"background_{key.replace(" ", "_").lower()}", lambda: round(1))
    for key in regions
}