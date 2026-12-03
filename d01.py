import math
from collections import Counter

with open("01.txt", "r") as f:
    data = [int(x.strip()) for x in f.readlines()]

counter = Counter(data)
print(math.prod([value for value, count in counter.most_common(3)]))
print(math.prod([value for value, count in counter.most_common(len(counter))[-3:]]))
