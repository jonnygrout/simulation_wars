import Creatures.LotrFinalCreatures as L
import battlesim
num = 2000
team1a = 0
team2a = 0
for x in range(num):
    team1 = set()
    team2 = set()
    for x in range(100):
        team1.add(L.MordorOrcSword())
    for x in range(32):
        team2.add(L.MountainDwarfChariot())
    team1, team2, team1f, rond, team1fh, team2fh, team2f = battlesim.simulate_battle(team1, team2)
    team1a += len(team1)
    team2a += len(team2)
print(f"team 1: {team1a/num}")
print(f"team 2: {team2a/num}")