from itertools import product
from collections import deque

with open("05.txt", "r") as f:
    line = f.read().strip()


def safe(result, input):
    return result if len(result) <= 4 else input


def parse_op(op_str):
    try:
        num = int(op_str)
        return lambda x: safe(x + op_str if x != "0" else op_str, x)
    except:
        pass

    if op_str[0] == "*":
        num = int(op_str[1:])
        return lambda x: safe(str(int(x) * num), x)

    if op_str[0] == "/":
        num = int(op_str[1:])
        return lambda x: safe(str(int(int(x) / num)), x)

    if op_str == "oct":
        return lambda x: safe(f"{int(x):o}", x)

    if op_str == "bksp":
        return lambda x: safe(x[:-1] if len(x) > 1 else "0", x)

    assert len(op_str) == 4
    assert op_str[1:-1] == "->"

    a = op_str[0]
    b = op_str[-1]
    return lambda x: safe(x.replace(a, b), x)


buttons = []
for str_button in line.split():
    str_button = str_button[1:-1]
    op = parse_op(str_button)
    buttons.append(op)


def push(seq):
    x = "0"
    for op in seq:
        x = op(x)
    return x


results = set([])
for n in range(3 + 1):
    sequences = product(buttons, repeat=n)
    results.update({push(seq) for seq in sequences})

print(sum(int(x) for x in results))

results = set()
q = deque(["0"])

while len(q) > 0:
    val = q.pop()
    if val in results:
        continue
    results.add(val)

    for button_op in buttons:
        q.append(button_op(val))

print(sum(int(x) for x in results))
