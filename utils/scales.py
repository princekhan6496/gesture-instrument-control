# utils/scales.py

import numpy as np

BASE = np.array([
    261.63, 293.66, 329.63, 349.23,
    392.00, 440.00, 493.88
])


def build_scale(base, octaves=4):
    return np.concatenate([base * (2 ** i) for i in range(octaves)])


SCALES = {
    "C_MAJOR": build_scale(BASE)
}


def snap_index(freq, scale):
    return int(np.argmin(np.abs(scale - freq)))


def get_chord(scale, idx, chord_type="major"):
    if chord_type == "major":
        intervals = (0, 2, 4)
    elif chord_type == "minor":
        intervals = (0, 2, 3)
    elif chord_type == "seventh":
        intervals = (0, 2, 4, 6)
    else:
        intervals = (0,)

    max_idx = len(scale) - 1
    return [scale[min(idx + i, max_idx)] for i in intervals]