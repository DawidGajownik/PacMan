from typing import List

from pacman.input.direction import Direction


class Maze:
    """Represents the game maze."""

    def __init__(self, content: List[List[int]]) -> None:
        """Initializes the maze with its layout."""
        self.content: List[List[int]] = content
        self.height: int = len(self.content)
        self.width: int = len(self.content[0])

    def can_go(self, dir: Direction, x: int, y: int) -> bool:
        """Checks whether movement in the given direction is possible."""
        if dir == Direction.RIGHT:
            return self.right(x, y)
        elif dir == Direction.LEFT:
            return self.left(x, y)
        elif dir == Direction.UP:
            return self.top(x, y)
        elif dir == Direction.DOWN:
            return self.bottom(x, y)

    def forty_two(self, x: int, y: int) -> bool:
        return self.content[y][x] == 15

    def left(self, x: int, y: int) -> bool:
        """Checks whether the left wall is closed."""
        return bool(self.content[y][x] & 8)

    def bottom(self, x: int, y: int) -> bool:
        """Checks whether the bottom wall is closed."""
        return bool(self.content[y][x] & 4)

    def right(self, x: int, y: int) -> bool:
        """Checks whether the right wall is closed."""
        return bool(self.content[y][x] & 2)

    def top(self, x: int, y: int) -> bool:
        """Checks whether the top wall is closed."""
        return bool(self.content[y][x] & 1)
