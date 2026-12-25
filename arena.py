from simwars.model.crea_asbly import battlesetup


while True:
    try:
        tot_money = int(input("How much money is allowed for each team? "))
    except Exception:
        print("Enter a counting number.")
        tot_money = False
    if tot_money:
        break

battlesetup(set(), tot_money, set(), tot_money, narration=True, extended_stats=True, titles=True, audio_level=0)
