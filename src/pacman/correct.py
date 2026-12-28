from typing import List

from .drawing_parameters import DrawingParameters
from .maze import Maze


class Correct:

    @classmethod
    def __get_block_center(
        cls,
        params: DrawingParameters,
        x: int,
        y: int)\
            -> int:
        """Getting pixel place for the center of block"""
        half_tile = params.scale // 2
        return (
            int(params.offset.horizontal) +
            int(params.offset.vertical) +
            cls.y_correction(params, y) +
            half_tile * params.pitch +
            params.scale_bytes * x +
            half_tile * 4
        )

    @classmethod
    def get_corners(
            cls,
            params: DrawingParameters,
            maze: Maze
    ) -> List[List[int]]:
        """Returning center point of each maze block."""
        return [[(
                cls.__get_block_center(params, x, y) - 1
                ) for x in range(maze.width)
        ]for y in range(maze.height)
        ]

    @classmethod
    def block_start(
        cls,
        params: DrawingParameters,
        row: int
    ) -> int:
        """Getting position for beginning of the block"""
        return (
            int(params.offset.horizontal) +
            int(params.offset.vertical) +
            row * params.image_width_bytes
        )

    @classmethod
    def y_correction(cls, params: DrawingParameters, y: int) -> int:
        """
        Returns pixel position when
        the row should start to be painted
        """
        return y * params.surface_width * params.scale_bytes

    @classmethod
    def adjust(
        cls,
        params: DrawingParameters,
        maze: Maze,
        x: int,
        y: int
    ) -> tuple[int, int, int, int, int]:
        """
        Adjusts corrections where the block should be painted
        basing on x, y, and opened/closed walls
        """
        rows = params.scale
        size = params.scale
        top_corr = Correct.y_correction(params, y)
        beg_corr = 0
        end_corr = 0
        if maze.left(x, y):
            beg_corr = params.wall_bytes
            size -= params.wall_thickness
        if maze.right(x, y):
            end_corr = -params.wall_bytes
            size -= params.wall_thickness
        if maze.top(x, y):
            top_corr += params.wall_thickness * params.image_width_bytes
            rows -= params.wall_thickness
        if maze.bottom(x, y):
            rows -= params.wall_thickness
        return rows, size, top_corr, beg_corr, end_corr
