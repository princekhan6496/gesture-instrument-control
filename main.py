import cv2
import os
import warnings

from hand_tracker import HandTracker
from gestures.interpreter import GestureInterpreter
from audio_engine import AudioEngine
from manual import print_manual

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
warnings.filterwarnings("ignore")

print_manual()

tracker = HandTracker()
gesture = GestureInterpreter()
audio = AudioEngine()

screen_w, screen_h = 1280, 720

try:
    import tkinter as tk
    root = tk.Tk()
    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()
    root.destroy()
except:
    pass

win_w, win_h = int(screen_w * 0.8), int(screen_h * 0.8)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, win_w)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, win_h)

cv2.namedWindow("Gesture Synth", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Gesture Synth", win_w, win_h)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    hands, frame = tracker.process(frame)
    controls = gesture.interpret(hands)

    audio.update(controls)
    audio.render_overlay(frame, controls)

    cv2.imshow("Gesture Synth", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
audio.stop()