from itertools import batched, zip_longest

with open("04.txt", "r") as f:
    lines = [l.strip() for l in f.readlines()]


def check_size(line, size):
    instructions = None
    for batch in batched(line, size):
        # print(f"{instructions = }, {batch = }")
        if instructions is None:
            instructions = list(batch)
            continue
        for i, (c_i, c_b) in enumerate(zip_longest(instructions, batch, fillvalue="?")):
            # print(f"{c_i=} | {c_b=}")
            if c_i != c_b:
                if c_i != "?" and c_b != "?":
                    return False, None
                elif c_b != "?":
                    instructions[i] = c_b
    return True, instructions


# print(check_size("o??v???y", 5))

total = 0
for line in lines:
    for size in range(1, len(line) + 1):
        possible, instructions = check_size(line, size)
        if possible:
            # print(size, instructions)
            total += size
            break
print(total)

total = 0
line = "".join(lines)
for size in range(1, len(line) + 1):
    possible, instructions = check_size(line, size)
    if possible:
        # print(size, instructions)
        total += size
        break
print(total)
