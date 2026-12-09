from scipy.cluster.hierarchy import DisjointSet
from collections import deque, Counter, defaultdict
from itertools import combinations
from copy import deepcopy

from ortools.sat.python import cp_model


with open("09.txt", "r") as f:
    # with open("09_exlsolved.txt", "r") as f:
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


def infer_all(map, pos):
    t, l, r, b = tuple(map.get(pos + d, "X") for d in [-1, -1j, 1j, 1])
    t_conn = t in "|F7"
    b_conn = b in "|LJ"
    l_conn = l in "-FL"
    r_conn = r in "-7J"

    conns = [t_conn, b_conn, l_conn, r_conn]
    # print(conns)
    maybe = [x == "." for x in [t, b, l, r]]
    # conns = [c or m for c, m in zip(conns, maybe)]
    # if sum(conns) < 2:
    #     conns = [c or m for c, m in zip(conns, maybe)]
    # print(conns)

    def fits(conns, maybe, pattern):
        if sum(conns) > 2:
            return False
        count = 0
        for i in range(4):
            c, m, p = conns[i], maybe[i], pattern[i]
            if not p and c:
                return False
            if p and (c or m):
                count += 1
        if count == 2:
            return True

    results = []
    if fits(conns, maybe, [True, True, False, False]):
        results.append("|")
    if fits(conns, maybe, [False, False, True, True]):
        results.append("-")

    if fits(conns, maybe, [False, True, False, True]):
        results.append("F")
    if fits(conns, maybe, [False, True, True, False]):
        results.append("7")
    if fits(conns, maybe, [True, False, False, True]):
        results.append("L")
    if fits(conns, maybe, [True, False, True, False]):
        results.append("J")
    return results


def infer(map, pos):
    options = infer_all(map, pos)
    if len(options) == 1:
        return options[0]
    else:
        return None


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


def count_cost(map):
    costs = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    total = 0
    for pos, val in map.items():
        total += int(costs.get(val, 0) * (1 + pos.real + 1000 * pos.imag))
    return total


print(count_cost(map))


def extract_path(map, p, direction=None):
    conns = {
        "|": [1, -1],
        "-": [1j, -1j],
        "F": [1, 1j],
        "7": [1, -1j],
        "L": [-1, 1j],
        "J": [-1, -1j],
    }
    if direction is None:
        parts = [extract_path(map, p, d) for d in [1, -1, 1j, -1j]]
        parts = [p for p in parts if p is not None]
        assert len(parts) == 2
        path = list(reversed(parts[0][1:])) + parts[1]
        return path

    start_p = p
    current = map[p]
    if direction not in conns[current]:
        return None

    path = [p]

    while True:
        p = p + direction
        if p == start_p:
            print("loop")
            return path

        path.append(p)
        current = map[p]
        if current == ".":
            return path
        for d in conns[current]:
            if d != -direction:
                direction = d
                break


all_mapped = set()
components = []
for row in range(H):
    for col in range(W):
        p = row + col * 1j
        if p in all_mapped or map.get(p, ".") == ".":
            continue
        path = extract_path(map, p)
        without_ends = path[1:-1]
        all_mapped.update(without_ends)
        components.append(path)

# find islands of broken traces
broken_pos = [p for p, v in map.items() if v == "."]

ds = DisjointSet(broken_pos)
for p in broken_pos:
    for d in [1, -1, 1j, -1j]:
        if p + d in broken_pos:
            ds.merge(p, p + d)

from graphviz import Digraph, Graph

# dot = Graph()

islands = ds.subsets()
# # print(len(islands))
# island_lengths = [len(island) for island in islands]
# # print(island_lengths)
# # print(max(island_lengths))

# edges = set()
# for island in islands:
#     to_connect = []
#     for c_i, path in enumerate(components):
#         for p in [path[0], path[-1]]:
#             if p in island:
#                 to_connect.append((c_i, p))
#     # print(to_connect)
#     for i_a, i_b in combinations([tc[0] for tc in to_connect], 2):
#         dot.edge(str(i_a), str(i_b))
#         edges.add((i_a, i_b))
#         edges.add((i_b, i_a))


