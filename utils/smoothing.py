class Kalman1D:
    def __init__(self, process_var=1e-3, measure_var=1e-2, initial_value=0.0):
        self.x = float(initial_value)
        self.p = 1.0
        self.q = float(process_var)
        self.r = float(measure_var)

    def reset(self, value=0.0):
        self.x = float(value)
        self.p = 1.0

    def update(self, measurement):
        # Predict
        self.p += self.q

        # Update
        k = self.p / (self.p + self.r)
        self.x += k * (measurement - self.x)
        self.p *= (1 - k)

        return self.x