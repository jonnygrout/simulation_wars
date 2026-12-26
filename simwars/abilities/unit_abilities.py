from simwars.abilities.abilities import (
    swicth_abilities,
    damage_unit,
    CombatContext,
    setup_ability,
    add_ability_event
)
from simwars.abilities.register import (
    on_attack,
    on_hit,
    on_kill,
    on_turn_start,
    on_round_start,
)
from simwars.sounds.sound_manager import play_file, current_file
from simwars.paths import SOUND_DIR
from pathlib import Path
import random
import simwars.model.crea_asbly as ca
from simwars.model.real_creatures import cre_dict


if not current_file:
    current_file = Path(SOUND_DIR / "Gimli'sRevenge.mp3")

def break_chokepoint(perc_break, ctx:CombatContext):
    if ctx.battle.chokepoint:
        ctx.battle.chokepoint = round(ctx.battle.chokepoint*(1+perc_break))
        for unit in ctx.enemy_team:
            unit.delete_bonus_change("location", perc_break)
        return True

def break_formation(perc_break, unit, ctx:CombatContext):
    if unit.in_block:
        for creature in ctx.enemy_team:
            if creature.formation_id == unit.formation_id:
                creature.delete_bonus_change("block", perc_break)
        return True

@on_hit("blank")
def blank(ctx:CombatContext):
    _attacker, _target, _blank_level = setup_ability(ctx, "blank")

@on_hit("defender:blank")
def blank(ctx:CombatContext):
    _attacker, _target, _blank_level = setup_ability(ctx, "blank", defender=True)

@on_turn_start("blank")
def blank(ctx:CombatContext):
    _unit, _blank_level = setup_ability(ctx, "blank", unit=ctx.unit)

@on_hit("Aragorn_Anduril")
def Aragorn_Anduril(ctx:CombatContext):
    _aragorn, target, anduril_level = setup_ability(ctx, "Aragorn_Anduril")
    if target.top_inherits in ["Ringwraith", "Orc", "BlackNumenorean"]:
        ctx.value += anduril_level
        if random.random() < 0.8 and "anduril" not in current_file.name:
            play_file(SOUND_DIR / f"abilities/{random.choice(["anduril", "anduril_goes_to_war"])}.wav", no_overlap=True)

@on_turn_start("Aragorn_stand_westron_men")
def Aragorn_stand_westron_men(ctx:CombatContext):
    aragorn, Aragorn_stand_westron_men_level = setup_ability(ctx, "Aragorn_stand_westron_men", unit=ctx.unit)
    called = 0
    for _y in range(round(Aragorn_stand_westron_men_level*1.3)):
        if len([x for x in ctx.friendly_team if not x.ranged]) > len(ctx.friendly_front):
            ctx.friendly_front.add(max([x for x in ctx.friendly_team if not x.ranged], key=lambda x: x.value))
            called += 1
    if called:
        if random.random() < 0.8 and "westron_men" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Stand_westron_men.wav", no_overlap=True)
        add_ability_event(ctx,f"{aragorn.display_name} summoned {called} men to the battle.")

@on_kill("Aragorn_battle_inspire")
def Aragorn_battle_inspire(ctx:CombatContext):
    _aragorn, _target, Aragorn_battle_inspire_level = setup_ability(ctx, "Aragorn_battle_inspire")
    inspir = [x for x in ctx.friendly_team if x.stunned]
    for _x in range(round(Aragorn_battle_inspire_level*2)):
        if inspir:
            unit = inspir[0]
            unit.stunned_duration -= 1
            if unit.stunned_duration == 0:
                inspir.pop(0)

