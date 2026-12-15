import simwars.data.ability_info as ai



ON_ATTACK = {}
ON_HIT = {}
ON_KILL = {}
ON_TURN_START = {}
ON_ROUND_START = {}


def register_ability(name, trigger):
    name = name.replace("defender:", "")
    triggers = ai.ALL_ABILITIES.setdefault(name, [])

    if trigger not in triggers:
        triggers.append(trigger)


def on_attack(name):
    def decorator(func):
        ON_ATTACK[name] = func
        register_ability(name, "attack")
        return func
    return decorator


def on_hit(name):
    def decorator(func):
        ON_HIT[name] = func
        register_ability(name, "hit")
        return func
    return decorator


def on_kill(name):
    def decorator(func):
        ON_KILL[name] = func
        register_ability(name, "kill")
        return func
    return decorator


def on_turn_start(name):
    def decorator(func):
        ON_TURN_START[name] = func
        register_ability(name, "turn_start")
        return func
    return decorator

def on_round_start(name):
    def decorator(func):
        ON_ROUND_START[name] = func
        register_ability(name, "round_start")
        return func
    return decorator

def get_all_abilities():
    abilities = set()

    abilities.update(ON_ATTACK.keys())
    abilities.update(ON_HIT.keys())
    abilities.update(ON_KILL.keys())
    abilities.update(ON_TURN_START.keys())
    abilities.update(ON_ROUND_START.keys())

    abilities = {
        x.replace("defender:", "")
        for x in abilities
    }

    return sorted(abilities)
