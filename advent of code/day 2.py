from collections import Counter
input_program = "" \
"bgoogvbbggggbbbooovvbbggobroovrobbbbrgrbbgbgbvbbbgrvgbggvbvvrovorbgvbvbrbobvvobgbbgbgorvbgrgrgvgorbrrbroobgvgb" \
"bogvvrvvrbvoovorgovbvbbrvrrbvrvbrrbgbgbvrbggoroobbvovbgvvovvbovbvgoovbvvvovrrobobvovggbvrovvgbvovgrrovggbvggvro" \
"gorbogvoorbvvbvbovrrobbrorvgvggvrrgrogvorvorobbvrvrogovrgbobbrbbvgogogorgbbgvrvobvrvovbrvvrvoooovrrvgvgboobrgob" \
"brbovorgbvbgbbbrbgbrorogrobobgbogvvrrovrrgrorvbrobgbvvoorbggbgrbvgbobovgbgrgbrgborroggorbogogvovgbrbrrroobovorob" \
"gorooggbgvorggrbbbboooovrbbrvbggbvrbbvovgobbbvvoovorbrgvrogbovvrbvbgbgvgvgbrobbgooogbrggorbrgbrgobbogvbgbgbbvobb" \
"gvbgrorgrogbvorborbrvgvobrbvoovbvvbvvrrgbgrvvbrbbobbvgvoororooooborrbbbgvovogogrgorbobrbggvoorgrovvogrrrbrgbvbrb" \
"oobvobovvrrvbbvrvovbgrgvvbvvggovrobogvggobbvvbogbbvbvrvvbvvvogbbvorgggbgrrgvrrrbvogrbrbgggobvbgvgbbbbgborooobbrb" \
"rvobbbrgboorbrvvobvbrvovovrborvobbborbrobrrbgvvobooogbvbvovrvbvvbrvgvbbobovvvorbrrvvgrobvgbboogrbrbovgrovbrgbbggv" \
"gooovbrogogrgbbvogvggobogrgrrvvvbvbvbgobggvbbgrvbvrrorbgvvgogrbovog" \
"rorrgvrrvobbgvobbbvovrbbvggrobovvbbrvvgrrbgobbbgrrbgrgobbgrvgoborogvbgvgboogbbvovrgvbrorobbvvbvvoorvbbgvvborb"

pattern = "roygbv" #stays the same
def get_letter_distance(let_1, let_2):
    dist = next(ind for ind in range(1, 7) if pattern[(ind+pattern.find(let_1))%6] == let_2)
    return dist

current_index = 0
tot_dist = 0


# Part 1
for dest in input_program:
    tot_dist += get_letter_distance(pattern[current_index], dest)
    current_index = pattern.find(dest)
   
print(tot_dist)


# Part 2
sorted_program = ""
tot_dist = 0
current_index = 0
last_letter = "r"
input_letters = Counter(input_program)
for y in input_program:
    for letter in [pattern[pattern.find(last_letter)-x] for x in range(6)]:
        if input_letters[letter] > 0:
            sorted_program += letter
            input_letters[letter] -= 1
            break


for dest in sorted_program:
    tot_dist += get_letter_distance(pattern[current_index], dest)
    current_index = pattern.find(dest)
   
print(tot_dist)