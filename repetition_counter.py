
class RepetitionCounter:

    def __init__(self, standing_angle=160, bottom_angle=100):
        self.standing_angle = standing_angle
        self.bottom_angle = bottom_angle
        self.phase = None
        self.reps = 0

    def update(self, angle):

        if angle is None:
            return self.reps

        if self.phase is None:
            if angle >= self.standing_angle:
                self.phase = "UP"

        elif self.phase == "UP":
            if angle <= self.bottom_angle:
                self.phase = "DOWN"

        elif self.phase == "DOWN":
            if angle >= self.standing_angle:
                self.reps += 1
                self.phase = "UP"

        return self.reps

    def reset(self):
        self.phase = None
        self.reps = 0