@on_round_start("Aragorn_westron_king")
def Aragorn_westron_king(ctx:CombatContext):
    aragorn, Aragorn_westron_king_level = setup_ability(ctx, "Aragorn_westron_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Aragorn_westron_king_level*2.5:
            break
        if unit.top_inherits == "Westron Man" and unit != aragorn:
            if unit.health != unit.max_health:
                unit.health = min(unit.max_health, unit.health + 1)
            else:
                unit.accuracy += 1
            if random.random() < Aragorn_westron_king_level/10:
                unit.add_ability("shieldwall", 0.5, temporary=True)
            count += 1
    add_ability_event(ctx, f"{aragorn.name} inspired {count} of his leige-men")

@on_turn_start("Isildur_westron_king")
def Isildur_westron_king(ctx:CombatContext):
    Isildur, Isildur_westron_king_level = setup_ability(ctx, "Isildur_westron_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Isildur_westron_king_level*2.5:
            break
        if unit.inherits == "Gondorian":
            if unit.health < unit.max_health:
                unit.health += random.randint(1, 2) + Isildur_westron_king_level
            else:
                unit.power += Isildur_westron_king_level
            unit.accuracy += 1
            if random.random() < Isildur_westron_king_level/8:
                unit.add_ability("block", 0.8, temporary=True)
            count += 1
    add_ability_event(ctx, f"{Isildur.display_name} fortified {count} of his men.")

@on_turn_start("Eorl_rohan_king")
def Eorl_rohan_king(ctx:CombatContext):
    eorl, Eorl_rohan_king_level = setup_ability(ctx, "Eorl_rohan_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Eorl_rohan_king_level*4:
            break
        if unit.top_inherits == "Eorlingas":
            unit.attack_counter += random.randint(1, max(round(Eorl_rohan_king_level), 2))
            unit.initiative += 0.2
            if random.random() < Eorl_rohan_king_level/3:
                if random.random() < 0.5:
                    unit.add_ability("disengage", 1, temporary=True)
                unit.add_ability("shock-charge", 2, temporary=True)
            count += 1
    if random.random() < 0.8 and "Eorlingas" not in current_file.name:
        play_file(SOUND_DIR / "abilities/Forth_Eorlingas.wav", no_overlap=True)
    add_ability_event(ctx, f"{eorl.display_name} led a {count} man charge.")

@on_turn_start("Boromir_last_stand")
def Boromir_last_stand(ctx:CombatContext):
    boromir, Boromir_last_stand_level = setup_ability(ctx, "Boromir_last_stand", unit=ctx.unit)
    if boromir.health < round(boromir.max_health/10):
        boromir.power += Boromir_last_stand_level
        boromir.accuracy += 1
        if Boromir_last_stand_level > 2:
            boromir.attacks += 1
        if random.random() < 0.9 and "Horn_of_Gondor" not in current_file.name:
                play_file(SOUND_DIR / "abilities/Horn_of_Gondor.wav", no_overlap=True)
        add_ability_event(ctx,f"{boromir.display_name} took a final stand.")

@on_turn_start("Boromir_gondor_horn")
def Boromir_gondor_horn(ctx:CombatContext):
    boromir, Boromir_gondor_horn_level = setup_ability(ctx, "Boromir_gondor_horn", unit=ctx.unit)
    if ctx.round % 4 == 0:
        for x in range(round(Boromir_gondor_horn_level*1)):
            if len([x for x in ctx.friendly_team if not x.ranged]) > len(ctx.friendly_front):
                ctx.friendly_front.add(max([x for x in ctx.friendly_team if not x.ranged], key=lambda x: x.value))
        taken = round(
                    min(
                        len(ctx.enemy_team) - (10 - Boromir_gondor_horn_level),
                        round(Boromir_gondor_horn_level * 1.5),))
        if taken > 0:
            scared = random.sample(list(ctx.enemy_front), min(taken, len(ctx.enemy_front)))
            for x in scared:
                ctx.enemy_front.remove(x)
                x.front_first -= 1
            if random.random() < 0.9 and "Horn_of_Gondor" not in current_file.name:
                play_file(SOUND_DIR / "abilities/Horn_of_Gondor.wav", no_overlap=True)
        add_ability_event(ctx,f"{boromir.display_name} blew the Horn of Gondor.")

@on_hit("Gandalf_glamdring")
def Gandalf_glamdring(ctx:CombatContext):
    _gandalf, target, Gandalf_glamdring_level = setup_ability(ctx, "Gandalf_glamdring")
    if target.top_inherits in ["Ringwraith", "Orc", "BlackNumenorean"]:
        ctx.value += Gandalf_glamdring_level
        if random.random() < 0.9 and "glamdring" not in current_file.name:
            play_file(SOUND_DIR / "abilities/glamdring.wav", no_overlap=True)

@on_turn_start("TomBombadil_Bombadil_is_Master")
def TomBombadil_Bombadil_is_Master(ctx:CombatContext):
    tom, level = setup_ability(ctx, "TomBombadil_Bombadil_is_Master", unit=ctx.unit)
    stoped = 0
    act_stopped = 0
    for wraith in [x for x in ctx.enemy_front if x.inherits == "Ringwraith"]:
        if stoped >= level:
            break
        if wraith.level_value > 2000+1000*level:
            wraith.resist = []
            damage_unit(tom, wraith, round(wraith.health/2), ctx)
            stoped += 1
            act_stopped += 1
        else:
            stoped += 0.3
    if act_stopped:
        add_ability_event(ctx,f"{tom.display_name} rebuked {act_stopped} wraiths.")
        if random.random() < 0.9 and "banishing" not in current_file.name:
            play_file(SOUND_DIR / "abilities/banishing.wav", no_overlap=True)

@on_hit("defender:TomBombadil_Eldest")
def TomBombadil_Eldest(ctx:CombatContext):
    attacker, _tom, eldest_level = setup_ability(ctx, "TomBombadil_Eldest", defender=True)
    if attacker.level_value < 3000+1000*eldest_level:
        ctx.value *= 0.5

@on_turn_start("Gandalf_white_rider")
def Gandalf_white_rider(ctx:CombatContext):
    gandalf, level = setup_ability(ctx, "Gandalf_white_rider", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= level * 3:
            break
        unit.stunned_duration = max(0, unit.stunned_duration - 1)
        unit.health = min(unit.max_health, unit.health + 1)
        unit.attack_counter += 1
        if random.random() < 0.8:
            unit.add_ability("banner", 0.5, True)
        count += 1
    if "White_Rider" not in current_file.name:
        play_file(SOUND_DIR / "abilities/White_Rider.wav", no_overlap=True)

    add_ability_event(ctx,f"{gandalf.display_name} renewed the vigor of his army.")

@on_round_start("Fingolfin_eldar_king")
def Fingolfin_eldar_king(ctx:CombatContext):
    fingolfin, Fingolfin_eldar_king_level = setup_ability(ctx, "Fingolfin_eldar_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Fingolfin_eldar_king_level*3.5:
            break
        if unit.inherits == "Eldar":
            unit.attack_counter += random.randint(1, max(round(Fingolfin_eldar_king_level), 2))
            unit.power += random.randint(1, 2)
            if random.random() < Fingolfin_eldar_king_level/5:
                unit.add_ability("double_strike", 0.5, temporary=True)
            count += 1
    add_ability_event(ctx, f"{fingolfin.display_name} commanded {round(Fingolfin_eldar_king_level*3.5)} of his Eldar.")

@on_turn_start("Fingolfin_challenge")
def Fingolfin_challenge(ctx:CombatContext):
    _fingolfin, _Fingolfin_challenge_level = setup_ability(ctx, "Fingolfin_challenge", unit=ctx.unit)

@on_round_start("Gil-galad_high_elf_king")
def Gil_galad_high_elf_king(ctx:CombatContext):
    gil_galad, Gil_galad_high_elf_king_level = setup_ability(ctx, "Gil-galad_high_elf_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Gil_galad_high_elf_king_level*2.5:
            break
        if unit.inherits == "HighElf":
            unit.attack_counter += random.randint(1, max(round(Gil_galad_high_elf_king_level), 2))
            unit.power += 1
            if random.random() < Gil_galad_high_elf_king_level/20:
                unit.add_ability("reincarnate", 1, temporary=True)
            count += 1
    add_ability_event(ctx, f"{gil_galad.display_name} inspired {round(Gil_galad_high_elf_king_level*3.5)} High Elves.")

@on_round_start("Elendil_westron_men_king")
def Elendil_westron_men_king(ctx:CombatContext):
    elendil, Elendil_westron_men_king_level = setup_ability(ctx, "Elendil_westron_men_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Elendil_westron_men_king_level*3.5:
            break
        if unit.top_inherits == "Westron Man":
            unit.accuracy += random.randint(1, max(round(Elendil_westron_men_king_level), 2))
            unit.armor += random.randint(1, 2)
            if random.random() < Elendil_westron_men_king_level/10:
                unit.add_ability("block", 1, temporary=True)
            count += 1
    if "elendil!" not in current_file.name and random.random() < 0.5:
        play_file(SOUND_DIR / "abilities/elendil!.wav", no_overlap=True)
    add_ability_event(ctx, f"{elendil.display_name} inspired {round(Elendil_westron_men_king_level*3.5)} Westron Men.")

@on_round_start("Elendil_last_alliance")
def Elendil_last_alliance(ctx:CombatContext):
    elendil, Elendil_last_alliance_level = setup_ability(ctx, "Elendil_last_alliance", unit=ctx.unit)
    count = 0
    needed = len(ctx.friendly_team) / (3+Elendil_last_alliance_level)
    if len([x for x in ctx.friendly_team if x.top_inherits == "Elf"]) >= needed and len([x for x in ctx.friendly_team if x.top_inherits == "Westron Man"]) >= needed:
        for unit in ctx.friendly_team:
            if count >= 8:
                break
            if unit.top_inherits in ["Westron Man", "Elf"]:
                if unit.power + 1 <= unit.max_power:
                    unit.power += 1
                    count += 1
        if "Last_Alliance" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Last_Alliance.wav", no_overlap=True)
    add_ability_event(ctx, f"{elendil.display_name} reforged the Last Alliance.")

@on_round_start("Ar-Pharazon_golden_king")
def Ar_Pharazon_golden_king(ctx:CombatContext):
    ar_pharazon, Ar_Pharazon_golden_king_level = setup_ability(ctx, "Ar-Pharazon_golden_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Ar_Pharazon_golden_king_level*3:
            break
        if unit.inherits == "BlackNumenorean":
            unit.power += random.randint(1, max(round(Ar_Pharazon_golden_king_level), 2))
            if random.random() < Ar_Pharazon_golden_king_level/10:
                unit.add_ability("assassinate", 1, temporary=True)
            if random.random() < Ar_Pharazon_golden_king_level/10:
                unit.add_ability("headhunter", 1, temporary=True)
            if random.random() < Ar_Pharazon_golden_king_level/10:
                unit.add_ability("hunter", 1, temporary=True)
            count += 1
    add_ability_event(ctx, f"{ar_pharazon.display_name} encuraged {round(Ar_Pharazon_golden_king_level*3.5)} Black Numenoreans.")


@on_kill("Turin_Blacksword")
def Turin_Blacksword(ctx:CombatContext):
    turin, target, Turin_Blacksword_level = setup_ability(ctx, "Turin_Blacksword")
    if target.value > 500 and random.random() < Turin_Blacksword_level/10:
        turin.attacks += 1
    turin.power += Turin_Blacksword_level/10
    turin.accuracy += Turin_Blacksword_level/15
    if random.random() < Turin_Blacksword_level/8:
        turin.add_ability("execute", 1, True, True)
    add_ability_event(ctx, f"{turin.display_name} gained power from the Blacksword.")

@on_round_start("Turin_captain_of_the_Gaurwaith")
def Turin_captain_of_the_Gaurwaith(ctx:CombatContext):
    turin, Turin_captain_of_the_Gaurwaith_level = setup_ability(ctx, "Turin_captain_of_the_Gaurwaith", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Turin_captain_of_the_Gaurwaith_level*3.5:
            break
        if unit.top_inherits == "Westron Man":
            unit.accuracy += random.randint(1, max(round(Turin_captain_of_the_Gaurwaith_level), 2))
            unit.armor += random.randint(1, 2)
            if random.random() < Turin_captain_of_the_Gaurwaith_level/10:
                unit.add_ability("block", 1, temporary=True)
            count += 1
    add_ability_event(ctx, f"{turin.display_name} inspired {round(Turin_captain_of_the_Gaurwaith_level*3.5)} Westron Men.")

@on_hit("Trebuchet_boulder")
def Trebuchet_boulder(ctx:CombatContext):
    attacker, target, Trebuchet_boulder_level = setup_ability(ctx, "Trebuchet_boulder")
    count = 0
    cho = break_chokepoint(0.1, ctx)
    break_formation(0.3, target, ctx)
    for unit in ctx.enemy_front:
        if count >= Trebuchet_boulder_level*3:
            break
        if unit.armor > unit.max_armor:
            unit.armor -= 1.5
            count += 1
    if count or ctx.battle.chokepoint:
        add_ability_event(ctx,f"{attacker.display_name} {"broke the walls open and " if cho else ""} {f"destroyed {count} enemies shieldwalls"}.")

@on_kill("Bandobras_charge")
def Bandobras_charge(ctx:CombatContext):
    bandobras, target, Bandobras_charge_level = setup_ability(ctx, "Bandobras_charge")
    if target.top_inherits == "Orc" and target.value < 90 + Bandobras_charge_level*10:
        taken = round(
            min(
                len(ctx.enemy_team) - (10 - Bandobras_charge_level),
                bandobras.synergies["formation_panic_bonus"] + Bandobras_charge_level * 3 + bandobras.synergies["rout_bonus"]))
        if taken > 0:
            can_scare = [x for x in ctx.enemy_front if x.top_inherits == "Orc" and x.value < 90 + Bandobras_charge_level*10]
            scared = random.sample(can_scare, min(taken, len(ctx.enemy_front), len(can_scare)))
            for x in scared:
                ctx.enemy_front.remove(x)
                x.front_first -= 1.5
        add_ability_event(ctx, f"{bandobras.display_name} broke the enemy orcs' formation.")

@on_turn_start("Bandobras_took_king")
def Bandobras_took_king(ctx:CombatContext):
    bandobras, Bandobras_took_king_level = setup_ability(ctx, "Bandobras_took_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Bandobras_took_king_level*3.5:
            break
        if unit.inherits == "Hobbits":
            if unit.health < unit.max_health:
                unit.health += random.uniform(1, Bandobras_took_king_level)
            unit.accuracy += 1
            count += 1
    add_ability_event(ctx, f"{bandobras.display_name} bravely led {round(Bandobras_took_king_level*3.5)} Tooks.")


@on_turn_start("Glaurung_Hypnotism")
def Glaurung_Hypnotism(ctx:CombatContext):
    Glaurung, Glaurung_Hypnotism_level = setup_ability(ctx, "Glaurung_Hypnotism", unit=ctx.unit)
    if not ctx.enemy_front:
        return
    target = sorted(ctx.enemy_front, key= lambda x: x.level_value, reverse= True)[0]
    target.level_value * 0.00025
    if random.random() < (Glaurung_Hypnotism_level / 5) - 0.08*(len(str(round(target.level_value)))-3):
        target.stunned_duration = Glaurung_Hypnotism_level
        target.add_ability("confusion", Glaurung_Hypnotism_level/3, True)
    add_ability_event(ctx, f"{Glaurung.display_name} hypnotized {target.display_name} during battle.")


@on_hit("Grond_hammer_of_the_underworld")
def Grond_hammer_of_the_underworld(ctx:CombatContext):
    grond, target, Grond_hammer_of_the_underworld_level = setup_ability(ctx, "Grond_hammer_of_the_underworld")
    count = 0
    cho = break_chokepoint(1.2, ctx)
    forma = break_formation(0.7, target, ctx)
    for unit in ctx.enemy_front:
        if count >= Grond_hammer_of_the_underworld_level*3:
            break
        if unit.armor > unit.max_armor:
            unit.armor -= 2
            count += 1
    if count or ctx.battle.chokepoint or forma:
        if random.random() < 0.8 and "grond" not in current_file.name:
            play_file(SOUND_DIR / "abilities/grond.wav", no_overlap=True)
        grond_text = f"{grond.display_name}"
        grond_text += " destroyed an enemy formations and" if forma else ""
        grond_text += "broke the walls open and" if cho else ""
        grond_text += f"destroyed {count} enemies shieldwalls."
        add_ability_event(ctx,grond_text)

@on_round_start("Durin_dwarf_king")
def Durin_dwarf_king(ctx:CombatContext):
    durin, Durin_dwarf_king_level = setup_ability(ctx, "Durin_dwarf_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Durin_dwarf_king_level*3.5:
            break
        if unit.top_inherits == "Dwarf":
            unit.armor += random.uniform(1, max(Durin_dwarf_king_level, 2))
            if unit.health < unit.max_health:
                unit.health += random.randint(1, 2)
            if random.random() < Durin_dwarf_king_level/5:
                unit.add_ability("shieldwall", 0.5, temporary=True)
            if random.random() < Durin_dwarf_king_level/3:
                unit.add_ability("deflect", 1.5, temporary=True)
            count += 1
    add_ability_event(ctx, f"{durin.display_name} fortified {round(Durin_dwarf_king_level*3.5)} loyal dwarves.")

@on_turn_start("Thorin_dwarf_king")
def Thorin_dwarf_king(ctx:CombatContext):
    Thorin, Thorin_dwarf_king_level = setup_ability(ctx, "Thorin_dwarf_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Thorin_dwarf_king_level*2:
            break
        if unit.inherits == "MountainDwarf":
            unit.power += random.randint(1, 2)
            unit.armor += 1
            if random.random() < Thorin_dwarf_king_level/8:
                unit.add_ability("revenge", 0.5, temporary=True)
            count += 1
    add_ability_event(ctx, f"{Thorin.display_name} strengthened {round(Thorin_dwarf_king_level*3.5)} loyal dwarves.")

@on_turn_start("Dain_formation_head")
def Dain_formation_head(ctx:CombatContext):
    dain, Dain_formation_head_level = setup_ability(ctx, "Dain_formation_head", unit=ctx.unit)
    if not dain.formation_id[1]:
        return None
    for unit in ctx.friendly_team:
        if unit.formation_id[1] == dain.formation_id[1]:
            unit.armor += Dain_formation_head_level*0.7
            unit.power += Dain_formation_head_level*0.7
            if random.random() < Dain_formation_head_level/10:
                unit.add_ability("shieldwall", 1, temporary=True)
    if random.random() < 0.8 and "Dain" not in current_file.name:
        play_file(SOUND_DIR / "abilities/Dain_formation.wav", no_overlap=True)
    add_ability_event(ctx, f"{dain.display_name} fortified his {dain.formation_id[0].replace("_", " ")}.")

@on_turn_start("Azaghal_fortify_formation")
def Azaghal_fortify_formation(ctx:CombatContext):
    azaghal, Azaghal_fortify_formation_level = setup_ability(ctx, "Azaghal_fortify_formation", unit=ctx.unit)
    if not azaghal.formation_id[1]:
        return None
    for unit in ctx.friendly_team:
        if unit.formation_id[1] == azaghal.formation_id[1]:
            unit.add_ability("resist_fire", 0.8, True)
            if random.random() < Azaghal_fortify_formation_level/5:
                unit.add_ability("shock-charge", 1, True)
                unit.add_ability("dragon-slayer", 1, True)
            unit.power += Azaghal_fortify_formation_level*0.7
    add_ability_event(ctx, f"{azaghal.display_name} fortified his {azaghal.formation_id[0].replace("_", " ")}.")

@on_turn_start("Azaghal_dwarf_king")
def Azaghal_dwarf_king(ctx:CombatContext):
    Azaghal, Azaghal_dwarf_king_level = setup_ability(ctx, "Azaghal_dwarf_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Azaghal_dwarf_king_level*2:
            break
        if unit.inherits == "MountainDwarf":
            unit.power += 1
            unit.armor += 1
            if random.random() < Azaghal_dwarf_king_level/8:
                unit.add_ability("unyielding", 1, temporary=True)
            count += 1
    add_ability_event(ctx, f"{Azaghal.display_name} strengthened {round(Azaghal_dwarf_king_level*3.5)} loyal dwarves.")

@on_turn_start("Hurin_last_stand")
def Hurin_last_stand(ctx:CombatContext):
    Hurin, Hurin_last_stand_level = setup_ability(ctx, "Hurin_last_stand", unit=ctx.unit)
    if Hurin.health < round(Hurin.max_health/10):
        Hurin.power += Hurin_last_stand_level
        Hurin.accuracy += 1
        if random.random() < Hurin_last_stand_level/8:
            Hurin.attacks += 1
        Hurin.armor += Hurin_last_stand_level/2
        Hurin.add_ability("deflect", Hurin_last_stand_level/10, True)
        Hurin.add_ability("thorns", Hurin_last_stand_level/10, True)
        add_ability_event(ctx,f"{Hurin.display_name} takes a last stand.",
                )
    if len(ctx.friendly_team) * 5 < len(ctx.enemy_team):
        count = 0
        for unit in ctx.friendly_team:
            if count >= Hurin_last_stand_level*3:
                break
            unit.armor += Hurin_last_stand_level/2
            unit.health += 1
            unit.power += Hurin_last_stand_level/2
            count += 1
        add_ability_event(ctx,f"{Hurin.display_name} fortified {round(Hurin_last_stand_level*3.5)} outnumbered men.",
                )

@on_attack("Bard_black_arrow")
def Bard_black_arrow(ctx:CombatContext):
    bard, target, Bard_black_arrow_level = setup_ability(ctx, "Bard_black_arrow")
    if bard.has_attacked == 0:
        ctx.value += target.armor/(5-Bard_black_arrow_level)

@on_hit("Bard_black_arrow")
def Bard_black_arrow(ctx:CombatContext):
    bard, target, Bard_black_arrow_level = setup_ability(ctx, "Bard_black_arrow")
    if bard.has_attacked == 0 and target.value > 1000:
        ctx.value *= 1.4+Bard_black_arrow_level/10
    add_ability_event(ctx,f"{bard.display_name} shot {target} with the Black Arrow.",)

@on_turn_start("Witch-King_morgul_lord")
def Witch_King_morgul_lord(ctx:CombatContext):
    witch_king, Witch_King_morgul_lord_level = setup_ability(ctx, "Witch-King_morgul_lord", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Witch_King_morgul_lord_level*2:
            break
        if unit.top_inherits in ["BlackBeast", "Orc", "Ringwraith"]:
            unit.power += random.randint(1, 2)
            if random.random() < Witch_King_morgul_lord_level/15:
                unit.add_ability("dread", 0.8, temporary=True)
            count += 1
    if random.random() < 0.7:
        play_file(SOUND_DIR / f"abilities/Witch_Kingship{random.randint(1, 2)}.wav", no_overlap=True)
    add_ability_event(ctx, f"{witch_king.display_name} empowered {round(Witch_King_morgul_lord_level*3.5)} evil creatures.")

@on_turn_start("Witch_King_Intimidation")
def Witch_King_Intimidation(ctx:CombatContext):
    witch_king, level = setup_ability(ctx, "Witch_King_Intimidation", unit=ctx.unit)

    affected = 0
    for unit in ctx.enemy_team:
        if affected >= level * 2:
            break

        unit.level_value * 0.0004
        if random.random() < (level / 7) - 0.1*(len(str(round(unit.level_value)))-2):
            unit.power = max(1, unit.power - 1)
            unit.accuracy = max(1, unit.accuracy - 1)
            affected += 1
    if random.random() < 0.8:
        play_file(SOUND_DIR / "abilities/Witch_Intimidation.wav", no_overlap=True)

    if affected:
        add_ability_event(ctx,f"{witch_king.display_name} spread terror across the battlefield.")

@on_turn_start("WactcherOfTheWaters_tentacle_ambush")
def WactcherOfTheWaters_tentacle_ambush(ctx:CombatContext):
    WactcherOfTheWaters, level = setup_ability(ctx, "WactcherOfTheWaters_tentacle_ambush", unit=ctx.unit)

    if ctx.round % max(5 - round(level / 2), 2):
        return

    if not ctx.enemy_team:
        return

    victim = random.choice(list(ctx.enemy_team))

    victim.stunned_duration += round(level)

    if victim not in ctx.enemy_front:
        ctx.enemy_front.add(victim)

    victim.front_first += 3
    damage_unit(WactcherOfTheWaters, victim, level, ctx)

    add_ability_event(ctx,f"{WactcherOfTheWaters.display_name} dragged {victim.display_name} into its grasp.",
    )

@on_turn_start("Beorn_bear_mode")
def Beorn_bear_mode(ctx:CombatContext):
    beorn, level = setup_ability(ctx, "Beorn_bear_mode", unit=ctx.unit)

    if beorn.health > beorn.max_health / 3:
        return

    if beorn.form == "bear":
        return

    beorn.form = "bear"

    beorn.max_health += level * 5
    beorn.health += level * 5
    beorn.power += level * 2
    beorn.attacks += 1
    beorn.add_ability("splash", level, True)
    beorn.add_ability("fear", level, True)

    add_ability_event(ctx,f"{beorn.display_name} transformed into a mighty bear.",
    )

@on_attack("GreatEagle_flyover")
def GreatEagle_flyover(ctx:CombatContext):
    _eagle, _target, GreatEagle_flyover_level = setup_ability(ctx, "GreatEagle_flyover")
    if random.random() < GreatEagle_flyover_level/10:
        ctx.target = sorted(ctx.enemy_team, key= lambda unit: unit.value * (1 if unit.ranged else 0))[0]

@on_turn_start("GreatEagle_lord_of_the_skies")
def Great_Eagle_lord_of_the_skies(ctx:CombatContext):
    eagle, _level = setup_ability(ctx, "Great_Eagle_lord_of_the_skies", unit=ctx.unit)

    if ctx.round % 4:
        return

    archers = [u for u in ctx.enemy_team if u.ranged]

    if archers:
        victim = max(archers, key=lambda x: x.value)
        victim.front_first += 4
        victim.stunned_duration += 1
        ctx.enemy_front.add(victim)

    add_ability_event(ctx,f"{eagle.display_name} swept across the battlefield.",
    )

@on_turn_start("Thranduil_wood_elf_king")
def Thranduil_wood_elf_king(ctx:CombatContext):
    Thranduil, Thranduil_wood_elf_king_level = setup_ability(ctx, "Thranduil_wood_elf_king", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Thranduil_wood_elf_king_level*2.5:
            break
        if unit.inherits == "WoodElf":
            unit.accuracy += random.randint(1, max(round(Thranduil_wood_elf_king_level), 2))
            if unit.ranged:
                unit.range += 0.5

            if random.random() < Thranduil_wood_elf_king_level/7:
                unit.add_ability("pierce", 1, temporary=True)
            if random.random() < Thranduil_wood_elf_king_level/7:
                unit.add_ability("disengage", 1, temporary=True)

            count += 1
    add_ability_event(ctx, f"{Thranduil.display_name} inspired {round(Thranduil_wood_elf_king_level*3.5)} wood elves.")

@on_hit("blank")
def blank(ctx:CombatContext):
    _attacker, _target, _blank_level = setup_ability(ctx, "blank")

@on_hit("defender:blank")
def blank(ctx:CombatContext):
    _attacker, _target, _blank_level = setup_ability(ctx, "blank", defender=True)

@on_turn_start("blank")
def blank(ctx:CombatContext):
    _unit, _blank_level = setup_ability(ctx, "blank", unit=ctx.unit)

@on_attack("defender:Thranduil_elven_grace")
def Thranduil_elven_grace(ctx:CombatContext):
    _attacker, _thranduil, Thranduil_elven_grace_level = setup_ability(ctx, "Thranduil_elven_grace", defender=True)
    ctx.value -= Thranduil_elven_grace_level

@on_attack("defender:Legolas_elven_grace")
def Thranduil_elven_grace(ctx:CombatContext):
    _attacker, _legolas, Legolas_elven_grace_level = setup_ability(ctx, "Legolas_elven_grace", defender=True)
    ctx.value -= Legolas_elven_grace_level

@on_round_start("Saruman_voice_of_saruman")
def Saruman_voice_of_saruman(ctx:CombatContext):
    _saruman, level = setup_ability(ctx, "Saruman_voice_of_saruman", unit=ctx.unit)


    candidates = [u for u in ctx.enemy_front if u.level_value < (5+level)*100 and u.health > 0 and u not in ctx.enemy_dead]

    if candidates:
        victim = random.choice(candidates)

        if random.random() < level / 6:
            ctx.enemy_front.discard(victim)
            ctx.enemy_team.discard(victim)
            ctx.friendly_front.add(victim)
            ctx.friendly_team.add(victim)

            if "Saruman" not in current_file.name:
                play_file(SOUND_DIR / "abilities/Saruman.wav", no_overlap=True)

            add_ability_event(ctx, f"{victim.display_name} was seduced by the Voice of Saruman.")

@on_round_start("Volcano_erupt")
def Volcano_erupt(ctx:CombatContext):
    _volcano, Volcano_erupt_level = setup_ability(ctx, "Volcano_erupt", unit=ctx.unit)
    create_num = random.randint(0, round(Volcano_erupt_level+1))
    new_units = ca.teamadd(set(), {"Meteor": create_num}, cre_dict)
    for meteor in new_units:
        meteor.front_first = 200
    ctx.friendly_team.update(new_units)

@on_turn_start("Balrog_Flame_and_Shadow")
def Balrog_Flame_and_Shadow(ctx:CombatContext):
    balrog, level = setup_ability(ctx, "Balrog_Flame_and_Shadow", unit=ctx.unit)
    shadow_abilities = ["assassinate", "fear", "deflect"]
    flame_abilities = ["splash", "burn", "spread"]

    # Initialize
    if not balrog.form:
        balrog.form = "flame"
        swicth_abilities(balrog, level*1.3, flame_abilities, shadow_abilities, (None, "flame"), False, "flame_form")
        balrog.next_shift = 3

    hp = balrog.health / balrog.max_health

    # Escalation
    if hp > 0.70:
        interval = 3
    elif hp > 0.30:
        interval = 2
    else:
        interval = 1



    # Time to switch?
    if ctx.round >= balrog.next_shift:

        if balrog.form == "flame":
            balrog.form = "shadow"
            swicth_abilities(balrog, level, shadow_abilities, flame_abilities, ("fire", "necrotic"), "flame_form", "shadow_form")
            balrog.armor += 1.5
            if "Balrog_shadow" not in current_file.name:
                play_file(SOUND_DIR / "abilities/Balrog_shadow.wav", no_overlap=True)
            add_ability_event(ctx, f"Darkness engulfed {balrog.display_name}.")
        else:
            balrog.form = "flame"
            swicth_abilities(balrog, level, flame_abilities, shadow_abilities, ("necrotic", "fire"), "shadow_form", "flame_form")
            balrog.power += 2
            if "Balrog_flame" not in current_file.name:
                play_file(SOUND_DIR / "abilities/Balrog_flame.wav", no_overlap=True)
            add_ability_event(ctx, f"{balrog.display_name} erupted into living flame.")

        balrog.next_shift = ctx.round + interval

@on_turn_start("Legolas_master_of_weapons")
def Legolas_master_of_weapons(ctx: CombatContext):
    legolas, level = setup_ability(ctx, "Legolas_master_of_weapons", unit=ctx.unit)
    bow_abilities = ["pierce", "hunter", "headhunter"]
    knives_abilities = ["double_strike", "block", "execute"]
    desired = "bow"

    # Enemy is in melee with Legolas
    if legolas in ctx.friendly_front:
        desired = "knives"

    # Plenty of room to shoot
    elif len(ctx.enemy_front) >= 2:
        desired = "bow"

    # swicth from knives to bow
    if desired == "bow" and legolas.form == "knives":
        if "Legolas_bow" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Legolas_bow.wav", no_overlap=True)
        legolas.accuracy += 1
        legolas.ranged = True
        legolas.power += 1
        swicth_abilities(legolas, level, bow_abilities, knives_abilities)

    # swicth from bow to knives
    if desired == "knives" and legolas.form == "bow":
        if "Legolas_knives" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Legolas_knives.wav", no_overlap=True)
        legolas.ranged = False
        legolas.attacks += 1
        swicth_abilities(legolas, level, knives_abilities, bow_abilities)

    if desired != legolas.form:
        legolas.form = desired

        add_ability_event(ctx,f"{legolas.display_name} switched to his {desired}.")


@on_turn_start("Kelsier_Adaptability")
def Kelsier_Adaptability(ctx: CombatContext):
    legolas, level = setup_ability(ctx, "Kelsier_Adaptability", unit=ctx.unit)
    bow_abilities = ["pierce", "hunter", "headhunter"]
    knives_abilities = ["double_strike", "block", "execute"]
    desired = "bow"
    # Enemy is in melee with Legolas
    if legolas in ctx.friendly_front:
        desired = "knives"
    # Plenty of room to shoot
    elif len(ctx.enemy_front) >= 2:
        desired = "bow"
    # swicth from knives to bow
    if desired == "bow" and legolas.form == "knives":
        legolas.accuracy += 1
        legolas.ranged = True
        legolas.power += 1
        swicth_abilities(legolas, level, bow_abilities, knives_abilities)

    # swicth from bow to knives
    if desired == "knives" and legolas.form == "bow":
        legolas.ranged = False
        legolas.attacks += 1
        swicth_abilities(legolas, level, knives_abilities, bow_abilities)

    if desired != legolas.form:
        legolas.form = desired

        add_ability_event(ctx,f"{legolas.display_name} switched to his {desired}.")

@on_turn_start("Elladan_Elrohir")
def Elladan_Elrohir(ctx: CombatContext):
    _character, level = setup_ability(ctx, "Elladan_Elrohir", unit=ctx.unit)
    bow_abilities = ["pierce", "hunter", "headhunter", "heal_elite", "disengage", "assassinate"]
    sword_abilities = ["chain_attack", "block", "execute", "duelist", "crit", "armor_break"]

    try:
        elladan = next(iter(char for char in ctx.friendly_team if char.key == "Elladan"))
        elrohir = next(iter(char for char in ctx.friendly_team if char.key == "Elrohir"))
    except Exception:
        return None

    def bow_to_sword(elf):
        if "Legolas_knives" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Legolas_knives.wav", no_overlap=True)
        elf.ranged = False
        elf.attacks += 1
        elf.attack_counter += 1
        elf.armor += 1
        elf.power += 2
        elf.accuracy -= 3
        elf.form = "sword"
        swicth_abilities(elf, level, sword_abilities, bow_abilities)

    def sword_to_bow(elf):
        if "Legolas_bow" not in current_file.name:
            play_file(SOUND_DIR / "abilities/Legolas_bow.wav", no_overlap=True)
        elf.accuracy += 3
        elf.ranged = True
        elf.health = min(elf.max_health, round(elf.health*1.15))
        elf.attacks -= 1
        elf.armor -= 1
        elf.power -= 2
        elf.form = "bow"
        swicth_abilities(elf, level, bow_abilities, sword_abilities)

    if random.random() < 0.3+level/10:
        if elladan.form == "sword":
            bow_to_sword(elrohir)
            sword_to_bow(elladan)
        else:
            sword_to_bow(elrohir)
            bow_to_sword(elladan)

        add_ability_event(ctx,f"{elladan.display_name} and {elrohir.display_name} switched weapons.")

@on_turn_start("ParshendiWarrior_Forms")
def ParshendiWarrior_Forms(ctx: CombatContext):
    parshendi, level = setup_ability(ctx, "ParshendiWarrior_Forms", unit=ctx.unit)
    desired = "war"
    # Enemy is in melee with parshendi
    if parshendi in ctx.friendly_front:
        desired = "war"
    # Plenty of room to shoot
    else:
        desired = "nimble"
    # swicth from knives to bow
    if desired == "nimble" and parshendi.form == "war":
        parshendi.accuracy += 2
        parshendi.add_ability("dodge", 1)
        parshendi.ranged = True
        parshendi.power -= 1
        parshendi.armor -= 1

    # swicth from bow to knives
    if desired == "war" and parshendi.form == "nimble":
        parshendi.add_ability("dodge", -1)
        parshendi.accuracy -= 2
        parshendi.ranged = False
        parshendi.power += 1
        parshendi.armor += 1

    if desired != parshendi.form:
        parshendi.form = desired

@on_turn_start("ParshendiRegal_Forms")
def ParshendiRegal_Forms(ctx: CombatContext):
    parshendi, level = setup_ability(ctx, "ParshendiRegal_Forms", unit=ctx.unit)
    rotation_list = ["storm", "dire", "decay"]
    form_dict_set = {"storm": {"damage_type": "lightning", "ranged": True, "range": 4},
                     "dire": {"damage_type": "slash", "ranged": False, "range": 0},
                     "decay": {"damage_type": "necrotic", "ranged": False, "range": 0},}
    form_dict = {"storm": {"accuracy": 1, "power": 1},
                 "dire": {"armor": 1, "power": 2},
                 "decay": {}}
    form_abilities = {"storm": ["dread", "splash", "crit", "charge"], 
                      "dire": ["chain_attack", "thorns", "shock-charge", "berserk"],
                      "decay": ["splash", "fear", "terror", "soul_harvest", "poison", "dread", "cripple"]}
    parshendi.next_shift += 1
    if parshendi.next_shift % 4 == 0:
        next_form = rotation_list[(rotation_list.index(parshendi.form)+1)%len(rotation_list)]

        for setting, value in form_dict_set[next_form].items():
            parshendi.__setattr__(setting, value)
        for stat, value in form_dict[next_form].items():
            parshendi.__setattr__(stat, parshendi.__getattribute__(stat)+value)
        for stat, value in form_dict[parshendi.form].items():
            parshendi.__setattr__(stat, parshendi.__getattribute__(stat)-value)

        swicth_abilities(parshendi, level*0.8, form_abilities[next_form], form_abilities[parshendi.form])
        parshendi.form = next_form

        add_ability_event(ctx,f"{parshendi.display_name} switched to {next_form.capitalize()}-form.")

@on_round_start("Santa_Ho_Ho_Ho")
def Santa_Ho_Ho_Ho(ctx: CombatContext):
    santa, Santa_Ho_Ho_Ho_level = setup_ability(ctx, "Santa_Ho_Ho_Ho", unit=ctx.unit)
    count = 0
    for unit in ctx.friendly_team:
        if count >= Santa_Ho_Ho_Ho_level*3.5:
            break
        unit.power += random.uniform(1, max(Santa_Ho_Ho_Ho_level, 2))
        if unit.health < unit.max_health:
            unit.health += random.randint(1, 2)
        if random.random() < Santa_Ho_Ho_Ho_level/5:
            unit.add_ability("shock-charge", Santa_Ho_Ho_Ho_level*1.2, temporary=True)
        if random.random() < Santa_Ho_Ho_Ho_level/3:
            unit.add_ability("banner", Santa_Ho_Ho_Ho_level*1.2, temporary=True)
        count += 1
    add_ability_event(ctx, f"{santa.display_name} encuraged {round(Santa_Ho_Ho_Ho_level*3.5)} people looking forward to christmas.")

@on_hit("Santa_Sleigh_Ride")
def Santa_Sleigh_Ride(ctx:CombatContext):
    santa, target, Santa_Sleigh_Ride_level = setup_ability(ctx, "Santa_Sleigh_Ride")
    count = 0
    cho = break_chokepoint(1.2, ctx)
    forma = break_formation(0.7, target, ctx)
    for unit in ctx.enemy_front:
        if count >= Santa_Sleigh_Ride_level*3:
            break
        if unit.armor > unit.max_armor:
            unit.armor -= 2
            count += 1
    if count or ctx.battle.chokepoint or forma:
        santa_text = f"{santa.display_name}"
        santa_text += " destroyed an enemy formations and" if forma else ""
        santa_text += "broke the walls open and" if cho else ""
        santa_text += f"destroyed {count} enemies shieldwalls."
        add_ability_event(ctx,santa_text)

@on_hit("defender:Santa_Naughty_List")
def Santa_Naughty_List(ctx:CombatContext):
    attacker, santa, Santa_Naughty_List_level = setup_ability(ctx, "Santa_Naughty_List", defender=True)
    santa.targeted_list.append(attacker)
    add_ability_event(ctx, f"{attacker.display_name} was added to {santa.display_name}'s naughty list.")

@on_attack("Santa_Naughty_List")
def Santa_Naughty_List(ctx:CombatContext):
    santa, target, Santa_Naughty_List_level = setup_ability(ctx, "Santa_Naughty_List")
    if target in santa.targeted_list:
        ctx.value *= Santa_Naughty_List_level
        add_ability_event(ctx, f"{target.display_name} was targeted by {santa.display_name}'s naughty list.")

@on_hit("Santa_Naughty_List")
def Santa_Naughty_List(ctx:CombatContext):
    santa, target, Santa_Naughty_List_level = setup_ability(ctx, "Santa_Naughty_List")
    if target in santa.targeted_list:
        ctx.value *= 1+Santa_Naughty_List_level/3
        add_ability_event(ctx, f"{target.display_name} was smashed via {santa.display_name}'s naughty list.")

@on_turn_start("HuskedOne_Husk_Ejection")
def HuskedOne_Husk_Ejection(ctx: CombatContext):
    husk, level = setup_ability(ctx, "HuskedOne_Husk_Ejection", unit=ctx.unit)
    if not hasattr(husk, "total_shifts"):
        husk.total_shifts = 0
    if husk.total_shifts >= level*1.2:
        return
    husk.next_shift += 1
    shift_time = 3 if husk.form == "ribbon" else 12
    next_form = "ribbon" if husk.form == "husk" else "husk"
    if husk.next_shift % shift_time == 0:
        if husk.form == "ribbon" and next_form == "husk":
            husk.accuracy += 5
            husk.power += husk.max_power*0.9
            husk.armor -= 4
            husk.health = min(husk.max_health * (0.75+level*0.05), husk.max_health)
            for x in ["stab", "smash", "slash"]:
                husk.resist.remove(x)

        if husk.form == "husk" and next_form == "ribbon":
            husk.accuracy -= 5
            husk.power -= husk.max_power*0.9
            husk.total_shifts += 1
            husk.armor += 4
            husk.resist.extend(["stab", "smash", "slash"])
            ctx.friendly_front.discard(husk)
            husk.front_first -= 3

        husk.form = next_form
        husk.next_shift = 0

@on_hit("defender:HuskedOne_Husk_Ejection")
def HuskedOne_Husk_Ejection(ctx:CombatContext):
    attacker, husk, level = setup_ability(ctx, "HuskedOne_Husk_Ejection", defender=True)
    if ctx.value < husk.health and husk.form == "husk":
        return
    if not hasattr(husk, "total_shifts"):
        husk.total_shifts = 0
    if husk.total_shifts >= level*1.2:
        return

    ctx.value = max(ctx.value-(5+level), 0)
    husk.accuracy -= 5
    husk.power -= husk.max_power*0.9
    husk.total_shifts += 1
    husk.armor += 4
    husk.resist.extend(["stab", "smash", "slash"])
    ctx.friendly_front.discard(husk)
    husk.front_first -= 3

    husk.form = "ribbon"
    husk.next_shift = 0

@on_kill("Szeth_Nightblood")
def Szeth_Nightblood(ctx:CombatContext):
    szeth, target, Szeth_nightblood_level = setup_ability(ctx, "Szeth_Nightblood")
    szeth.stormlight += 1.2 if target.level_value < 1000 else 2.5 if target.level_value < 8000 else 4
    szeth.power += Szeth_nightblood_level/20
    szeth.accuracy += Szeth_nightblood_level/30
    if random.random() < Szeth_nightblood_level/12:
        szeth.add_ability("execute", 1, True, True)
    add_ability_event(ctx, f"{szeth.display_name} gained power from Nightblood.")

@on_hit("Szeth_Nightblood")
def Szeth_Nightblood(ctx:CombatContext):
    szeth, target, Szeth_nightblood_level = setup_ability(ctx, "Szeth_Nightblood")
    if not hasattr(szeth, "stormlight"):
        szeth.stormlight = 10
    mul = 1 if szeth.stormlight > 3 else 0.9
    ctx.value *= (random.uniform(1.3, 2.8)+Szeth_nightblood_level*0.05)*mul
    szeth.stormlight = szeth.stormlight-(1.8*mul)

@on_turn_start("Szeth_Stormlight")
def Szeth_Stormlight(ctx:CombatContext):
    szeth, level = setup_ability(ctx, "Szeth_Stormlight", unit=ctx.unit)
    if not hasattr(szeth, "stormlight"):
        szeth.stormlight = 10
    szeth.stormlight += 0.2+level*0.05
    if szeth.stormlight <= 3:
        szeth.add_ability("dodge", -1, True)
        if random.random() - level*0.1 > 0.6:
            szeth.attacks = max(szeth.attacks - 1, 2)
        szeth.power -= 1
        szeth.accuracy -= 0.5
        add_ability_event(ctx, f"{szeth.display_name} suffered from Nightblood stealing stormlight.")
    if szeth.stormlight < 0:
        szeth.attacks = max(szeth.attacks - 1, 2)
        damage_unit(None, szeth, max(10-level, 0), ctx, False)
        szeth.health -= max(10-level, 0)

@on_round_start("Szeth_Stormlight")
def Szeth_Stormlight(ctx:CombatContext):
    szeth, level = setup_ability(ctx, "Szeth_Stormlight", unit=ctx.unit)
    if not hasattr(szeth, "stormlight"):
        szeth.stormlight = 10
    szeth.stormlight += 0.25+level*0.05

def lashing_fling(ctx:CombatContext, szeth, victim, level):
    victim.flying_duration = level*1.2 if szeth.stormlight > 5 else level*0.7
    victim.flying_damage = 5+level*2
    victim.attacked = True
    victim.attack_counter = 0
    ctx.enemy_front.discard(victim)
    victim.front_first -= 3
    victim.stunned_duration += round(level*0.3)
    szeth.stormlight -= 1

@on_turn_start("Szeth_Lashings")
def Szeth_Lashings(ctx:CombatContext):
    szeth, level = setup_ability(ctx, "Szeth_Lashings", unit=ctx.unit)
    if szeth.stormlight > 6:
        if ctx.round % max(5 - round(level / 2), 2):
            return
        if not ctx.enemy_team:
            return
        victim = random.choice(list(ctx.enemy_team))
        lashing_fling(ctx, szeth, victim, level)

@on_hit("defender:Szeth_Lashings")
def Szeth_Lashings(ctx:CombatContext):
    attacker, szeth, level = setup_ability(ctx, "Szeth_Lashings", defender=True)
    if szeth.stormlight >= 4:
        ctx.value *= 0.3
        lashing_fling(ctx, szeth, attacker, level)