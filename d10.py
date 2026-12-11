from collections import deque
from heapq import heappush, heappop

with open("10.txt", "r") as f:
    lines = [l.strip() for l in f.readlines()]

line_groups = [[]]
for l in lines:
    if l == "":
        line_groups.append([])
    else:
        line_groups[-1].append(l)

plans = []
for lines in line_groups:
    plan = {}
    for row, line in enumerate(lines):
        for col, c in enumerate(line):
            plan[row + col * 1j] = c
    plans.append(plan)


def bfs(start, plan):
    q = deque([(start, 0)])
    visited = {start}

    while len(q) > 0:
        p, dist = q.popleft()

        if plan[p] == "S":
            return dist

        for d in [1, -1, 1j, -1j]:
            new_p = p + d
            if plan[new_p] in ".S" and new_p not in visited:
                visited.add(new_p)
                q.append((new_p, dist + 1))


total = 1
for plan in plans:
    starts = [p for p, c in plan.items() if c == "@"]

    region_total = 0
    for start in starts:
        region_total += bfs(start, plan)

    total *= region_total

print(total)


def astar(starts, plan):
    ends = tuple(p for p, c in plan.items() if c == "S")

    def dist_fn(xs, ys):
        return max(abs(x.real - y.real) + abs(x.imag - y.imag) for x, y in zip(xs, ys))

    heap = []
    tie_break = 0
    heappush(heap, (dist_fn(starts, ends), 0, tie_break, tuple(starts)))

    visited = set()

    while len(heap) > 0:
        priority, dist, _, positions = heappop(heap)

        if positions in visited:
            continue

        visited.add(positions)

        if positions == ends:
            return dist

        for delta in [1, -1, 1j, -1j]:
            new_positions = []
            for p in positions:
                new_p = p + delta
                if plan[new_p] in ".S@":
                    new_positions.append(new_p)
                else:
                    new_positions.append(p)
            new_positions = tuple(new_positions)
            if new_positions not in visited:
                tie_break += 1
                entry = (
                    dist + 1 + dist_fn(new_positions, ends),
                    dist + 1,
                    tie_break,
                    new_positions,
                )

                heappush(heap, entry)


total = 1
for plan in plans:
    starts = [p for p, c in plan.items() if c == "@"]

    region_total = astar(starts, plan)

    total *= region_total

print(total)
