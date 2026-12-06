"""Food and Bonus Food entities."""
from dataclasses import dataclass
from cg_snake.core.geometry import Point


@dataclass
class Food:
    """Standard food item (e.g. apple / dot)."""
    position: Point
    points: int = 10


@dataclass
class BonusFood:
    """
    Bonus food item (e.g. golden insect / fruit).
    Appears periodically with a countdown timer.
    """
    position: Point
    lifetime_ticks: int = 60
    max_lifetime_ticks: int = 60
    points: int = 50

    def tick(self) -> None:
        """Decrease remaining lifetime by 1 tick."""
        if self.lifetime_ticks > 0:
            self.lifetime_ticks -= 1

    @property
    def is_expired(self) -> bool:
        return self.lifetime_ticks <= 0

    @property
    def life_ratio(self) -> float:
        """Remaining lifetime fraction between 0.0 and 1.0."""
        return max(0.0, self.lifetime_ticks / self.max_lifetime_ticks)
