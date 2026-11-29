# Eligible denominator for claude/strip_swap_v2.py, from its own constants (no video needed).
import numpy as np
X0, CWID, sw, N = 81, 478, 32.0, 1489
first = int(np.ceil(3 * X0 / sw)); last = int(np.floor(3 * (X0 + CWID) / sw)) - 1; S = list(range(first, last + 1))
tot = el = 0
for f in range(40, 1440, 23):
    if f + 32 >= N: continue
    d = ((f + 36) >> 5) ^ ((f + 68) >> 5)
    for n in S:
        p = ((n + 8) ^ d) - 8; tot += 1; el += p in S
print("strips %d-%d (%d); rows %d; eligible (predicted partner inside crop) %d; 1677/%d = %.1f%%" % (first, last, len(S), tot, el, el, 100 * 1677 / el))
