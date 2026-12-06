"""Unit tests for Snake game rules and state management."""
import unittest
from cg_snake.core.geometry import Point
from cg_snake.model.direction import Direction
from cg_snake.model.food import Food, BonusFood
from cg_snake.model.game_state import GameState, GameStatus
from cg_snake.model.snake import Snake


class TestGameLogic(unittest.TestCase):

    def test_snake_initialization_and_movement(self):
        segments = [Point(5, 5), Point(4, 5), Point(3, 5)]
        snake = Snake(segments, Direction.RIGHT)
        self.assertEqual(snake.head, Point(5, 5))
        self.assertEqual(len(snake.body), 3)

        new_head = snake.step()
        self.assertEqual(new_head, Point(6, 5))
        self.assertEqual(snake.head, Point(6, 5))
        self.assertEqual(len(snake.body), 3)

    def test_snake_cannot_reverse_directly(self):
        segments = [Point(5, 5), Point(4, 5), Point(3, 5)]
        snake = Snake(segments, Direction.RIGHT)

        # Opposite direction LEFT should be rejected
        snake.set_direction(Direction.LEFT)
        snake.step()
        # Snake continues moving RIGHT
        self.assertEqual(snake.head, Point(6, 5))

        # Perpendicular direction UP should be accepted
        snake.set_direction(Direction.UP)
        snake.step()
        self.assertEqual(snake.head, Point(6, 4))

    def test_snake_growth(self):
        segments = [Point(5, 5), Point(4, 5)]
        snake = Snake(segments, Direction.RIGHT)
        snake.grow(2)

        snake.step()
        self.assertEqual(len(snake.body), 3)
        snake.step()
        self.assertEqual(len(snake.body), 4)
        snake.step()
        self.assertEqual(len(snake.body), 4)  # Growth completed

    def test_snake_corner_detection(self):
        # Create an L-shaped snake: (5, 4) -> (5, 5) -> (4, 5) -> (3, 5)
        # Segment at index 1 is (5, 5), which forms a 90 deg turn
        segments = [Point(5, 4), Point(5, 5), Point(4, 5), Point(3, 5)]
        snake = Snake(segments, Direction.UP)

        corners = snake.get_corner_indices()
        self.assertEqual(corners, [1])

    def test_wall_collision(self):
        state = GameState(grid_width=10, grid_height=10)
        state.status = GameStatus.RUNNING
        # Place snake near right wall: head at (9, 5) moving RIGHT
        state.snake = Snake([Point(9, 5), Point(8, 5)], Direction.RIGHT)

        state.update()
        self.assertEqual(state.status, GameStatus.GAME_OVER)

    def test_self_collision(self):
        state = GameState(grid_width=10, grid_height=10)
        state.status = GameStatus.RUNNING
        # Create snake looped into itself
        # Head at (5, 5) moving UP into (5, 4) where body segment is
        state.snake = Snake([
            Point(5, 5),
            Point(6, 5),
            Point(6, 4),
            Point(5, 4),
            Point(4, 4),
        ], Direction.UP)

        state.update()
        self.assertEqual(state.status, GameStatus.GAME_OVER)

    def test_food_eating_and_score(self):
        state = GameState(grid_width=10, grid_height=10)
        state.status = GameStatus.RUNNING
        state.snake = Snake([Point(5, 5), Point(4, 5)], Direction.RIGHT)
        # Place food right in front of snake
        state.food = Food(Point(6, 5), points=10)

        initial_len = len(state.snake.body)
        state.update()

        self.assertEqual(state.score, 10)
        self.assertEqual(state.foods_eaten, 1)
        # Snake starts growing on next steps
        self.assertNotEqual(state.food.position, Point(6, 5))

    def test_bonus_food_timer_and_expiration(self):
        state = GameState(grid_width=10, grid_height=10)
        state.status = GameStatus.RUNNING
        state.bonus_food = BonusFood(position=Point(2, 2), lifetime_ticks=2)

        state.update()
        self.assertEqual(state.bonus_food.lifetime_ticks, 1)
        state.update()
        self.assertIsNone(state.bonus_food)  # Expired


if __name__ == "__main__":
    unittest.main()
