"""Piecewise-linear display bands for the advancing propeller sweeps."""

from bisect import bisect_right
from fractions import Fraction
from itertools import combinations, pairwise
from typing import NamedTuple


class Line(NamedTuple):
    offset: Fraction
    slope: Fraction

    @classmethod
    def through(cls, a, b, y, z):
        slope = (z - y) / (b - a)
        return cls(y - slope * a, slope)

    def at(self, x):
        return self.offset + self.slope * x


class Band:
    def __init__(self, pieces):
        self.pieces = []
        for a, b, line in pieces:
            if self.pieces:
                start, join, previous = self.pieces[-1]
                if join != a or line.at(a) != previous.at(a):
                    raise ValueError("display envelope must be continuous and complete")
                if previous == line:
                    self.pieces[-1] = (start, b, line)
                    continue
            self.pieces.append((a, b, line))
        self.knots = [a for a, _, _ in self.pieces] + [self.pieces[-1][1]]

    def line(self, x):
        if not self.knots[0] <= x <= self.knots[-1]:
            raise ValueError("display envelope queried outside guaranteed support")
        i = min(bisect_right(self.knots, x) - 1, len(self.pieces) - 1)
        return self.pieces[i][2]

    def at(self, x):
        return self.line(x).at(x)


def fixed_band(j, ordinates):
    return Band([(a, b, Line.through(a, b, y, z))
                 for (a, b), (y, z) in zip(pairwise(j), pairwise(ordinates), strict=True)])


def weight(x, first, second, maximize):
    if maximize:
        p, q = first[0], max(x, second[0])
    else:
        p, q = min(x, first[1]), second[1]
    return (x - p) / (q - p)


def shifted_band(j, widths, ordinates, upper):
    boxes = tuple((x - d, x + d) for x, d in zip(j, widths, strict=True))
    if any(b >= c for (_, b), (c, _) in pairwise(boxes)):
        raise ValueError("independent printed J boxes must be strictly ordered")
    start, stop = boxes[0][1], boxes[-1][0]
    grid = sorted({start, stop} | {x for box in boxes for x in box if start < x < stop})
    choose = max if upper else min
    pieces = []
    for a, b in pairwise(grid):
        mid = (a + b) / 2
        candidates = []
        for (first, second), (y, z) in zip(pairwise(boxes), pairwise(ordinates), strict=True):
            if first[0] <= mid <= second[1]:
                take_upper_weight = (z >= y) == upper
                first_value, last_value = (y + (z - y) * weight(x, first, second, take_upper_weight)
                                           for x in (a, b))
                candidates.append(Line.through(a, b, first_value, last_value))
        cuts = [a, b]
        for left, right in combinations(candidates, 2):
            if left.slope != right.slope:
                cross = (right.offset - left.offset) / (left.slope - right.slope)
                if a < cross < b:
                    cuts.append(cross)
        for x, y in pairwise(sorted(set(cuts))):
            pieces.append((x, y, choose(candidates, key=lambda line: line.at((x + y) / 2))))
    return Band(pieces)


def envelopes(run, allowance, robust):
    coords, horizontal, channels = run
    result = {}
    for channel, (centers, widths) in channels.items():
        bounds = []
        for sign in (-1, 1):
            ordinates = [x + sign * allowance * w for x, w in zip(centers, widths, strict=True)]
            band = shifted_band(coords, horizontal, ordinates, sign == 1) if robust else fixed_band(coords, ordinates)
            bounds.append(band)
        result[channel] = bounds
    return result


def guaranteed_window(low, high, gain):
    j, width, _ = low
    k, h, _ = high
    lo = max(j[0] + width[0], (k[0] + h[0]) / gain[0])
    hi = min(j[-1] - width[-1], (k[-1] - h[-1]) / gain[1])
    if not 0 < lo < hi:
        raise ValueError("no positive fixed comparison window")
    return lo, hi


def nominal_factor(low, high, window):
    a, b = window
    coords = sorted({a, b} | {x for run in (low, high) for x in run[0] if a < x < b})
    worst = []
    for name in low[2]:
        (lm, lw), (hm, hw) = ([fixed_band(run[0], values) for values in run[2][name]] for run in (low, high))
        worst.extend((abs(lm.at(x) - hm.at(x)) / (lw.at(x) + hw.at(x)), name, x) for x in coords)
    factor, channel, at = max(worst)
    return {"factor": factor, "channel": channel, "J": at}
