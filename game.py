import gamestages as gs

def campain():
    pass

regiondict = {1:gs.Goblin_Town, 2:gs.Harad, 3:gs.Mirkwood, 4:gs.Isengaurd, 5:gs.Rohan, 6:gs.Gondor, 7:gs.Khazad_dum, 8:gs.Gondolin, 9:gs.Numenor, 10:gs.Mordor}
battledict = {1:gs.Dagarlad, 2:gs.Dagarlad, 3:gs.Helms_Deep, 4:gs.Helms_Deep, 5:gs.Pelenor_Fields, 6:gs.Pelenor_Fields}
# ordor easyest to hardest: Misty Mountains, Harad, Mirkwood, Isengaurd, Rohan, Gondor, Khazad-dum, Gondolin, Numenor, Mordor

play_type = int(input("would you like to 1: play a single round, or 2: a campain? respond with a number "))
if play_type == 1:
    re = int(input("Would you like to play a 1: country, or 2: in a battle "))
    if re == 1:
        region = int(input("Would you like to play 1: Misty Mountains, 2: Harad, 3: Mirkwood, 4: Isengaurd, 5: Rohan, 6: Gondor, 7: Khazad-dum, 8: Gondolin, 9: Numenor or 10: Mordor? "))
        regiondict[region]()
    if re == 2:
        battle = int(input("What battle and side would you like to fight in, even numbers are good side, odd is bad. Dagarlad: 1, 2. Helm's Deep: 3, 4. Pelenor Fields: 5, 6. "))
        battledict[battle](battle%2, set())
if play_type == 2:
    pass