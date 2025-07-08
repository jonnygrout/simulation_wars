import random
random.seed(1)
import crea_asbly
# crea_asbly.battlesetup(set(), 100000, set(), 100000)


#

t1 = crea_asbly.teamadd(crea_asbly.teamadd(set(), 1, "Ent"), 1, "EntCaptain")
t2 = crea_asbly.teamadd(crea_asbly.teamadd(set(), 1, "HaradrimSpear"), 1, "HaradrimSword")

crea_asbly.battlesetup(t1, 10000, t2, 10000)

# Creature          | Life | Kills
# --------------------------------
# Ent Leader        |  77  | 1
# Ent               |  35  | 1
# Would you like to see the other team's stats? (y/n) y
# Creature          | Life | Kills
# --------------------------------
# Haradrim Swordman |  -8  | 0
# Haradrim Spearman | -13  | 0
# Haradrim Swordman |  -8  | 0
# Haradrim Spearman | -13  | 0