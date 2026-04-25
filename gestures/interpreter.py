import numpy as np
import math
import config

from utils.scales import SCALES, snap_index, get_chord
from utils.smoothing import Kalman1D
from gestures.quadrant_selector import QuadrantSelector


class GestureInterpreter:
    def __init__(self):
        self.freq_filter = Kalman1D()
        self.scale = SCALES[config.SCALE]
        self.selector = QuadrantSelector()

        self.prev_amp = 0.0

        self.lock_timer = 0
        self.lock_threshold = 20
        self.is_locked = False

        self.latched_feature = "lead"
        self.was_pinching = False
        
    def distance(self, a, b):
        return math.hypot(a.x - b.x, a.y - b.y)

    def interpret(self, hands):
        controls = {
            "freq": 440.0,
            "amp": 0.0,
            "play": False,
            "feature": "lead",
            "locked": False,
            "pan": 0.5,
            "reverb": 0.3,
            "filter": 2000,
            "mod": 0.0,
            "chord": []
        }

        if not hands:
            return controls

        h1 = hands[0]

        x1 = h1.landmark[8].x
        y1 = h1.landmark[8].y

        x1 = max(0.0, min(x1, 1.0))
        y1 = max(0.0, min(y1, 1.0))

        local_x = x1 / 0.5 if x1 < 0.5 else (x1 - 0.5) / 0.5
        local_y = y1 / 0.5 if y1 < 0.5 else (y1 - 0.5) / 0.5

        local_x = max(0.0, min(local_x, 1.0))
        local_y = max(0.0, min(local_y, 1.0))

        raw_freq = np.interp(local_x, [0, 1], config.FREQ_RANGE)

        raw_amp = (1 - local_y) * 0.6

        smoothed_freq = self.freq_filter.update(raw_freq)
        idx = snap_index(smoothed_freq, self.scale)
        freq = self.scale[idx]

        amp = raw_amp
        amp = 0.8 * self.prev_amp + 0.2 * amp
        self.prev_amp = amp
        amp = max(0.0, min(amp, 0.6))

        if local_y < 0.33:
            chord_type = "major"
        elif local_y < 0.66:
            chord_type = "minor"
        else:
            chord_type = "seventh"

        chord = get_chord(self.scale, idx, chord_type)

        pinch = self.distance(h1.landmark[4], h1.landmark[8]) < config.PINCH_THRESHOLD

        current_feature, _, _ = self.selector.update(x1, y1, pinch)

        if pinch and not self.was_pinching:
            self.latched_feature = current_feature

        if not pinch:
            self.latched_feature = current_feature

        self.was_pinching = pinch

        if pinch:
            self.lock_timer += 1
        else:
            self.lock_timer = 0
            self.is_locked = False

        if self.lock_timer > self.lock_threshold:
            self.is_locked = True

        controls.update({
            "freq": freq,
            "amp": amp,
            "play": pinch,
            "feature": self.latched_feature,
            "locked": self.is_locked,
            "pan": x1,
            "chord": chord
        })

        if len(hands) > 1:
            h2 = hands[1]
            x2 = h2.landmark[8].x
            y2 = h2.landmark[8].y

            controls["reverb"] = np.interp(x2, [0, 1], [0.1, 0.8])
            controls["filter"] = np.interp(y2, [1, 0], [300, 5000])
            controls["mod"] = np.interp(x2, [0, 1], [0.0, 5.0])

        return controls