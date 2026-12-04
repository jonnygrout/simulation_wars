with open("advent of code/advent.txt") as f:
    bar_codes = f.readlines()

bar_codes = [bar.replace("\n", "") for bar in bar_codes]


total_instructions = 0
def check_period(code:str, per:int):
    per_pat = {x: None for x in range(per)} # restrictions for each index column
    for pat_ind in range(per): # iterating through columns
        for ind in range(pat_ind, len(code), per): # iterating through chars in columns
            char = code[ind]
            if char == "?":
                continue
            if per_pat[pat_ind]:
                if per_pat[pat_ind] == char:
                    continue
                else:
                    return False
            else:
                per_pat[pat_ind] = char
    return True

# Part 1
for bar in bar_codes:
    for period_length in range(1, len(bar)+1):
        if check_period(bar, period_length):
            total_instructions += period_length
            break


# Part 2
total_instructions = 0
bar_codes = ["".join(bar_codes)]
for bar in bar_codes:
    for period_length in range(1, len(bar)+1):
        if check_period(bar, period_length):
            total_instructions += period_length
            break

print(total_instructions)