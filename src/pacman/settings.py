from pacman.direction import Direction


class Settings:
    """Settings class"""
    def __init__(self) -> None:
        """Initialization"""
        self.running = True
        self.ay = 0.0
        self.ax = 0.0
        self.az = 0.0
        self.dir = Direction.RIGHT
        self.swipe = False
        self.x = 0.0
        self.y = 0.0

    def set_direction_from_angle(self, angle: int) -> None:
        """Sets direction from given angle"""
        if angle < 45 or angle > 315:
            self.dir = Direction.RIGHT
        if 45 < angle < 135:
            self.dir = Direction.DOWN
        if 135 < angle < 225:
            self.dir = Direction.LEFT
        if 225 < angle < 315:
            self.dir = Direction.UP
