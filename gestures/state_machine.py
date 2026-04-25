class GestureState:
    IDLE = 0
    PLAYING = 1

class GestureStateMachine:
    def __init__(self):
        self.state = GestureState.IDLE

    def update(self, pinch):
        if self.state == GestureState.IDLE and pinch:
            self.state = GestureState.PLAYING
        elif self.state == GestureState.PLAYING and not pinch:
            self.state = GestureState.IDLE

        return self.state