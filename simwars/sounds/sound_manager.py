import time
import vlc
from simwars.paths import SOUND_DIR
import random
import wave

def get_audio_length(filename):
    with wave.open(str(filename), "rb") as wav:
        frames = wav.getnframes()
        rate = wav.getframerate()
        return frames / float(rate)

def play_file(file_path, sleep:bool):
    player = vlc.MediaPlayer(file_path)
    player.play()
    if sleep:
        time.sleep(get_audio_length(file_path))

def play_gondor():
    hobbit_files = [f"on_buy/#Gondor-{'0'+str(num+1) if num+1 < 10 else str(num+1)}.wav" for num in range(2)]
    play_file(SOUND_DIR / random.choice(hobbit_files), False)

def play_hobbit():
    hobbit_files = [f"on_buy/hobbits/Hobbits-{'0'+str(num+1) if num+1 < 10 else str(num+1)}.wav" for num in range(10)]
    play_file(SOUND_DIR / random.choice(hobbit_files), False)

def play_rohan():
    play_file(SOUND_DIR / "on_buy/#Eorlingas.wav", False)

def play_ent():
    play_file(SOUND_DIR / "on_buy/#Ent.wav", False)

def play_dunedain():
    play_file(SOUND_DIR / "on_buy/#Dunedain.wav", False)

def buy_oliphaunt(sleep=False):
    play_file(SOUND_DIR / "on_buy/#Oliphaunt.wav", sleep)

def background_gondolin(sleep=False):
    play_file(SOUND_DIR / "Gondolin_background.wav", False)

def background_harad(sleep=False):
    play_file(SOUND_DIR / "Harad_background.wav", False)

def background_goblin_town(sleep=False):
    play_file(SOUND_DIR / "Goblin_town_background.wav", False)

def background_isengard(sleep=False):
    play_file(SOUND_DIR / "Isengard_background.wav", False)

def play_ring():
    play_file(SOUND_DIR / "Ring_Intro.wav", False)

def play_drums():
    play_file(SOUND_DIR / random.choice(["Drums.wav", "Drums2.wav"]), False)

def buy_unit(unit, sleep=False):
    play_file(SOUND_DIR / f"on_buy/#{unit}.wav", sleep)

creature_keys = ["Gandalf", "Aragorn", "Balrog", "Saruman", "Fangorn", "Grond", "Witch-King", "Elrond", "Elendil", "Ghan-buri-Ghan", "Boromir",
                 "Legolas", "Durin", "HaradrimMumakil", "CaveTroll", "TrollKing", "Ar-Pharazon", "HaradrimStandardBearer", "Helm", "MountainDwarfWarHorner", "Eorl",
                 "NazgulMounted", "Nazgul", "Shelob", "GreatEagle", "GoblinFanatic"]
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
# globals()[f"buy_{key.lower().replace("-", "_")}"

region_backgrounds = {
    key.replace(" ", "_").lower(): globals().get(f"background_{key.replace(" ", "_").lower()}", lambda: round(1))
    for key in regions
}