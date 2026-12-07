from collections import deque, defaultdict
from enum import Enum, auto
from graphlib import TopologicalSorter
import matplotlib.pyplot as plt
import numpy as np
import tqdm
from copy import deepcopy
# import cv2

with open("07.txt", "r") as f:
    lines = [l.strip() for l in f.readlines()]


class Kind(Enum):
    AT = auto()
    BETWEEN = auto()
    DELTA = auto()
    LEFTMOST = auto()
    RIGHTMOST = auto()


graph = defaultdict(list)
t_graph = defaultdict(set)

from graphviz import Digraph, Graph

dot = Digraph(engine="dot")
# dot = Graph(engine="dot")

for line in lines:
    words = line.split()
    target = words[0]
    debug = False
    if target == "SJPQ":
        # print(line, words)
        debug = True
    if words[2] == "at":
        source = tuple(int(x) for x in words[3].split(","))
        kind = Kind.AT
        srcs = set()
        dot.node(target, style="filled", fillcolor="blue")
    elif words[2] == "between":
        source = (words[3], words[5])
        kind = Kind.BETWEEN
        srcs = set([words[3], words[5]])
        for src in srcs:
            dot.edge(target, src, color="green")
    else:
        source = (tuple(int(x) for x in words[2].split(",")), words[4])
        kind = Kind.DELTA
        srcs = set([words[4]])
        if source[0][0] == 0 and source[0][1] == 0:
            print(f"{target} and {source[1]} equal")
        for src in srcs:
            dot.edge(target, src, color="red")

        # if debug:
        #     print(srcs)
        #     print(kind)

    graph[target].append((kind, source))

    t_graph[target].update(srcs)

t_graph_orig = deepcopy(t_graph)

# dot.attr(rankdir="TB")
with dot.subgraph() as s:
    s.attr(rank="source")
    s.node("X", style="filled", fillcolor="red")
# dot.node("X", style="filled", fillcolor="red")

# dot.render("graph", format="png", view=True)


# print(graph["SHOVEL"])
# print(graph)
# print(len(graph))

ts = TopologicalSorter(t_graph)
order = tuple(ts.static_order())
# print(order)

positions = {}
for node in order:
    if node not in graph:
        positions[node] = None
        # print(f"--- {node} not found")
        # for src, (kind, source) in graph.items():
        #     if kind is Kind.DELTA and source[1] == node:
        #         print(src, kind, source)
        #     elif kind is Kind.BETWEEN and source[0] == node or source[1] == node:
        #         print(src, kind, source)
    else:
        for kind, source in graph[node]:
            if kind is Kind.AT:
                positions[node] = source
                break
            elif kind is Kind.DELTA:
                delta, wrt = source
                if wrt in positions:
                    orig = positions[wrt]
                    if orig is None:
                        positions[node] = None
                    else:
                        positions[node] = (orig[0] + delta[0], orig[1] + delta[1])
                        break
            elif kind is Kind.BETWEEN:
                a, b = source
                if a in positions and b in positions:
                    p_a = positions[a]
                    p_b = positions[b]
                    if p_a is None or p_b is None:
                        positions[node] = None
                    else:
                        positions[node] = (
                            (p_a[0] + p_b[0]) // 2,
                            (p_a[1] + p_b[1]) // 2,
                        )
                        break

print(",".join([str(x) for x in positions["SHOVEL"]]))
# print(",".join([str(x) for x in positions["X"]]))

# all_pos = []
# for node in graph:
#     if positions[node] is not None:
#         # print(
#         #     node,
#         #     ",".join([str(x) for x in positions[node]])
#         #     if positions[node] is not None
#         #     else None,
#         # )
#         all_pos.append(list(positions[node]))

# pos = np.array(all_pos)
# # print(pos)

# # end = np.amax(pos)
# # orig = np.amin(pos)
# # sz = end - orig + 1 + 300
# # map = np.ones((sz, sz), dtype=np.uint8) * 255

# # for x, y in pos:
# #     for i in range(300):
# #         for j in range(300):
# #             map[y - orig + i, x - orig + j] -= 10

# # cv2.imwrite("map.png", map)

# plt.scatter(pos[:, 0], pos[:, 1])

# edges = []
# max_size = 0
# best_start = None
# best_edge = None
# for i_a, pos_a in enumerate(tqdm.tqdm(pos)):
#     for pos_b in pos[i_a + 1 :, :]:
#         edge = pos_b - pos_a
#         mid = (pos_a + pos_b) // 2
#         if np.linalg.norm(edge) < max_size:
#             continue
#         # if not np.any(np.all(pos == mid, axis=1)):
#         #     continue
#         for src, other in edges:
#             if np.dot(edge, other) == 0 and np.linalg.norm(edge) == np.linalg.norm(
#                 other
#             ):
#                 max_size = np.linalg.norm(edge)
#                 best_start = pos_a
#                 best_edge = edge
#                 # print(edge, other)
#                 # print(mid)

#         edges.append((pos_a, edge))

