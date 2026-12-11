
class RepetitionCounter:

    def __init__(
        self,
        standing_angle=160,
        bottom_angle=100,
        confirmation_frames=3
    ):

        if not 0 <= bottom_angle < standing_angle <= 180:
            raise ValueError("Invalid repetition angle thresholds")

        if confirmation_frames < 1:
            raise ValueError("confirmation_frames must be at least 1")
        
        self.standing_angle = standing_angle
        self.bottom_angle = bottom_angle
        self.confirmation_frames = confirmation_frames
        self.phase = None
        self.reps = 0
        self.frame_count = 0

    
    def update(self, angle):

        if angle is None or not 0 <= angle <= 180:
            self.frame_count = 0
            return self.reps

        if self.phase is None:
            if angle >= self.standing_angle:
                self.phase = "UP"
            return self.reps

        if self.phase == "UP" and angle <= self.bottom_angle:
            self.frame_count += 1

            if self.frame_count >= self.confirmation_frames:
                self.phase = "DOWN"
                self.frame_count = 0

        elif self.phase == "DOWN" and angle >= self.standing_angle:
            self.frame_count += 1

            if self.frame_count >= self.confirmation_frames:
                self.reps += 1
                self.phase = "UP"
                self.frame_count = 0

        else:
            self.frame_count = 0

        return self.reps


    def reset(self):
        self.phase = None
        self.reps = 0
        self.frame_count = 0

    def set_thresholds(self, standing_angle, bottom_angle):
        if not 0 <= bottom_angle < standing_angle <= 180:
            raise ValueError("Invalid repetition angle thresholds")

        self.standing_angle = standing_angle
        self.bottom_angle = bottom_angle
        self.reset()