"""Direction enumeration and vector mappings."""
from enum import Enum, auto
from cg_snake.core.geometry import Point


class Direction(Enum):
    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()

    @property
    def vector(self) -> Point:
        """Returns the grid delta (dx, dy) for this direction."""
        if self == Direction.UP:
            return Point(0, -1)
        elif self == Direction.DOWN:
            return Point(0, 1)
        elif self == Direction.LEFT:
            return Point(-1, 0)
        elif self == Direction.RIGHT:
            return Point(1, 0)
        raise ValueError("Invalid direction")

    def is_opposite(self, other: "Direction") -> bool:
        """Returns True if the direction is directly opposite."""
        opposites = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }
        return opposites.get(self) == other
