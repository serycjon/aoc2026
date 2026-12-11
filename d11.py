import operator
import tqdm
import matplotlib.pyplot as plt

with open("11.txt", "r") as f:
    lines = [l.strip() for l in f.readlines()]


def parse_instruction(l):
    parts = l.split()
    assert len(parts) in (5, 9)
    if parts[2] == "acc":
        op = lambda acc: acc + int(parts[4])
    elif parts[4] == "acc":
        op = lambda acc: int(parts[2]) - acc
    else:
        raise Exception("unreachable")

    if len(parts) == 9:
        # condition
        comp = operator.lt if parts[7] == "<" else operator.gt
        value = int(parts[8])
        condition = lambda acc: comp(acc, value)
    else:
        condition = lambda acc: True
    return (op, condition)


def parse_back_instruction(l):
    parts = l.split()
    assert len(parts) in (5, 9)
    if parts[2] == "acc":
        op = lambda acc: acc - int(parts[4])
    elif parts[4] == "acc":
        op = lambda acc: int(parts[2]) - acc
    else:
        raise Exception("unreachable")

    if len(parts) == 9:
        # condition
        comp = operator.lt if parts[7] == "<" else operator.gt
        not_comp = operator.ge if parts[7] == "<" else operator.le
        value = int(parts[8])
        condition = lambda acc: comp(acc, value)
        not_cond = lambda acc: not_comp(acc, value)
    else:
        condition = None
        not_cond = None
    return (op, condition, not_cond, l)


instructions = [parse_instruction(l) for l in lines]

acc = 2026
for op, condition in instructions:
    if condition(acc):
        acc = op(acc)

print(acc)

back_instructions = reversed([parse_back_instruction(l) for l in lines])


class Interval:
    def __init__(self, bottom, top):
        self.bottom = min(bottom, top)
        self.top = max(top, bottom)

    def __add__(self, x):
        return Interval(self.bottom + x, self.top + x)

    __radd__ = __add__

    def __sub__(self, x):
        return Interval(self.bottom - x, self.top - x)

    def __rsub__(self, x):
        return Interval(x - self.bottom, x - self.top)

    def __repr__(self):
        return f"Interval({self.bottom}, {self.top})"

    def __lt__(self, thr):
        top = min(self.top, thr - 1)
        if top < self.bottom:
            return None
        else:
            return Interval(self.bottom, top)

    def __gt__(self, thr):
        bottom = max(self.bottom, thr + 1)
        if bottom > self.top:
            return None
        else:
            return Interval(bottom, self.top)

    def __le__(self, thr):
        top = min(self.top, thr)
        if top < self.bottom:
            return None
        else:
            return Interval(self.bottom, top)

    def __ge__(self, thr):
        bottom = max(self.bottom, thr)
        if bottom > self.top:
            return None
        else:
            return Interval(bottom, self.top)


# print(f"Interval(0, 5) - 11: {Interval(0, 5) - 11}")
# print(f"11 - Interval(0, 5): {11 - Interval(0, 5)}")


def combine(intervals):
    # print("---")
    intervals = [x for x in intervals if x is not None]

    result = []
    for i in sorted(intervals, key=lambda i: i.bottom):
        # print(
        #     f"checking {i} - {len(result)=}; {result[-1] if len(result) > 0 else None}"
        # )
        if len(result) > 0 and i.bottom <= result[-1].top + 1:
            result[-1].top = max(result[-1].top, i.top)
            # print("extending")
        else:
            result.append(Interval(i.bottom, i.top))
            # print("appending")
    return set(result)


current_values = set([Interval(2026, 2026)])
for i, (op, condition, not_condition, debug) in enumerate(back_instructions):
    # print(i, len(current_values))
    # print(current_values)
    # print(debug)

    previous = set()
    for current in current_values:
        parent = op(current)
        if condition is None:
            previous.add(parent)
        else:
            cut_parent = condition(parent)
            previous.add(cut_parent)
            not_cut_current = not_condition(current)
            previous.add(not_cut_current)

    current_values = combine(previous)

# plt.show()

# print(list(sorted(list(current_values))))
total = 0
for i in current_values:
    total += i.top - i.bottom + 1
print(total)
