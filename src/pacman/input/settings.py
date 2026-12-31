class SteeringSettings:
    """Settings class"""
    def __init__(self) -> None:
        """Initialization"""
        self.running = True
        self.ay = 0.0
        self.ax = 0.0
        self.az = 0.0
        self.x = 0.0
        self.y = 0.0
        self.swipe = False
