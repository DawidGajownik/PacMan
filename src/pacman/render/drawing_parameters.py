from types import SimpleNamespace
from pygame import Surface

from pacman.game.maze import Maze


class DrawingParameters:
    """Drawing parameters class."""
    def __init__(
        self,
        surface: Surface,
        maze: Maze,
        wall_thickness_factor: int = 20
    ):
        """Init"""
        self.__surface: Surface = surface
        self.__maze = maze
        self.__scale: int = 0
        self.__set_scale()
        self.__wall_thickness = self.__scale // wall_thickness_factor
        self.__block_size = self.__scale - self.__wall_thickness * 2
        self.__off_h: int
        self.__off_w: int
        self.__set_centering_offsets()
        self.__surface_width = self.__surface.get_width()
        self.__image_width_bytes = self.__surface.get_width() * 4
        self.__scale_bytes = self.__scale * 4
        self.__wall_bytes = self.__wall_thickness * 4
        self.__pitch = self.__surface.get_pitch()

    @property
    def offset(self) -> SimpleNamespace:
        """Returns vertical and horizontal offsets."""
        return SimpleNamespace(
            horizontal=self.__off_h,
            vertical=self.__off_w
        )

    def __set_scale(self) -> None:
        """Setting scale based on surface and maze sizes"""
        scale_1 = self.__surface.get_width() // self.__maze.width
        scale_2 = self.__surface.get_height() // self.__maze.height
        self.__scale = (scale_1 if scale_1 < scale_2 else scale_2) // 4 * 4

    def __set_centering_offsets(self) -> None:
        """As the name says."""
        self.__off_h = (
            self.__surface.get_width() -
            self.__maze.width *
            self.__scale
        ) * 2
        self.__off_w = (
            self.__surface.get_height() -
            self.__maze.height *
            self.__scale
        ) * self.__surface.get_width() * 2

    @property
    def surface_width(self) -> int:
        """Return surface width."""
        return self.__surface_width

    @property
    def scale(self) -> int:
        """Return scale factor."""
        return self.__scale

    @property
    def wall_thickness(self) -> int:
        """Return wall thickness."""
        return self.__wall_thickness

    @property
    def block_size(self) -> int:
        """Return block size."""
        return self.__block_size

    @property
    def image_width_bytes(self) -> int:
        """Return image width in bytes."""
        return self.__image_width_bytes

    @property
    def scale_bytes(self) -> int:
        """Return scale in bytes."""
        return self.__scale_bytes

    @property
    def wall_bytes(self) -> int:
        """Return wall thickness in bytes."""
        return self.__wall_bytes

    @property
    def pitch(self) -> int:
        """Return pitch."""
        return self.__pitch
