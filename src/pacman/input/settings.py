from pacman.input.direction import Direction


class SteeringSettings:
    """Settings class"""
    def __init__(self) -> None:
        """Initialization"""
        self.running = True
        self.ay = 0.0
        self.ax = 0.0
        self.az = 0.0
        self.dir = Direction.RIGHT
        self.swipe = False
        self.accelerometer = False
        self.second_dir = Direction.RIGHT
        self.x = 0.0
        self.y = 0.0

    def set_direction_from_angle(self, angle: int) -> None:
        """Sets direction from given angle"""
        self.accelerometer = True
        if angle < 45 or angle > 315:
            self.dir = Direction.RIGHT
            if angle < 45:
                self.second_dir = Direction.DOWN
            if angle > 315:
                self.second_dir = Direction.UP
        if 45 < angle < 135:
            self.dir = Direction.DOWN
            if angle < 90:
                self.second_dir = Direction.RIGHT
            if angle > 90:
                self.second_dir = Direction.LEFT
        if 135 < angle < 225:
            self.dir = Direction.LEFT
            if angle < 180:
                self.second_dir = Direction.DOWN
            if angle > 180:
                self.second_dir = Direction.UP
        if 225 < angle < 315:
            self.dir = Direction.UP
            if angle < 270:
                self.second_dir = Direction.LEFT
            if angle > 270:
                self.second_dir = Direction.RIGHT
