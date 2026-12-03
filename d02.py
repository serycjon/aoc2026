from collections import defaultdict, Counter

pattern = "roygbv"

with open("02.txt", "r") as f:
    program = f.read().strip()

# program = "rybryb"

table = defaultdict(dict)

pattern2 = 2 * pattern
for src_i, src in enumerate(pattern):
    for dst in pattern:
        table[src][dst] = pattern2[src_i + 1 :].index(dst) + 1

current = "r"
dist = 0
for c in program:
    dist += table[current][c]
    current = c
# print(table)
print(dist)

instructions = Counter(program)
print(instructions)

current = "r"
dist = 0
while instructions.total() > 0:
    table_row = table[current]
    best_score = 0
    best_inst = None
    for inst, count_left in instructions.items():
        if count_left <= 0:
            continue
        score = table_row[inst]
        if score > best_score:
            best_score = score
            best_inst = inst

    dist += best_score
    current = best_inst
    instructions[best_inst] -= 1
print(dist)
