"""Snake entity representing body segments and movement mechanics."""
from collections import deque
from typing import Optional
from cg_snake.core.geometry import Point
from cg_snake.model.direction import Direction


class Snake:
    """Snake entity maintaining grid positions, direction, and growth state."""

    def __init__(self, initial_segments: list[Point], initial_direction: Direction = Direction.RIGHT):
        if not initial_segments:
            raise ValueError("Snake must have at least one segment")
        self._body: deque[Point] = deque(initial_segments)
        self._direction: Direction = initial_direction
        self._pending_direction: Direction = initial_direction
        self._grow_pending: int = 0

    @property
    def head(self) -> Point:
        return self._body[0]

    @property
    def body(self) -> list[Point]:
        return list(self._body)

    @property
    def direction(self) -> Direction:
        return self._direction

    def set_direction(self, new_dir: Direction) -> None:
        """Buffers a direction change if not directly opposite to current direction."""
        if not self._direction.is_opposite(new_dir):
            self._pending_direction = new_dir

    def grow(self, amount: int = 1) -> None:
        """Instructs the snake to grow on future movement ticks."""
        self._grow_pending += amount

    def step(self) -> Point:
        """
        Advances the snake one grid step forward.
        Returns the new head position.
        """
        self._direction = self._pending_direction
        delta = self._direction.vector
        new_head = self.head + delta
        self._body.appendleft(new_head)

        if self._grow_pending > 0:
            self._grow_pending -= 1
        else:
            self._body.pop()

        return new_head

    def contains(self, point: Point) -> bool:
        """Checks if a point overlaps any snake body segment."""
        return point in self._body

    def check_self_collision(self) -> bool:
        """Checks if the head collided with any other body segment."""
        body_list = list(self._body)
        head = body_list[0]
        return head in body_list[1:]

    def get_corner_indices(self) -> list[int]:
        """
        Returns indices i of body segments where the snake makes a 90-degree turn:
        i.e., segment i-1, segment i, and segment i+1 change orientation.
        Used by the renderer to render smooth Bézier curves at turns.
        """
        corners = []
        body_list = list(self._body)
        n = len(body_list)
        if n < 3:
            return corners

        for i in range(1, n - 1):
            prev_seg = body_list[i - 1]
            curr_seg = body_list[i]
            next_seg = body_list[i + 1]

            d1 = Point(curr_seg.x - prev_seg.x, curr_seg.y - prev_seg.y)
            d2 = Point(next_seg.x - curr_seg.x, next_seg.y - curr_seg.y)

            # A turn occurs if the incoming vector d1 is not equal to outgoing vector d2
            if (d1.x != d2.x or d1.y != d2.y) and (d1.x * d2.x + d1.y * d2.y == 0):
                corners.append(i)

        return corners
