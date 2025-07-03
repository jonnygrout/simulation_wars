import random
import battlesim
import crea_asbly
import gamestages as gs



def Numenor():
    input("You will be fighting Numenor, a very powerful contry. At first you will be fighting a small group of only 21 people.")
    t1, t2 = gs.numenor_stage1(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.numenor_stage1(set())
    input("Congratualtions, you won, now face 60, a full platoon of numenoreans, including cavalry.")
    t1, t2 = gs.numenor_stage2(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.numenor_stage2(set())
    input("Congratualtions, you won, and now face 142, along with 2 numenorean captains.")
    t1, t2 = gs.numenor_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.numenor_stage3(set())
    input("Congratualtions, you won, and now face the finnal numenorean force: captains, bowmen, cavalry, and spearmen, totaling over 350 warriors")
    t1, t2 = gs.numenor_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.numenor_stage3(set())
    input("Great Job, you have taken control of the numenoreans, one of the most powerful fighting forces in middle earth.")

def Gondor():
    input("You will be fighting gondor, a powerful nation. At first you will be fighting a small group of only 21 people.")
    t1, t2 = gs.gondor_stage1(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.gondor_stage1(set())
    input("Great job, you won, now face 70, a full platoon of gondoreans, including archers and spearmen.")
    t1, t2 = gs.gondor_stage2(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.gondor_stage2(set())
    input("Great job, you won, and now face 142, along with 2 gondorean captains.")
    t1, t2 = gs.gondor_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.gondor_stage3(set())
    input("Great job, you won, and now face the finnal gondorean force: captains, bowmen, cavalry, and swordmen, totaling almost 300 warriors")
    t1, t2 = gs.gondor_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.gondor_stage3(set())
    input("Amazing job concering Gondor.")

def Rohan():
    input("You will be fighting Rohan, the horse lords. At first you will be fighting a group of only 15 cavalry.")
    t1, t2 = gs.rohan_stage1(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.rohan_stage1(set())
    input("Great job, you won, now you face a captain of the mark, along with his honor gaurd of 30 men")
    t1, t2 = gs.rohan_stage2(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.rohan_stage2(set())
    input("Great job, you won, and now face the finnal force of Rohan: including over 100 cavalry, and an Ent")
    t1, t2 = gs.rohan_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.rohan_stage3(set())
    input("Great job, you won, and now control Rohan, neighboor of Isengaurd and gondor")

def Isengaurd():
    input("You will be fighting Isengaurd, home to soruman and his Uruk-Hai, you will start by facing a scouting group of 13 Uruk Hai warriors.")
    t1, t2 = gs.isengaurd_stage1(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.isengaurd_stage1(set())
    input("Great job, you won, now face a raiding party of 30 Uruk's with crossbowmen and warg ridders.")
    t1, t2 = gs.isengaurd_stage2(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.isengaurd_stage2(set())
    input("Great job, you won, and they have sent an entire company, with 100 Uruk Hai and 1 captain.")
    t1, t2 = gs.isengaurd_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.isengaurd_stage3(set())
    input("Great job, you won, and now face the finnal isengaurd force: captains, bowmen, warg ridders, and spearmen, totaling over 250 warriors")
    t1, t2 = gs.isengaurd_stage4(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.isengaurd_stage4(set())
    input("Amazing job concoring isengaurd.")

def Mordor():
    input("You will be fighting mordor, home to salron the dark lord and barad-dur, you will start by facing a scouting group of 20 orc warriors.")
    t1, t2 = gs.mordor_stage1(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.mordor_stage1(set())
    input("Great job, you won, now face an orc legion, with 55 fighters and a captain.")
    t1, t2 = gs.mordor_stage2(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.mordor_stage2(set())
    input("Great job, you won, and they have sent an entire small army to beat you, with near 200 warriors and warg ridders.")
    t1, t2 = gs.mordor_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.mordor_stage3(set())
    input("Great job, you won, and they have sent an entire army, with over 300 orcs, and even some mountain trolls.")
    t1, t2 = gs.mordor_stage4(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.mordor_stage4(set())
    input("Great job, you won, and now face the final mordor force: orcs, captains, warg ridders, trolls, and even nazgul with the wicth-king himself at the head.")
    t1, t2 = gs.mordor_stage5(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.mordor_stage5(set())
    input("Amazing job concoring mordor, you have beaten salron, something it took all of middle earth, or the numenoreans at the height of their power to do.")

def Rivendell():
    input("You will be fighting rivendell, the home of the high elves. At first you will be fighting a group of only 12 elves.")
    t1, t2 = gs.rivendell_stage1(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.rivendell_stage1(set())
    input("Great job, you won, you now face 40 elves, a formitable force since each is very skilled.")
    t1, t2 = gs.rivendell_stage2(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.rivendell_stage2(set())
    input("Great job, you won, and now face 80 elves and a elven captain.")
    t1, t2 = gs.rivendell_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.rivendell_stage3(set())
    input("Great job, you won, and they have sent an entire army for them, over 180 high elves, with every different type represented.")
    t1, t2 = gs.rivendell_stage4(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.rivendell_stage4(set())
    input("Great job, you won, and now control rivendell, and of high elves in middle earth.")

def Mirkwood():
    input("You will be fighting mirkwood, home to the wood elves, greatest of archers. At first you will be fighting a group of only 10 elves.")
    t1, t2 = gs.mirkwood_stage1(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.mirkwood_stage1(set())
    input("Great job, you won, you now face 35 elves, with many archers.")
    t1, t2 = gs.mirkwood_stage2(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.mirkwood_stage2(set())
    input("Great job, you won, and now face the final force of mirkwood with almost 100 elves, and elven princes of the wood elves (basicly legolas)")
    t1, t2 = gs.mirkwood_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.mirkwood_stage3(set())
    input("Great job, you won, and now control mirkwood, and of all wood elves in middle earth")

def Harad():
    input("You will be fighting harad, the land of many evil men, you face a scout group of 10 men.")
    t1, t2 = gs.harad_stage1(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.harad_stage1(set())
    input("Great job, you won, they have sent a squad with 20 men to exterminate you.")
    t1, t2 = gs.harad_stage2(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.harad_stage2(set())
    input("Great job, you won, and now 65 fighters and a chieftan.")
    t1, t2 = gs.harad_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.harad_stage3(set())
    input("Great job, you won, and they have sent an entire army for them, over 180 warriors, with 3 chieftans and 2 mumikil.")
    t1, t2 = gs.harad_stage4(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.harad_stage4(set())
    input("Great job, you won, and now control harad, and umbar and other mercinarys cow down before you.")

def Erebor():
    input("You will be fighting erebor, the kingdom of mountain dwarves. You face 8 warriors of great skill")
    t1, t2 = gs.erebor_stage1(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.erebor_stage1(set())
    input("Great job, you won, they sent 40 more men with crossbowmen and volcanic dwarves.")
    t1, t2 = gs.erebor_stage2(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.erebor_stage2(set())
    input("Great job, you won, and now face war chariots, axes, and crossbows.")
    t1, t2 = gs.erebor_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.erebor_stage3(set())
    input("Great job, you won, and the last force of erebor is gathered against you with captains, chariots, and courage.")
    t1, t2 = gs.erebor_stage4(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.erebor_stage4(set())
    input("Great job, you won, and now control erebor, the center of mountain dwarves and the volcano dwarves.")

def Misty_Mountains():
    input("You are taking control of the misty mountains, home of goblins and some cave trolls.")
    t1, t2 = gs.misty_mountains_stage1(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.misty_mountains_stage1(set())
    input("Great job, you won, now you fave 30 goblins of very little skill.")
    t1, t2 = gs.misty_mountains_stage2(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.misty_mountains_stage2(set())
    input("Great job, you won, over 100 goblins, including 2 cave trolls.")
    t1, t2 = gs.misty_mountains_stage3(set())
    while t2:
        input("You have failed, try again.")
        t1, t2 = gs.misty_mountains_stage3(set())
    input("Great job, you won, and now control the misty_mountains.")


def campain():
    pass

regiondict = {1:Numenor, 2:Gondor, 3:Rohan, 4:Isengaurd, 5:Mordor, 6:Rivendell, 7:Mirkwood, 8:Harad, 9:Erebor, 10:Misty_Mountains}
battledict = {1:gs.Dagarlad, 2:gs.Dagarlad, 3:gs.Helms_Deep, 4:gs.Helms_Deep, 5:gs.Pelenor_Fields, 6:gs.Pelenor_Fields}

play_type = int(input("would you like to 1: play a single round, or 2: a campain? respond with a number "))
if play_type == 1:
    re = int(input("Would you like to play a 1: country, or 2: in a battle "))
    if re == 1:
        region = int(input("Would you like to play 1: Numenor, 2: Gondor, 3: Rohan, 4: Isengaurd, 5: Mordor, 6: Rivendell, 7: Mirkwood, 8: Harad, 9: Erebor or 10: Misty Mountains? "))
        regiondict[region]()
    if re == 2:
        battle = int(input("What battle and side would you like to fight in, even numbers are good side, odd is bad. Dagarlad: 1, 2. Helm's Deep: 3, 4. Pelenor Fields: 5, 6. "))
        battledict[battle](battle, set())
if play_type == 2:
    pass
# to add to countrys: misty mountains
# campain levels: misty mountains, Mirkwood, Harad, Isengaurd, Rohan, Gondor, Erebor, Rivendell, Numenor, Mordor