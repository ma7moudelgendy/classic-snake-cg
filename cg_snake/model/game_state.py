"""Game state and rules orchestration."""
import random
from enum import Enum, auto
from typing import Optional
from cg_snake.core.geometry import Point
from cg_snake.model.direction import Direction
from cg_snake.model.food import BonusFood, Food
from cg_snake.model.snake import Snake


class GameStatus(Enum):
    START = auto()
    RUNNING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


class GameState:
    """
    Manages the pure game state, rules, collisions, scoring, and food spawning.
    Completely decoupled from the presentation and graphics layer.
    """

    def __init__(self, grid_width: int = 24, grid_height: int = 18, rng_seed: Optional[int] = None):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self._rng = random.Random(rng_seed)

        self.score: int = 0
        self.high_score: int = 0
        self.status: GameStatus = GameStatus.START
        self.food: Optional[Food] = None
        self.bonus_food: Optional[BonusFood] = None
        self.foods_eaten: int = 0

        self.snake: Snake = self._create_initial_snake()
        self.spawn_food()

    def _create_initial_snake(self) -> Snake:
        start_x = self.grid_width // 3
        start_y = self.grid_height // 2
        # Snake starts with 4 segments facing RIGHT
        segments = [
            Point(start_x, start_y),
            Point(start_x - 1, start_y),
            Point(start_x - 2, start_y),
            Point(start_x - 3, start_y),
        ]
        return Snake(segments, Direction.RIGHT)

    def reset(self) -> None:
        """Restarts the game."""
        if self.score > self.high_score:
            self.high_score = self.score
        self.score = 0
        self.foods_eaten = 0
        self.bonus_food = None
        self.snake = self._create_initial_snake()
        self.spawn_food()
        self.status = GameStatus.RUNNING

    def toggle_pause(self) -> None:
        """Toggles between RUNNING and PAUSED."""
        if self.status == GameStatus.RUNNING:
            self.status = GameStatus.PAUSED
        elif self.status == GameStatus.PAUSED:
            self.status = GameStatus.RUNNING

    def get_unoccupied_cells(self) -> list[Point]:
        """Finds all grid cells not occupied by the snake or current food."""
        occupied = set(self.snake.body)
        if self.food:
            occupied.add(self.food.position)
        if self.bonus_food:
            occupied.add(self.bonus_food.position)

        available = []
        for y in range(self.grid_height):
            for x in range(self.grid_width):
                pt = Point(x, y)
                if pt not in occupied:
                    available.append(pt)
        return available

    def spawn_food(self) -> None:
        """Places a new regular food item on a random available cell."""
        available = self.get_unoccupied_cells()
        if available:
            pos = self._rng.choice(available)
            self.food = Food(position=pos)
        else:
            self.food = None

    def spawn_bonus_food(self) -> None:
        """Places a bonus food with lifetime on an available cell."""
        available = self.get_unoccupied_cells()
        if available:
            pos = self._rng.choice(available)
            self.bonus_food = BonusFood(position=pos, lifetime_ticks=50, max_lifetime_ticks=50)

    def is_out_of_bounds(self, point: Point) -> bool:
        """Checks if a point touches or exceeds the arena boundary walls."""
        return not (0 <= point.x < self.grid_width and 0 <= point.y < self.grid_height)

    def update(self) -> None:
        """
        Advances the game simulation by one tick.
        Moves snake, checks collisions, handles eating, and updates score.
        """
        if self.status != GameStatus.RUNNING:
            return

        # Advance snake
        new_head = self.snake.step()

        # Wall collision check
        if self.is_out_of_bounds(new_head):
            self.status = GameStatus.GAME_OVER
            if self.score > self.high_score:
                self.high_score = self.score
            return

        # Self collision check
        if self.snake.check_self_collision():
            self.status = GameStatus.GAME_OVER
            if self.score > self.high_score:
                self.high_score = self.score
            return

        # Check eating regular food
        if self.food and new_head == self.food.position:
            self.score += self.food.points
            self.foods_eaten += 1
            self.snake.grow(1)
            self.spawn_food()

            # Every 5 foods eaten, spawn a bonus food if one is not already active
            if self.foods_eaten % 5 == 0 and not self.bonus_food:
                self.spawn_bonus_food()

        # Check eating bonus food
        if self.bonus_food and new_head == self.bonus_food.position:
            # Bonus points scale with remaining lifetime
            extra = int(self.bonus_food.points * self.bonus_food.life_ratio)
            self.score += max(20, extra)
            self.bonus_food = None

        # Tick bonus food lifetime
        if self.bonus_food:
            self.bonus_food.tick()
            if self.bonus_food.is_expired:
                self.bonus_food = None
