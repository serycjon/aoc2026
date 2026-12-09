from collections import deque


with open("09.txt", "r") as f:
    lines = [l.strip() for l in f.readlines()]

map = {}
for row, line in enumerate(lines):
    for col, c in enumerate(line):
        if c == "#":
            continue
        coord = row + col * 1j
        map[coord] = c

H = len(lines)
W = len(lines[0])


# def is_inside(coord):
#     return z.real >= 0 and z.real < W and z.imag >= 0 and z.imag < H


def infer(map, pos):
    t, l, r, b = tuple(map.get(pos + d, "X") for d in [-1, -1j, 1j, 1])
    t_conn = t in "|F7"
    b_conn = b in "|LJ"
    l_conn = l in "-FL"
    r_conn = r in "-7J"

    conns = [t_conn, b_conn, l_conn, r_conn]
    maybe = [x == "." for x in [t, b, l, r]]
    # print(conns)
    # print(maybe)
    if sum(conns) < 2:
        conns = [c or m for c, m in zip(conns, maybe)]
    # print(conns)

    if conns == [True, True, False, False]:
        return "|"

    if conns == [False, False, True, True]:
        return "-"

    if conns == [False, True, False, True]:
        return "F"
    if conns == [False, True, True, False]:
        return "7"
    if conns == [True, False, False, True]:
        return "L"
    if conns == [True, False, True, False]:
        return "J"


def show(map):
    result = []
    for row in range(H):
        line = []
        for col in range(W):
            c = map.get(row + col * 1j, "#")
            line.append(c)
        result.append("".join(line))
    print("\n".join(result))


q = deque([coord for coord, val in map.items() if val == "."])

while len(q) > 0:
    cur = q.popleft()
    if map.get(cur, None) != ".":
        continue

    new_val = infer(map, cur)

    if new_val is not None:
        map[cur] = new_val
        for d in [1, -1, 1j, -1j]:
            q.append(cur + d)

# show(map)
# print(infer(map, 1j))

costs = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
total = 0
for pos, val in map.items():
    total += int(costs.get(val, 0) * (1 + pos.real + 1000 * pos.imag))
print(total)
