# audio_engine.py

import numpy as np
import sounddevice as sd
import soundfile as sf
import cv2


class AudioEngine:
    def __init__(self):
        self.sample_rate = 44100
        self.blocksize = 512
        self.prev_freq = 440.0
        self.prev_amp = 0.0
        
        self.samples = {
            "pad": self.load_sample("samples/piano.wav"),
            "lead": self.load_sample("samples/violin.wav"),
            "bass": self.load_sample("samples/bass.wav"),
            "texture": self.load_sample("samples/flute.wav"),
        }

        self.active_notes = []
        self.last_play = False

        self.stream = sd.OutputStream(
            channels=2,
            callback=self.callback,
            samplerate=self.sample_rate,
            blocksize=self.blocksize,
            dtype="float32",
            latency="low"
        )
        self.stream.start()

    def load_sample(self, path):
        data, _ = sf.read(path, dtype="float32")
        if data.ndim > 1:
            data = data[:, 0]
        return data

    def update(self, controls):
        if controls["play"]:
            if not self.last_play:
                # create notes only once per pinch
                self.active_notes = []
                instrument = controls["feature"]

                for f in controls.get("chord", [controls["freq"]]):
                    self.active_notes.append({
                        "freq": f,
                        "amp": controls["amp"],
                        "instrument": instrument,
                        "pos": 0.0
                    })
            else:
                # only update amp (DO NOT touch freq or pos → prevents glitch)
                for note in self.active_notes:
                    note["amp"] = controls["amp"]

            self.last_play = True
        else:
            self.last_play = False
            self.active_notes = []

    def callback(self, outdata, frames, time, status):
        mix = np.zeros(frames, dtype=np.float32)

        for note in self.active_notes:
            data = self.samples[note["instrument"]]

            # FIX: remove pitch-based rate changes (causes double-speed artifacts)
            rate = note["freq"] / 440.0 * 0.5

            positions = note["pos"] + rate * np.arange(frames)
            positions = positions % (len(data) - 1)

            idx = positions.astype(np.int32)
            frac = positions - idx

            next_idx = np.minimum(idx + 1, len(data) - 1)

            samples = (1 - frac) * data[idx] + frac * data[next_idx]

            note["pos"] += rate * frames

            mix += samples * note["amp"] / max(1, len(self.active_notes)) * 0.8

        mix = np.tanh(mix)

        outdata[:] = np.column_stack((mix, mix))

    def render_overlay(self, frame, controls):
        import config

        h, w, _ = frame.shape

        cv2.line(frame, (w // 2, 0), (w // 2, h), (80, 80, 80), 1)
        cv2.line(frame, (0, h // 2), (w, h // 2), (80, 80, 80), 1)

        cv2.putText(frame, "PIANO", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 200, 255), 2)
        cv2.putText(frame, "VIOLIN", (w // 2 + 20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 255, 150), 2)
        cv2.putText(frame, "BASS", (20, h // 2 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 150, 150), 2)
        cv2.putText(frame, "FLUTE", (w // 2 + 20, h // 2 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 150), 2)

        name = config.INSTRUMENTS.get(controls.get("feature"), "Unknown")

        cv2.putText(frame, f"INST: {name}", (10, h - 120),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        cv2.putText(frame, f"AMP: {controls.get('amp', 0):.2f}", (10, h - 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 255), 1)

        cv2.putText(frame, "Pinch = Play | Q = Quit",
                    (w // 2 - 150, h - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)
        freq = controls.get("freq", 0)
        amp = controls.get("amp", 0)

        # Detect increase / decrease
        freq_dir = "+" if freq > self.prev_freq else "-"
        amp_dir = "+" if amp > self.prev_amp else "-"

        # Display values
        cv2.putText(frame, f"FREQ: {freq:.1f} Hz {freq_dir}",
                    (10, h - 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 200, 100), 2)

        cv2.putText(frame, f"VOL: {amp:.2f} {amp_dir}",
                    (10, h - 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 255, 200), 2)

        # Save previous values
        self.prev_freq = freq
        self.prev_amp = amp
        
    def stop(self):
        self.stream.stop()