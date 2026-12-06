import numpy as np
import cv2
from collections import defaultdict

with open("06.txt", "r") as f:
    lines = [l.strip() for l in f.readlines()]

graph = defaultdict(set)

for line in lines:
    src, dsts = line.split("-")
    dsts = dsts.split(",")
    for dst in dsts:
        graph[int(src)].add(int(dst))
        graph[int(dst)].add(int(src))

# print(len(graph))
H = W = int(len(graph) ** 0.5)

map = [[None for _ in range(W)] for _ in range(H)]

# populate first row
corner = next((src for src in graph if len(graph[src]) == 2))
second = next(iter(graph[corner]))


def pop_conn(a, b, graph):
    graph[a].remove(b)
    graph[b].remove(a)


map[0][0] = corner
map[0][1] = second
pop_conn(corner, second, graph)

cur = second
for col in range(2, H - 1):
    for neigh in graph[cur]:
        if len(graph[neigh]) == 3:
            pop_conn(cur, neigh, graph)
            cur = neigh
            map[0][col] = neigh
            break
for neigh in graph[cur]:
    if len(graph[neigh]) == 2:
        pop_conn(cur, neigh, graph)
        cur = neigh
        map[0][col + 1] = neigh
        break

# populate the rest
for row in range(1, H):
    for col in range(W):
        upper = map[row - 1][col]
        assert len(graph[upper]) == 1
        cur = next(iter(graph[upper]))
        map[row][col] = cur
        pop_conn(cur, upper, graph)
        if col > 0:
            pop_conn(cur, map[row][col - 1], graph)

print(map[H // 2][W // 2])


def find_positions(map, ids):
    current_positions = {}
    for row, line in enumerate(map):
        for col, id in enumerate(line):
            if id in ids:
                current_positions[id] = [row, col]
    return current_positions


map = np.array(map)

wanted_positions = {1: [47, 30], 2: [29, 59], 3: [56, 35]}
dst_list = [wanted_positions[i] for i in [1, 2, 3]]
src_list = [find_positions(map, [1, 2, 3])[i] for i in [1, 2, 3]]

src = np.array(src_list).astype(np.float32)
dst = np.array(dst_list).astype(np.float32)

# print(src.shape)
# print(dst.shape)

A = cv2.getAffineTransform(
    np.array(src).astype(np.float32), np.array(dst).astype(np.float32)
).astype(int)

src = np.array(find_positions(map, [2026])[2026] + [1])

dst = np.matmul(A, src)
# print(src)
# print(dst)

print(f"{dst[0]},{dst[1]}")

# print(find_positions(map, [1, 2, 3]))


# def perform(rot, flip, positions):
#     oriented = {i: [x, y] if flip == 0 else [y, x] for i, (x, y) in positions.items()}
#     if rot == 1:
#         oriented = {i: [c, H + 1 - r] for i, (r, c) in oriented.items()}
#     elif rot == 2:
#         oriented = {i: [H + 1 - r, W + 1 - c] for i, (r, c) in oriented.items()}
#     elif rot == 3:
#         oriented = {i: [H + 1 - c, r] for i, (r, c) in oriented.items()}
#     return oriented


# found = False
# for rot in range(4):
#     for flip in range(2):
#         oriented = np.rot90(map, k=rot)
#         if flip == 1:
#             oriented = np.transpose(oriented)

#         oriented_positions = find_positions(oriented, [1, 2, 3])
#         oriented_list = [oriented_positions[i] for i in [1, 2, 3]]
#         print(oriented_list)
#         print(wanted_list)

#         if all(oriented_positions[i] == wanted_positions[i] for i in [1, 2, 3]):
#             found = True
#             break
#     if found:
#         break

# print(current_positions)
