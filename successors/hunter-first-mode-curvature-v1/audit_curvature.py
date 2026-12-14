"""Verify the attaining curves and their limiting chords without the solver."""

from fractions import Fraction as Q
from itertools import product
from math import comb


def check_witness(rows, witness, frequency_width, speed_width, q):
    assert 0 < q <= 1 and frequency_width >= 0 and speed_width >= 0
    assert rows[0][0] > speed_width
    assert all(b[0] - a[0] > 2 * speed_width for a, b in zip(rows, rows[1:]))
    points = []
    for (rpm, f), (address, speed, ordinate) in zip(rows, witness, strict=True):
        x, y = Q(speed), Q(ordinate)
        assert rpm == address and abs(x - rpm) <= speed_width
        assert f > frequency_width
        assert q * (f - frequency_width)**2 <= y <= (f + frequency_width)**2
        points.append((x**2, y))
    for (a, ya), (b, yb), (c, yc) in zip(points, points[1:], points[2:]):
        assert (yb - ya) * (c - b) >= (yc - yb) * (b - a)
    return len(points)


def forcing_values(rows, addresses, frequency_width, speed_width):
    a, b, c = addresses
    assert a < b < c
    readings = dict(rows)
    end_lo = (readings[a] - frequency_width)**2
    end_hi = (readings[c] - frequency_width)**2
    assert end_lo < end_hi
    weighted = []
    for offset_a, offset_b, offset_c in product((-speed_width, speed_width), repeat=3):
        x, y, z = (a + offset_a)**2, (b + offset_b)**2, (c + offset_c)**2
        assert x < y < z
        weighted.append(((z - y) * end_lo + (y - x) * end_hi) / (z - x))
    return min(weighted), (readings[b] + frequency_width)**2


def audit(plan, groups, mark, saved):
    if not __debug__:
        raise RuntimeError("Run the certificate audit with assertions enabled")
    assert all(saved[k] == v for k, v in mark.items())
    scenarios = [(int(p), window) for p in groups for window in plan["reading_windows"]]
    samples = chords = 0
    for (pitch, window), result in zip(scenarios, saved["reading_window_comparisons"], strict=True):
        assert result["pitch_deg"] == pitch and all(result[k] == v for k, v in window.items())
        rows = groups[str(pitch)]
        assert result["triplets"] == comb(len(rows), 3)
        d, h = Q(window["frequency_halfwidth_Hz"]), Q(window["speed_halfwidth_rpm"])
        q = Q(result["normalized_ratio_squared"])
        samples += check_witness(rows, result["witness"], d, h, q)
        if q < 1:
            chord, upper = forcing_values(rows, result["forcing_rpm"], d, h)
            assert chord > upper and q * chord == upper
            chords += 1
        else:
            assert not result["forcing_rpm"]

    d = Q(plan["speed_only_frequency_halfwidth_Hz"])
    for pitch, result in zip(groups, saved["speed_only_comparisons"], strict=True):
        assert result["pitch_deg"] == int(pitch)
        rows = groups[pitch]
        h = Q(result["minimum_speed_halfwidth_rpm"])
        samples += check_witness(rows, result["witness"], d, h, Q(1))
        if h:
            chord, upper = forcing_values(rows, result["forcing_rpm"], d, h)
            nominal, _ = forcing_values(rows, result["forcing_rpm"], d, Q(0))
            # The right interpolation weight strictly decreases with the halfwidth.
            assert nominal > chord == upper
            chords += 1
        else:
            assert not result["forcing_rpm"]
    return {
        "status": "PASS",
        "certificates": len(scenarios) + len(groups),
        "reading_witness_checks": samples,
        "positive_lower_bound_chords": chords,
    }
