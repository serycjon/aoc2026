with open("03.txt", "r") as f:
    lines = [l.strip() for l in f.readlines()]

H, W = len(lines), len(lines[0])
map = set([])
for row, line in enumerate(lines):
    for col, c in enumerate(line):
        if c == "#":
            map.add((row, col))

assert H == W
# print(H, W)
# print(len(map))


def is_square(r, c, size, map):
    return map.issuperset([(r, c + size), (r + size, c), (r + size, c + size)])


n_squares = 0
for r, c in map:
    for size in range(1, H):
        if is_square(r, c, size, map):
            n_squares += 1

print(n_squares)


def is_rotated_square(r, c, size, map, rot):
    # rot is how much of the edge goes down instead of right
    edge = (rot, size - rot)
    cur = (r, c)
    corners = []
    for i in range(3):
        cur = (cur[0] + edge[0], cur[1] + edge[1])
        corners.append(cur)
        edge = (edge[1], -edge[0])

    # corners = [
    #     (r + rot, c + size - rot),
    #     (r + size - rot, c - rot),
    #     (r + size, c + size - rot - 1),
    # ]
    # if r == 0 and c == 2 and size == 3:
    #     print(corners)
    return map.issuperset(corners)


# print(map)

n_squares = 0
for r, c in map:
    for size in range(1, H):
        for rot in range(size):
            if is_rotated_square(r, c, size, map, rot):
                # print((r, c, size, rot))
                n_squares += 1

print(n_squares)
