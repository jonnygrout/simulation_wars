from tests.balancer import balance
from tests.chat_ranged_test import balance_ranged
from simwars.model.crea_asbly import crereturn

def balance_any(units:list, save=True, print_text=False):
    melee, ranged = [], []
    for unit in units:
        cre = crereturn(unit)
        if cre.ranged:
            ranged.append(unit)
        else:
            melee.append(unit)
    balance(melee, save=save, no_print=not print_text)
    if ranged:
        balance_ranged(ranged, save=save, no_print=not print_text)

not_done_units = []
to_not_to = []
balance_any(["TrollKing"], print_text=True, save=True)
# , "Saruman", "Beleg", "Duilin", "Lurtz"], print_text=True, save=True)