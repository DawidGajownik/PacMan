from typing import List, Tuple

from pacman.input.direction import Direction
from pacman.game.maze import Maze
from pacman.input.settings import SteeringSettings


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
        self.__coords_x_y = self.__set_coords_x_y()
        self.__speed = speed
        self.__current_dir = Direction.RIGHT
        self.__next_dir = Direction.RIGHT
        self.__maze = maze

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

    def update(self, settings: SteeringSettings) -> None:
        """Updates Pacman's state."""
        if self.__can_change():
            self.__change()
        self.__move_mouth()
        self.__queue_the_move(settings)
        self.__reverse_direction_if_opposite(settings)
        if self.__can_move():
            self.__move()
        else:
            self.__try_second_direction(settings)

    def __try_second_direction(self, settings: SteeringSettings) -> None:
        """
        If movement in current direction is impossible
        it tries to go in second-best direction based
        on angle calculated from accelerometers.
        It gives the gravity expression.
        """
        if settings.accelerometer:
            self.__current_dir = settings.second_dir

    def __reverse_direction_if_opposite(
        self, settings: SteeringSettings
    ) -> None:
        """
        If pacman is moving on the opposite direction than
        angle read from accelerometers it will turn back.
        It gives the gravity expression.
        """
        if self.__direction_opposite(settings):
            if settings.accelerometer:
                self.__current_dir = settings.second_dir

    def __direction_opposite(self, settings: SteeringSettings) -> bool:
        """
        Returns true if pacman is moving in
        opposite direction than read from accelerometers.
        """
        return abs(self.__current_dir.value) == abs(settings.second_dir.value)

    def __change(self) -> None:
        """Changing moving direction to the next in the queue."""
        self.__current_dir = self.__next_dir

    def __opposite(self) -> bool:
        """
        Checks if the next queued move is in opposite direction.
        If so, moves immediately.
        """
        return abs(self.__current_dir.value) == abs(self.__next_dir.value)

    def __queue_the_move(self, settings: SteeringSettings) -> None:
        """Queues the next movement direction."""
        self.__next_dir = settings.dir

    def __move(self) -> None:
        """Moves Pacman in the current direction."""
        if self.__current_dir == Direction.RIGHT:
            self.__move_right()
        if self.__current_dir == Direction.LEFT:
            self.__move_left()
        if self.__current_dir == Direction.UP:
            self.__move_up()
        if self.__current_dir == Direction.DOWN:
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
            return not self.__maze.can_go(self.__next_dir, x, y)
        return False

    def __can_move(self) -> bool:
        """Checks whether Pacman can move in the current direction."""
        if self.__in_the_middle_of_square():
            y, x = self.__find_maze_block()
            return not self.__maze.can_go(self.__current_dir, x, y)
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
        if self.__current_dir == Direction.DOWN:
            return self.__position in self.__coords[-1]
        if self.__current_dir == Direction.UP:
            return self.__position in self.__coords[0]
        if self.__current_dir == Direction.LEFT:
            return any(
                self.__position == element
                for element in self.__left_row_coords
            )
        if self.__current_dir == Direction.RIGHT:
            return any(
                self.__position == element
                for element in self.__right_row_coords
            )

    def __in_the_middle_of_square(self) -> bool:
        """Checks whether Pacman is aligned with a maze square."""
        return any(self.__position in coord for coord in self.__coords)

    def __set_coords_x_y(self) -> List[List[tuple[int, int]]]:
        """Return coordinates in y/x tuple format"""
        return [
            [
                (col // self.__pitch, (col % self.__pitch) // 4)
                for col in row
            ] for row in self.__coords
        ]