def island_solutions(island, map):
    if all(map[p] != "." for p in island):
        return [deepcopy(map)]

    results = []
    options = []
    for i_p, p in enumerate(island):
        possibilities = infer_all(map, p)
        if len(possibilities) == 0:
            return []
        options.append((i_p, possibilities))
        if len(possibilities) == 1:
            break

    i_p, possibilities = min(options, key=lambda x: len(x[1]))
    p = island[i_p]

    rest_island = island[:i_p] + island[i_p + 1 :]

    for c in possibilities:
        map[p] = c
        results.extend(island_solutions(rest_island, map))
        map[p] = "."
    return results


def extract_island_path(map, p, coming_direction, endpoints):
    conns = {
        "|": [1, -1],
        "-": [1j, -1j],
        "F": [1, 1j],
        "7": [1, -1j],
        "L": [-1, 1j],
        "J": [-1, -1j],
    }

    start_p = p
    current = map[p]
    for d in conns[current]:
        if d != -coming_direction:
            direction = d
            break

    path = [p]

    while True:
        p = p + direction

        path.append(p)

        if p in endpoints:
            return path

        if p == start_p:
            return None

        current = map[p]
        for d in conns[current]:
            if d != -direction:
                direction = d
                break


def show_around(map, p):
    for r in [-1, 0, 1]:
        line = []
        for c in [-1j, 0, 1j]:
            line.append(map.get(p + r + c, "#"))
        print("".join(line))


def show_around_pts(map, pts):
    rows = [int(p.real) for p in pts]
    cols = [int(p.imag) for p in pts]

    for r in range(min(rows) - 1, max(rows) + 1 + 1):
        line = []
        for c in range(min(cols) - 1, max(cols) + 1 + 1):
            line.append(map.get(r + c * 1j, "#"))
        print("".join(line))


def find_connections(map, entrances, debug_map=None, debug_pts=None):
    # print("aaaaa")
    connected = [False for _ in entrances]
    connections = []

    exits = [start - coming_from for start, coming_from, _ in entrances]
    components = [c for _, _, c in entrances]
    # print(f"exits: {exits}")
    # tmp_map_2 = deepcopy(map)

    for i, (start, coming_from, start_component_i) in enumerate(entrances):
        if connected[i]:
            continue
        path = extract_island_path(map, start, coming_from, exits)
        if path is None:
            # loop -> invalid map
            return []
        endpoint = path[-1]
        found = False
        for j, (start, coming_from, end_component_i) in enumerate(entrances):
            # if i == 14 and j == 16:
            #     print("TTTTTTTTTTTTTTTTTTTTT")
            #     print(f"endpoint: {endpoint}")
            #     print(f"start: {start}")
            #     print(f"coming_from: {coming_from}")
            #     print(f"already connected: {connected[j]}")
            #     print(f"start - coming_from: {start - coming_from}")
            #     print(f"path: {path}")
            #     print(
            #         f"endpoint == start - coming_from: {endpoint == start - coming_from}"
            #     )
            if (i == j) or connected[j]:
                continue
            if endpoint == start - coming_from and path[-2] == start:
                connected[i] = True
                connected[j] = True
                # print(f"connecting {i} and {j}")
                # print(f"via {path}")
                connections.append((start_component_i, end_component_i))
                # print(f"i, j: {i, j}")
                # print(f"path: {path}")
                # print(f"connected: {connected}")
                # print(f"connections: {connections}")
                found = True
                # for tmp in path[:-1]:
                #     tmp_map_2[tmp] = "?"
                break
        if not found:
            print(f"path not found: {path}")
    if not all(connected):
        print(f"entrances: {entrances}")
        print(f"{connections=}")
        print(f"connected: {connected}")
        comps = [x[2] for x in entrances]
        print(f"{comps=}")
        tmp_map = deepcopy(debug_map)

        print()

        for i in range(len(connected)):
            if not connected[i]:
                print(f"unconnected {i}: {entrances[i]}")
                # show_around(map, entrances[i][0])
                # if debug_map:
                #     show_around(debug_map, entrances[i][0])
                tmp_map[entrances[i][0]] = "X"

        show_around_pts(map, debug_pts)
        show_around_pts(tmp_map, debug_pts)
        show_around_pts(tmp_map_2, debug_pts)
        print()
        raise RuntimeError("something left unconnected")
    return connections


