class QuadrantSelector:
    def __init__(self):
        self.features = ("pad", "lead", "bass", "texture")

    def get_quadrant(self, x, y):
        if x < 0.5 and y < 0.5:
            return 0
        if x >= 0.5 and y < 0.5:
            return 1
        if x < 0.5 and y >= 0.5:
            return 2
        return 3

    def update(self, x, y, pinch):
        q = self.get_quadrant(x, y)
        return self.features[q], q, False