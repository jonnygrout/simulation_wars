import time
import vlc
from simwars.paths import SOUND_DIR
import random
import wave
from pathlib import Path

shorter_audio = False

vlc_instance = vlc.Instance("--quiet")

current_background = None
current_background_media = None

current_track = None
current_file = None

def pause_background():
    global current_background
    if current_background:
        current_background.pause()
    input("Background audio paused. Press Enter to resume.")
    current_background.play()

def creature_battle_sounds(units):
    global creature_battle, current_track, current_file
    random.shuffle(creature_battle)
    for creature in creature_battle:
        if any(unit.id == creature for unit in units):
            chance = sum(0.005 for unit in units if unit.id == creature)
            if current_file:
                chance -= 0.1 if creature in current_file.name else -0.05 if current_file else 0
            if random.random() < chance and not playing:
                play_file(SOUND_DIR / f"on_buy/{creature}.wav", False, True)

def finish_audio():
    global current_track
    if not current_track:
        return
    while current_track.is_playing():
        time.sleep(0.1)

def get_audio_length(filename):
    with wave.open(str(filename), "rb") as wav:
        frames = wav.getnframes()
        rate = wav.getframerate()
        return frames / float(rate)

current_background = None
current_background_list = None

def play_backgrounds(path_list, volume=55):
    global current_background, current_background_list

    if current_background:
        current_background.stop()

    media_list = vlc_instance.media_list_new()
    random.shuffle(path_list)
    for path in path_list:
        if not path.exists():
            continue
        media = vlc_instance.media_new(str(path))
        media_list.add_media(media)

    player = vlc_instance.media_list_player_new()
    player.set_media_list(media_list)
    player.set_playback_mode(vlc.PlaybackMode.loop)

    # Get the underlying MediaPlayer
    media_player = player.get_media_player()

    # Set the volume (0-100)
    media_player.audio_set_volume(volume)

    current_background = player
    current_background_list = media_list

    # Start playback
    player.play()

    # Apply a random playback speed
    if random.random() < 0.3:
        rate = random.uniform(0.8, 1.2)
        media_player.set_rate(rate)

def play_file(file_path, sleep: bool | int = False, no_overlap=False, loop=False, pause_background=False):
    global current_track, current_file
    global current_background, current_background_media

    if no_overlap and current_track and current_track.is_playing():
        return

    file_path = Path(file_path)

    if not file_path.exists():
        return

    if pause_background and current_background:
        current_background.pause()

    media = vlc_instance.media_new(str(file_path))


    player = vlc_instance.media_player_new()
    player.set_media(media)


    current_track = player
    current_file = file_path

    player.play()

    if sleep or pause_background:
        time.sleep(get_audio_length(file_path) * sleep)
        if pause_background and current_background:
            current_background.play()

def buy_oliphaunt(sleep=False):
    play_file(SOUND_DIR / "on_buy/#Oliphaunt.wav", sleep)

def background(region_name, file_path=None):
    global current_background
    if current_background:
        current_background.stop()
    region_name = region_name.replace("-", "_").replace(" ", "_")
    background_files = []
    if file_path:
        background_files.append(Path(SOUND_DIR / file_path))
    else:
        for x in range(10):
            background = Path(SOUND_DIR / f"backgrounds/{region_name}_background{x+1}.wav")
            if not background.exists():
                break
            else:
                background_files.append(background)
    if not background_files:
        return None
    play_backgrounds(background_files)

def play_item(item_name):
    t_path = f"{"#" if shorter_audio else ""}items/{item_name}.wav"
    sound = Path(SOUND_DIR / t_path)
    if not sound.exists():
        t_path = f"{"#" if not shorter_audio else ""}items/{item_name}.wav"
        sound = Path(SOUND_DIR / t_path)
        if not sound.exists():
            return None
    play_file(SOUND_DIR / t_path, False)

def buy_unit(unit, short=False, sleep=False, teir2cre=False, first_faction_buy=None):
    sound_files = []
    for x in range(15):
        if x == 0:
            t_path = f"on_buy/{"#" if ((short or teir2cre) and not first_faction_buy) else ""}{unit}.wav"
        else:
            t_path = f"on_buy/{"#" if ((short or teir2cre) and not first_faction_buy) else ""}{unit}-0{x}.wav"
        sound = Path(SOUND_DIR / t_path)
        if not sound.exists():
            if x == 0 and ((not teir2cre) or ("#" not in t_path)):
                t_path = f"on_buy/{"#" if "#" not in t_path else ""}{unit}.wav"
                sound = Path(SOUND_DIR / t_path)
                if not sound.exists():
                    break
                sound_files.append(sound._str)
            else:
                break
        else:
            sound_files.append(sound._str)
    if not sound_files:
        return None
    play_file(random.choice(sound_files), sleep)

creature_keys = ["Gandalf", "Aragorn", "Balrog", "Saruman", "Fangorn", "Grond", "Witch-King", "Elrond", "Elendil", "Ghan-buri-Ghan", "Boromir",
                 "Legolas", "Durin", "HaradrimMumakil", "CaveTroll", "TrollKing", "Ar-Pharazon", "HaradrimStandardBearer", "Helm", "MountainDwarfWarHorner", "Eorl",
                 "NazgulMounted", "Nazgul", "Shelob", "GreatEagle", "GoblinFanatic", "MordorOrcDrummer", "Druadan", "Eorlingas", "Ents", "Dunedain", "Thranduil",
                 "KhazadHearthguard", "RohirrimCaptain", 'Volcano', "Meteor", "DragonOfTheNorth", "SwanKnight", "Imrahil", "UrukHaiChampion", "UrukHaiBerserker", "MouthOfSauron",
                 "Gil-galad", "Bard", "ColdDrake", "Azog", "Dain", "Thorin", "TomBombadil", "BlackBeast", "Hobbits", "BelegostDwarf", "Elladan", "Elrohir", "Lurtz", "Azaghal", "Thranduil", "WactcherOfTheWaters",
                 "MordorOrc", "Edain", "Hurin", "Eldar", "Fingolfin", "Tuor", "HouseOfTheFountain", "HouseOfTheWing", "HouseOfTheSwallow", "Duilin", "HouseOfTheHammer", "Rog", "Glorfindel", "HouseOfTheGoldonFlower"]
creature_battle = ["MordorOrcDrummer", "Druadan", "GreatEagle", "HaradrimMumakil", "CaveTroll", "MountainDwarfWarHorner", "KhazadHearthguard", "RohirrimCaptain", "Volcano", "Meteor", "GoblinFanatic"]
playing = ""
