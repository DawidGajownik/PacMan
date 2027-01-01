from __future__ import annotations

from __future__ import annotations
import math
from math import inf
from typing import Tuple, Dict, List

from pacman.characters import Data
from pacman.input.direction import Direction


def _pitagoras(x1: int, y1: int, x2: int, y2: int) -> int:
    diff_x = abs(x1 - x2)
    diff_y = abs(y1 - y2)
    return int(math.sqrt(diff_x * diff_x + diff_y * diff_y))


class PacMan:
    """Pacman object class."""
    def __init__(self, data: Data, name: str, active: bool = True):
        """Init"""
        self.__name = name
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
        self.__diameter = self.__data.diameter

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
    def data(self) -> Data:
        """Returns Pacman's game data."""
        return self.__data

    @property
    def name(self) -> str:
        """Returns Pacman's name."""
        return self.__name

    @property
    def remote(self) -> bool:
        """Returns whether Pacman is controlled remotely."""
        return self.__remote

    @property
    def initialized(self) -> bool:
        """Returns whether Pacman's state has been initialized."""
        return self.__initialized

    @property
    def mouth(self) -> float:
        """Returns the current mouth openness angle."""
        return self.__mouth_angle

    @property
    def angle(self) -> float:
        """Returns Pacman's rotation angle."""
        return self.__angle

    @property
    def position(self) -> int:
        """Returns Pacman's position in the maze."""
        return self.__position

    @property
    def x(self) -> int:
        """Returns Pacman's horizontal maze coordinate."""
        return int((self.__position % self.__data.pitch) / 4)

    @property
    def y(self) -> int:
        """Returns Pacman's vertical maze coordinate."""
        return int((self.__position // self.__data.width) / 4)

    def accelerometer_on(self) -> None:
        """Enables accelerometer control."""
        self.__accelerometer = True

    def accelerometer_off(self) -> None:
        """Disables accelerometer control."""
        self.__accelerometer = False

    def move(self, direction: Direction) -> None:
        """Queues the requested movement direction."""
        self.__queued_dir = direction

    def set_angle(self, angle: int) -> None:
        """Sets Pacman's rotation angle."""
        self.__angle = angle

    def set_direction_from_angle(self) -> None:
        """Sets movement directions based on the current rotation angle."""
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

    def update_online(self, r: List) -> None:
        """Updates Pacman's state using data received from the server."""
        if isinstance(r, list):
            self.__name = r[0]
            self.__mouth_angle = r[1]
            self.__mouth_dir = r[2]
            self.__angle = r[3]
            self.__current_dir = Direction(r[4])
            self.__accelerometer = r[5]
            self.__next_dir = Direction(r[6])
            self.__queued_dir = Direction(r[7])
            self.__very_next_dir = Direction(r[8])
            self.__position = r[9]
            self.__initialized = True
            self.__remote = True

    def to_dict(self) -> Dict:
        """Serializes Pacman's state into a dictionary."""
        return {
            self.__name: {
                0: self.__name,
                1: self.__mouth_angle,
                2: self.__mouth_dir,
                3: self.__angle,
                4: self.__current_dir.value,
                5: self.__accelerometer,
                6: self.__next_dir.value,
                7: self.__queued_dir.value,
                8: self.__very_next_dir.value,
                9: self.__position,
                10: self.__initialized
            }
        }

    def __desired_coords(self, center: bool) -> Tuple[int, int]:
        """
        Calculates Pacman's predicted coordinates
        based on its current direction.
        """
        x = self.x
        y = self.y
        dir = self.__queued_dir if center else self.__current_dir
        if abs(dir.value) == 1:
            x += dir.value * self.__data.speed
        if abs(dir.value) == 2:
            y += (dir.value // 2) * self.__data.speed
        return x, y

    def __center_dist(
        self, opponent: PacMan, predicted: bool, center: bool
    ) -> int:
        """Calculates the distance between Pacman and an opponent's centers."""
        if predicted:
            x, y = self.__desired_coords(center)
        else:
            x = self.x
            y = self.y
        return _pitagoras(x, y, opponent.x, opponent.y)

    def __they_will_collide(self, opponent: PacMan, center: bool) -> bool:
        """Checks whether Pacman and an opponent are predicted to collide."""
        actual_distance = self.__center_dist(opponent, False, center)
        future_distance = self.__center_dist(opponent, True, center)
        if future_distance >= actual_distance:
            return False
        return future_distance < self.__diameter

    def __will_collide(
        self, opponents: List[PacMan], center: bool = False
    ) -> bool:
        """Checks whether Pacman is predicted to collide with any opponent."""
        for opponent in opponents:
            if self.__they_will_collide(opponent, center):
                return True
        return False

    def __find_closest_center(self) -> Tuple[Tuple[int, int], Tuple[int, int]]:
        """Finds the coordinates of the closest maze center."""
        closest = inf
        center = (0, 0)
        coords = (0, 0)
        for i, row in enumerate(self.__data.coords_x_y):
            for j, col in enumerate(row):
                x, y = col[1], col[0]
                distance = _pitagoras(self.x, self.y, x, y)
                if distance < closest:
                    closest = distance
                    center = (x, y)
                    coords = (j, i)
        return center, coords

    def __center(self, x: int, y: int) -> None:
        """Sets the movement direction towards the given center."""
        if self.x == x:
            if self.y < y:
                self.__current_dir = Direction.DOWN
            else:
                self.__current_dir = Direction.UP

        else:
            if self.x < x:
                self.__current_dir = Direction.RIGHT
            else:
                self.__current_dir = Direction.LEFT

    def __center_if_possible(self, opponents: List[PacMan]) -> None:
        """
        Moves Pacman towards the closest center
        if no collision is predicted.
        """
        # if self.__will_collide(opponents, center=True):
        #     print("will collide")
        #     return
        if self.__in_the_middle_of_square():
            return
        coords, maze = self.__find_closest_center()
        if not self.__data.maze.can_go(self.__queued_dir, *maze):
            self.__center(*coords)

    def __move_back_if_overlap(self, opponents: List[PacMan]) -> None:
        """
        If two PacMans overlapping because of online latency
        move them back
        """
        if self.__in_the_middle_of_square():
            return
        for o in opponents:
            distance = _pitagoras(self.x, self.y, o.x, o.y)
            if distance < self.__diameter:
                if self.x == o.x and self.x in self.__data.x_axes:
                    if self.y < o.y:
                        self.__move_up()
                        #self.__queued_dir = Direction.UP
                        #self.__current_dir = Direction.DOWN
                    else:
                        self.__move_down()
                        #self.__queued_dir = Direction.DOWN
                        #self.__current_dir = Direction.UP

                elif self.y == o.y and self.y in self.__data.y_axes:
                    if self.x < o.x:
                        self.__move_left()
                        #self.__queued_dir = Direction.LEFT
                        #self.__current_dir = Direction.RIGHT
                    else:
                        self.__move_right()
                        #self.__queued_dir = Direction.RIGHT
                        #self.__current_dir = Direction.LEFT

    def update(self, opponents: List[PacMan]) -> None:
        """Updates Pacman's state."""
        only_opponents = [o for o in opponents if o is not self]
        if self.__can_change():
            self.__change()
        self.__move_mouth()
        self.__queue_the_move()
        self.__reverse_direction_if_opposite()
        if self.__can_move(only_opponents):
            self.__move()
        else:
            self.__center_if_possible(only_opponents)
            self.__move_back_if_overlap(only_opponents)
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

    def __can_move(self, opponents: List[PacMan]) -> bool:
        """Checks whether Pacman can move in the current direction."""
        if self.__will_collide(opponents):
            return False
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