# print(max_size)
# print(best_start)
# print(best_edge)
# print(best_start[0] + best_edge[0] // 2, best_start[1] + best_edge[1] // 2)

# from z3 import Solver, Int, And, sat

# nodes = {}


# def node(name):
#     return Int(f"{name}_x"), Int(f"{name}_y")


# def the_node(name, nodes):
#     if name not in nodes:
#         nodes[name] = node(name)

#     return nodes[name]


# s = Solver()

# for line in lines:
#     words = line.split()
#     target = the_node(words[0], nodes)
#     if words[2] == "at":
#         source = tuple(int(x) for x in words[3].split(","))
#         s.assert_and_track(
#             And(target[0] == source[0], target[1] == source[1]), f"{words[0]} at"
#         )
#     elif words[2] == "between":
#         a = the_node(words[3], nodes)
#         b = the_node(words[5], nodes)
#         mid = target
#         s.assert_and_track(
#             And(2 * mid[0] == a[0] + b[0], 2 * mid[1] == a[1] + b[1]),
#             f"{words[0]} between {words[3]} and {words[5]}",
#         )
#     else:
#         wrt = the_node(words[4], nodes)
#         delta = tuple(int(x) for x in words[2].split(","))
#         s.assert_and_track(
#             And(target[0] == wrt[0] + delta[0], target[1] == wrt[1] + delta[1]),
#             f"{words[0]} at delta wrt {words[4]}",
#         )

# x = nodes["X"]

# from z3.z3util import get_vars


# def slice_solver(solver, target):
#     relevant_vars = set(get_vars(target))
#     remaining = [(c, set(get_vars(c))) for c in solver.assertions()]
#     selected = []

#     changed = True

#     while changed:
#         changed = False
#         for constraint, variables in remaining[:]:
#             if variables & relevant_vars:
#                 selected.append(constraint)
#                 relevant_vars.update(variables)
#                 remaining.remove((constraint, variables))
#                 changed = True

#     reduced = Solver(ctx=solver.ctx)
#     reduced.add(*selected)
#     return reduced


# s2 = slice_solver(s, x)
# if s2.check() == sat:
#     m = s2.model()
#     print([m.eval(v, model_completion=True).as_long() for v in x])


# q = deque(["X"])
# known = set()
# while len(q) > 0:
#     cur = q.popleft()
#     print(cur)
#     successors = graph[cur]
#     print(f"{successors=}")
#     predecessors = {k for k, v in graph.items() if cur in v}
#     print(f"{predecessors=}")

t_graph = t_graph_orig

# print("----")
# q = deque([k for k, v in graph.items() if any(x is Kind.AT for x in v[0])])
# while len(q) > 0:
#     cur = q.popleft()
#     print(cur)
#     successors = t_graph[cur]
#     for node in successors:
#         pass
#     # print(f"{successors=}")
#     predecessors = {k for k, v in t_graph.items() if cur in v}
#     # print(f"{predecessors=}")

#     neighs = successors | predecessors


# # print(t_graph["SJPQ"])
nodes = list(set().union(*list(t_graph.values()), set(t_graph.keys())))
# print(nodes)
# print(nodes)
# print(t_graph)
N_nodes = len(nodes)
A = []  # np.zeros((N_nodes * 2, N_nodes * 2))
B = []  # np.zeros((N_nodes * 2, 1))


def node_x_i(name, nodes):
    try:
        return nodes.index(name) * 2
    except Exception:
        print(f"{name} not in nodes")


for line in lines:
    words = line.split()
    target = words[0]
    if words[2] == "at":
        a = np.zeros((2, N_nodes * 2))
        a[0][node_x_i(target, nodes)] = 1
        a[1][node_x_i(target, nodes) + 1] = 1
        A.append(a)
        B.append([int(x) for x in words[3].split(",")])
    elif words[2] == "between":
        source = (words[3], words[5])
        a = np.zeros((2, N_nodes * 2))
        a[0][node_x_i(target, nodes)] = -2
        a[1][node_x_i(target, nodes) + 1] = -2
        a[0][node_x_i(words[3], nodes)] = 1
        a[1][node_x_i(words[3], nodes) + 1] = 1
        a[0][node_x_i(words[5], nodes)] = 1
        a[1][node_x_i(words[5], nodes) + 1] = 1
        A.append(a)
        B.append([0, 0])
    else:
        a = np.zeros((2, N_nodes * 2))
        a[0][node_x_i(target, nodes)] = 1
        a[1][node_x_i(target, nodes) + 1] = 1
        a[0][node_x_i(words[4], nodes)] = -1
        a[1][node_x_i(words[4], nodes) + 1] = -1
        A.append(a)
        B.append([int(x) for x in words[2].split(",")])

A = np.concatenate(A, axis=0)
b = np.concatenate(B)

# print(f"{A.shape = }")
# print(f"{b.shape = }")
x, res, rank, s = np.linalg.lstsq(A, b)
print(
    f"{int(np.round(x[node_x_i('X', nodes)]))},{int(np.round(x[node_x_i('X', nodes) + 1]))}"
)
