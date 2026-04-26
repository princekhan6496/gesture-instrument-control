import numpy as np
import math

class GestureInterpreter:
    def __init__(self):
        self.prev_freq = 440.0
        self.prev_amp = 0.2
        self.smoothing = 0.2
        self.play_state = False

    def smooth(self, prev, new):
        return prev + self.smoothing * (new - prev)

    def distance(self, a, b):
        return math.hypot(a.x - b.x, a.y - b.y)

    def get_zone(self, x, y):
        if x < 0.5 and y < 0.5:
            return "piano"       # Piano
        elif x >= 0.5 and y < 0.5:
            return "violin"      # Violin
        elif x < 0.5 and y >= 0.5:
            return "bass"      # Bass
        else:
            return "flute"   # Flute

    def interpret(self, hands):
        controls = {
            "freq": 440.0,
            "amp": 0.0,
            "play": False,
            "pan": 0.5,
            "feature": "pad",
            "chord": []
        }

        if not hands:
            return controls

        h = hands[0]

        x = h.landmark[8].x
        y = h.landmark[8].y

        # Frequency mapping
        freq = np.interp(x, [0, 1], [220, 880])
        freq = self.smooth(self.prev_freq, freq)

        # Amplitude mapping
        amp = np.interp(y, [1, 0], [0.0, 0.6])
        amp = self.smooth(self.prev_amp, amp)

        self.prev_freq = freq
        self.prev_amp = amp

        # Pinch detection
        pinch_dist = self.distance(h.landmark[4], h.landmark[8])
        play = pinch_dist < 0.05

        self.play_state = play

        # Instrument zone
        feature = self.get_zone(x, y)

        # Simple chord (root + fifth)
        chord = [freq, freq * 1.5]

        controls.update({
            "freq": freq,
            "amp": amp,
            "play": self.play_state,
            "pan": x,
            "feature": feature,
            "chord": chord
        })

        return controls
