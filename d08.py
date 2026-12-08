import numpy as np
import matplotlib.pyplot as plt
from copy import deepcopy

with open("08.txt", "r") as f:
    lines = f.readlines()

seed = lines[0].strip().split()[-1]
start = int(lines[1].strip().split()[-1])
length = int(lines[2].strip().split()[-1])
# seed = "abcde"
# start = 60
# length = 8


def required_iters(target_length):
    # target_len = len(seed) + N * (N + 1) / 2
    # target_len * 2 = len(seed) * 2 + N * (N + 1)
    # 0 = N**2 + N + (2 * len(seed) - 2 * cur_len)
    if target_length <= len(seed):
        return 0
    N = (-1 + np.sqrt(1 - 8 * len(seed) + 8 * target_length)) / 2
    return N


def at(seed, i):
    assert i >= 0
    if i < len(seed):
        return seed[i]

    iter_adding_the_i = int(np.ceil(required_iters(i + 1)))

    # on iter N we have added N characters from [N-1:N-1 + N] = [N-1:2*N - 1]
    iter_len = int(len(seed) + iter_adding_the_i * (iter_adding_the_i + 1) / 2)
    pos_in_src_block = iter_len - i - 1
    src_i = iter_adding_the_i - 1 + pos_in_src_block
    return at(seed, src_i)


res = []
for i in range(length):
    res.append(at(seed, start + i - 1))

print("".join(res))

start += 100000000000000
res = []
for i in range(length):
    res.append(at(seed, start + i - 1))

print("".join(res))
