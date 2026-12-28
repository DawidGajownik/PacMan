from typing import List

from .direction import Direction


class Maze:
    """Maze class"""
    def __init__(self, content: List[List[int]]) -> None:
        """Init"""
        self.content: List[List[int]] = content
        self.height: int = len(self.content)
        self.width: int = len(self.content[0])

    def can_go(self, dir: Direction, x: int, y: int) -> bool:
        """Is the wall closed or not."""
        if dir == Direction.RIGHT:
            return self.right(x, y)
        elif dir == Direction.LEFT:
            return self.left(x, y)
        elif dir == Direction.UP:
            return self.top(x, y)
        elif dir == Direction.DOWN:
            return self.bottom(x, y)

    def left(self, x: int, y: int) -> bool:
        """Is left wall closed?"""
        return bool(self.content[y][x] & 8)

    def bottom(self, x: int, y: int) -> bool:
        """Is bottom wall closed?"""
        return bool(self.content[y][x] & 4)

    def right(self, x: int, y: int) -> bool:
        """Is right wall closed?"""
        return bool(self.content[y][x] & 2)

    def top(self, x: int, y: int) -> bool:
        """Is top wall closed?"""
        return bool(self.content[y][x] & 1)
