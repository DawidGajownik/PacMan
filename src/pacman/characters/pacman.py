from typing import Tuple, Dict

from requests import Response

from pacman.characters.data import Data
from pacman.input.direction import Direction


class PacMan:
    """Pacman object class."""
    def __init__(self, data: Data, active: bool = True):
        """Init"""
        self.__mouth_angle = 0.0
        self.__mouth_dir = 1.0
        self.__angle = 0.0
        self.__current_dir = Direction.RIGHT
        self.__accelerometer = False
        self.__next_dir = Direction.RIGHT
        self.__queued_dir = Direction.RIGHT
        self.__very_next_dir = Direction.RIGHT
        self.__data = data
        self.__position = self.__data.coords[0][0]
        self.__initialized = active
        self.__remote = not active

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
    def remote(self) -> bool:
        return self.__remote

    @property
    def initialized(self) -> bool:
        return self.__initialized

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

    def accelerometer_on(self) -> None:
        self.__accelerometer = True

    def accelerometer_off(self) -> None:
        self.__accelerometer = False

    def move(self, direction: Direction) -> None:
        self.__queued_dir = direction

    def set_angle(self, angle: int) -> None:
        """Sets Pacman's rotation angle."""
        self.__angle = angle

    def set_direction_from_angle(self) -> None:
        """Sets direction from given angle"""
        self.__accelerometer = True
        if self.__angle < 45 or self.__angle > 315:
            self.__queued_dir = Direction.RIGHT
            if self.__angle < 45:
                self.__very_next_dir = Direction.DOWN
            if self.__angle > 315:
                self.__very_next_dir = Direction.UP
        if 45 < self.__angle < 135:
            self.__queued_dir = Direction.DOWN
            if self.__angle < 90:
                self.__very_next_dir = Direction.RIGHT
            if self.__angle > 90:
                self.__very_next_dir = Direction.LEFT
        if 135 < self.__angle < 225:
            self.__queued_dir = Direction.LEFT
            if self.__angle < 180:
                self.__very_next_dir = Direction.DOWN
            if self.__angle > 180:
                self.__very_next_dir = Direction.UP
        if 225 < self.__angle < 315:
            self.__queued_dir = Direction.UP
            if self.__angle < 270:
                self.__very_next_dir = Direction.LEFT
            if self.__angle > 270:
                self.__very_next_dir = Direction.RIGHT

    def update_online(self, r: Response) -> None:
        """Updated PacMan state"""
        if isinstance(r, list):
            self.__mouth_angle = r[0]
            self.__mouth_dir = r[1]
            self.__angle = r[2]
            self.__current_dir = Direction(r[3])
            self.__accelerometer = r[4]
            self.__next_dir = Direction(r[5])
            self.__queued_dir = Direction(r[6])
            self.__very_next_dir = Direction(r[7])
            self.__position = r[8]
            self.__initialized = True

    def to_dict(self) -> Dict:
        """Updated PacMan state"""
        return {
            0: self.__mouth_angle,
            1: self.__mouth_dir,
            2: self.__angle,
            3: self.__current_dir.value,
            4: self.__accelerometer,
            5: self.__next_dir.value,
            6: self.__queued_dir.value,
            7: self.__very_next_dir.value,
            8: self.__position,
            9: self.__initialized
        }

    def update(self) -> None:
        """Updates Pacman's state."""
        if self.__can_change():
            self.__change()
        self.__move_mouth()
        self.__queue_the_move()
        self.__reverse_direction_if_opposite()
        if self.__can_move():
            self.__move()
        else:
            self.__try_second_direction()

    def __try_second_direction(self) -> None:
        """
        If movement in current direction is impossible
        it tries to go in second-best direction based
        on angle calculated from accelerometers.
        It gives the gravity expression.
        """
        if self.__accelerometer:
            self.__current_dir = self.__very_next_dir

    def __reverse_direction_if_opposite(self) -> None:
        """
        If pacman is moving on the opposite direction than
        angle read from accelerometers it will turn back.
        It gives the gravity expression.
        """
        if self.__accelerometer and self.__direction_opposite():
            self.__current_dir = self.__very_next_dir

    def __direction_opposite(self) -> bool:
        """
        Returns true if pacman is moving in
        opposite direction than read from accelerometers.
        """
        return abs(self.__current_dir.value) == abs(self.__very_next_dir.value)

    def __change(self) -> None:
        """Changing moving direction to the next in the queue."""
        self.__current_dir = self.__next_dir

    def __opposite(self) -> bool:
        """
        Checks if the next queued move is in opposite direction.
        If so, moves immediately.
        """
        return abs(self.__current_dir.value) == abs(self.__next_dir.value)

    def __queue_the_move(self) -> None:
        """Queues the next movement direction."""
        self.__next_dir = self.__queued_dir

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
            self.__position += 4 * self.__data.speed

    def __move_left(self) -> None:
        """Moves Pacman to the left."""
        if not self.__maze_end():
            self.__position -= 4 * self.__data.speed

    def __move_up(self) -> None:
        """Moves Pacman upwards."""
        if not self.__maze_end():
            self.__position -= self.__data.pitch * self.__data.speed

    def __move_down(self) -> None:
        """Moves Pacman downwards."""
        if not self.__maze_end():
            self.__position += self.__data.pitch * self.__data.speed

    def __can_change(self) -> bool:
        """Checks whether Pacman can change direction."""
        if self.__opposite():
            return True
        if self.__in_the_middle_of_square():
            y, x = self.__find_maze_block()
            return not self.__data.maze.can_go(self.__next_dir, x, y)
        return False

    def __can_move(self) -> bool:
        """Checks whether Pacman can move in the current direction."""
        if self.__in_the_middle_of_square():
            y, x = self.__find_maze_block()
            return not self.__data.maze.can_go(self.__current_dir, x, y)
        return True

    def __find_maze_block(self) -> Tuple[int, int]:
        """Finds the maze coordinates of Pacman's current position."""
        for y, row in enumerate(self.__data.coords):
            for x, element in enumerate(row):
                if self.__position == element:
                    return y, x
        return -1, -1

    def __maze_end(self) -> bool:
        """Checks whether Pacman has reached the maze boundary."""
        if self.__current_dir == Direction.DOWN:
            return self.__position in self.__data.coords[-1]
        if self.__current_dir == Direction.UP:
            return self.__position in self.__data.coords[0]
        if self.__current_dir == Direction.LEFT:
            return any(
                self.__position == element
                for element in self.__data.left_row_coords
            )
        if self.__current_dir == Direction.RIGHT:
            return any(
                self.__position == element
                for element in self.__data.right_row_coords
            )

    def __in_the_middle_of_square(self) -> bool:
        """Checks whether Pacman is aligned with a maze square."""
        return any(self.__position in coord for coord in self.__data.coords)
