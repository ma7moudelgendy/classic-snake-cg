"""Core geometric primitives and data classes."""
from dataclasses import dataclass
from typing import NamedTuple


class Color(NamedTuple):
    """RGB Color representation."""
    r: int
    g: int
    b: int

    @classmethod
    def from_hex(cls, hex_str: str) -> "Color":
        """Create Color from hex string like '#9bbc0f' or '9bbc0f'."""
        hex_str = hex_str.lstrip("#")
        return cls(
            r=int(hex_str[0:2], 16),
            g=int(hex_str[2:4], 16),
            b=int(hex_str[4:6], 16)
        )


@dataclass(frozen=True)
class Point:
    """Integer point in 2D space."""
    x: int
    y: int

    def to_tuple(self) -> tuple[int, int]:
        return (self.x, self.y)

    def __add__(self, other: "Point") -> "Point":
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Point") -> "Point":
        return Point(self.x - other.x, self.y - other.y)


@dataclass(frozen=True)
class PointF:
    """Floating-point 2D coordinate for calculations like Bézier curves."""
    x: float
    y: float

    def to_point(self) -> Point:
        return Point(round(self.x), round(self.y))
