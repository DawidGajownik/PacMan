from typing import List, Tuple

from .direction import Direction
from .maze import Maze
from .settings import Settings


class PacMan:
    """Pacman object class."""
    def __init__(
        self,
        pitch: int,
        coords: List[List[int]],
        maze: Maze,
        speed: int = 1
    ):
        """Init"""
        self.__mouth_angle = 0.0
        self.__mouth_dir = 1.0
        self.__angle = 0.0
        self.__coords = coords
        self.__position = coords[0][0]
        self.__left_row_coords = [row[0] for row in self.__coords]
        self.__right_row_coords = [row[-1] for row in self.__coords]
        self.__pitch = pitch
        self.__coords_x_y = [
            [
                (col // self.__pitch, (col % self.__pitch)//4)
                for col in row
            ] for row in self.__coords
        ]
        self.__speed = speed
        self.__current_move = Direction.RIGHT
        self.__next_move = Direction.RIGHT
        self.__maze = maze
        self.__time_accumulator = 0.0
        self.__fixed_dt = 1.0 / 60.0

    def __move_mouth(self) -> None:
        """Moving mouth method"""
        self.__mouth_angle += self.__mouth_dir
        if self.__mouth_angle >= 60.0:
            self.__mouth_angle = 60.0
            self.__mouth_dir = -5.0
        elif self.__mouth_angle <= 0.0:
            self.__mouth_angle = 0.0
            self.__mouth_dir = 5.0

    @property
    def mouth(self) -> float:
        """Returns actual mouth openness angle."""
        return self.__mouth_angle

    @property
    def angle(self) -> float:
        """Returns pacman rotation."""
        return self.__angle

    @property
    def position(self) -> int:
        """Returns pacman position."""
        return self.__position

    def set_angle(self, angle: int) -> None:
        """Sets Pacman's rotation angle."""
        self.__angle = angle

    def update(self, settings: Settings, dt: float) -> None:
        """Updates Pacman's state using fixed time steps."""
        self.__time_accumulator += min(dt, 0.25)
        while self.__time_accumulator >= self.__fixed_dt:
            self.update_step(settings)
            self.__time_accumulator -= self.__fixed_dt

    def update_step(self, settings: Settings) -> None:
        """Updates Pacman's state."""
        if self.__can_change():
            self.__change()
        self.__move_mouth()
        self.__queue_the_move(settings)
        if abs(self.__current_move.value) == abs(settings.second_dir.value):
            if settings.accelerometer:
                self.__current_move = settings.second_dir
        if self.__can_go():
            self.__move()
        elif settings.accelerometer:
            self.__current_move = settings.second_dir
            if self.__can_go():
                self.__move()

    def __change(self) -> None:
        """Changing moving direction to the next in the queue."""
        self.__current_move = self.__next_move

    def __opposite(self) -> bool:
        """
        Checks if the next queued move is in opposite direction.
        If so, moves immediately.
        """
        return abs(self.__current_move.value) == abs(self.__next_move.value)

    def __queue_the_move(self, settings: Settings) -> None:
        """Queues the next movement direction."""
        self.__next_move = settings.dir

    def __move(self) -> None:
        """Moves Pacman in the current direction."""
        if self.__current_move == Direction.RIGHT:
            self.__move_right()
        if self.__current_move == Direction.LEFT:
            self.__move_left()
        if self.__current_move == Direction.UP:
            self.__move_up()
        if self.__current_move == Direction.DOWN:
            self.__move_down()

    def __move_right(self) -> None:
        """Moves Pacman to the right."""
        if not self.__maze_end():
            self.__position += 4 * self.__speed

    def __move_left(self) -> None:
        """Moves Pacman to the left."""
        if not self.__maze_end():
            self.__position -= 4 * self.__speed

    def __move_up(self) -> None:
        """Moves Pacman upwards."""
        if not self.__maze_end():
            self.__position -= self.__pitch * self.__speed

    def __move_down(self) -> None:
        """Moves Pacman downwards."""
        if not self.__maze_end():
            self.__position += self.__pitch * self.__speed

    def __can_change(self) -> bool:
        """Checks whether Pacman can change direction."""
        if self.__opposite():
            return True
        if self.__in_the_middle_of_square():
            y, x = self.__find_maze_block()
            return not self.__maze.can_go(self.__next_move, x, y)
        return False

    def __can_go(self) -> bool:
        """Checks whether Pacman can move in the current direction."""
        if self.__in_the_middle_of_square():
            y, x = self.__find_maze_block()
            return not self.__maze.can_go(self.__current_move, x, y)
        return True

    def __find_maze_block(self) -> Tuple[int, int]:
        """Finds the maze coordinates of Pacman's current position."""
        for y, row in enumerate(self.__coords):
            for x, element in enumerate(row):
                if self.__position == element:
                    return y, x
        return -1, -1

    def __maze_end(self) -> bool:
        """Checks whether Pacman has reached the maze boundary."""
        if self.__current_move == Direction.DOWN:
            return self.__position in self.__coords[-1]
        if self.__current_move == Direction.UP:
            return self.__position in self.__coords[0]
        if self.__current_move == Direction.LEFT:
            return any(
                self.__position == element
                for element in self.__left_row_coords
            )
        if self.__current_move == Direction.RIGHT:
            return any(
                self.__position == element
                for element in self.__right_row_coords
            )

    def __in_the_middle_of_square(self) -> bool:
        """Checks whether Pacman is aligned with a maze square."""
        return any(self.__position in coord for coord in self.__coords)
