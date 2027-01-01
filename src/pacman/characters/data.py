from typing import List

from pacman.game.maze import Maze


class Data:
    """Static data for each character."""

    def __init__(
        self,
        pitch: int,
        coords: List[List[int]],
        maze: Maze,
        block_size: int,
        speed: int = 1
    ):
        """Initialization."""
        self.__block_size = block_size
        self.__coords = coords
        self.__left_row_coords = [row[0] for row in self.__coords]
        self.__right_row_coords = [row[-1] for row in self.__coords]
        self.__pitch = pitch
        self.__width = self.__pitch // 4
        self.__coords_x_y = self.__set_coords_x_y()
        self.__speed = speed
        self.__maze = maze
        self.__x_axes = [x[1] for x in self.__coords_x_y[0]]
        self.__y_axes = [y[0][0] for y in self.__coords_x_y]

    def __set_coords_x_y(self) -> List[List[tuple[int, int]]]:
        """Return coordinates in y/x tuple format."""
        return [
            [
                (col // self.__pitch, (col % self.__pitch) // 4)
                for col in row
            ]
            for row in self.__coords
        ]

    @property
    def x_axes(self) -> List[int]:
        return self.__x_axes

    @property
    def y_axes(self) -> List[int]:
        return self.__y_axes

    @property
    def diameter(self) -> int:
        return self.__block_size

    @property
    def width(self) -> int:
        """Width in pixels"""
        return self.__width

    @property
    def coords(self) -> List[List[int]]:
        """Maze coordinates."""
        return self.__coords

    @property
    def left_row_coords(self) -> List[int]:
        """Left row coordinates."""
        return self.__left_row_coords

    @property
    def right_row_coords(self) -> List[int]:
        """Right row coordinates."""
        return self.__right_row_coords

    @property
    def pitch(self) -> int:
        """Maze pitch."""
        return self.__pitch

    @property
    def coords_x_y(self) -> List[List[tuple[int, int]]]:
        """Coordinates in x-y format."""
        return self.__coords_x_y

    @property
    def speed(self) -> int:
        """Movement speed."""
        return self.__speed

    @property
    def maze(self) -> Maze:
        """Maze instance."""
        return self.__maze