# for i, path in enumerate(components):
#     print(f"component {i}: {path}")


def update_map(old, new):
    result = {}
    for p, c in old.items():
        new_val = new.get(p, None)
        if c == "." and new_val is not None:
            result[p] = new_val
        else:
            result[p] = c
    return result


dot = Graph()
edges = []
all_island_results = []

for island in islands:
    # print()
    # print("################################")
    # print()

    # all ways to fill in the broken trace island
    island_results = []
    solns = island_solutions(list(island), map)

    # find which components become connected
    entrances = []
    for c_i, path in enumerate(components):
        start = path[0]
        coming_from = path[0] - path[1]
        if start in island:
            entrances.append((start, coming_from, c_i))

        start = path[-1]
        coming_from = path[-1] - path[-2]
        if start in island:
            entrances.append((start, coming_from, c_i))

    # if len(island) != 9:
    #     continue
    # print(f"len(island): {len(island)}")
    # print(f"entrances: {entrances}")
    # print(f"len(solns): {len(solns)}")
    possible_conns = Counter()
    conns_to_map = {}
    for s in solns:
        # print(f"{infer_all(s, 3 + 2j)}")
        component_conns = find_connections(s, entrances, map, list(island))
        local_conns = Counter(component_conns) + Counter(
            [(b, a) for a, b in component_conns]
        )
        top_count = local_conns.most_common(1)[0][1]
        if top_count > 1:
            # looping some component back to itself
            continue

        conns = tuple(sorted(list(component_conns)))
        possible_conns[conns] += 1
        conns_to_map[conns] = s
        # print("-------")
        # print(component_conns)
        # print(local_conns)
        # show(s)
        # print(f"{infer_all(s, 3 + 1j)}")
        # print(f"{infer_all(s, 4 + 1j)}")
        # print()
        # print("-------")
        # show(s)
    for connections, count in possible_conns.items():
        if count > 1:
            # not unique
            continue
        island_results.append((connections, conns_to_map[connections]))
    # print(f"len(island_results): {len(island_results)}")
    if len(island_results) == 1:
        connections, island_map = island_results[0]
        map = update_map(map, island_map)
    all_island_results.extend(island_results)
    for connections, island_map in island_results:
        for src, dst in connections:
            dot.edge(str(src), str(dst))
            edges.append((src, dst, island_map))

nodes = list(set([src for src, _, _ in edges] + [dst for _, dst, _ in edges]))
print(f"graph with {len(nodes)} nodes and {len(edges)} edges")

# dot.render("graph", format="png", view=True)


from ortools.sat.python import cp_model


def hamiltonian_infos(island_results):
    nodes = {
        node
        for connections, _ in island_results
        for edge in connections
        for node in edge
    }
    idx = {node: i for i, node in enumerate(nodes)}

    model = cp_model.CpModel()
    arcs = []
    groups = []

    for connections, island_map in island_results:
        selected = model.new_bool_var("group")
        groups.append((selected, island_map))

        for src, dst in connections:
            forward = model.new_bool_var("forward")
            backward = model.new_bool_var("backward")

            arcs.append((idx[src], idx[dst], forward))
            arcs.append((idx[dst], idx[src], backward))

            model.add(forward + backward == selected)

    model.add_circuit(arcs)

    solver = cp_model.CpSolver()
    status = solver.solve(model)

    if status == cp_model.INFEASIBLE:
        return None

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise RuntimeError(solver.status_name(status))

    return [
        island_map for selected, island_map in groups if solver.boolean_value(selected)
    ]


# print("finding hamilton")
selected_island_maps = hamiltonian_infos(all_island_results)
for island_map in selected_island_maps:
    map = update_map(map, island_map)

# show(map)
print(count_cost(map))
