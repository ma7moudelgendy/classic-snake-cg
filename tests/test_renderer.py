"""Unit tests for headless rendering onto FrameBuffer."""
import unittest
from cg_snake.core.canvas import FrameBuffer
from cg_snake.core.geometry import Point
from cg_snake.model.direction import Direction
from cg_snake.model.food import BonusFood
from cg_snake.model.game_state import GameState, GameStatus
from cg_snake.model.snake import Snake
from cg_snake.rendering.game_renderer import GameRenderer
from cg_snake.rendering.theme import NOKIA_THEME


class TestRenderer(unittest.TestCase):

    def test_full_frame_render_headless(self):
        grid_w = 12
        grid_h = 10
        cell_size = 16
        hud_height = 30

        total_w = grid_w * cell_size
        total_h = hud_height + grid_h * cell_size

        canvas = FrameBuffer(total_w, total_h)
        renderer = GameRenderer(cell_size=cell_size, hud_height=hud_height, theme=NOKIA_THEME)

        state = GameState(grid_width=grid_w, grid_height=grid_h)
        # Add turn to trigger Bézier
        state.snake = Snake([
            Point(4, 3),
            Point(4, 4),
            Point(3, 4),
            Point(2, 4)
        ], Direction.UP)
        state.bonus_food = BonusFood(Point(6, 6))

        # Render complete frame
        renderer.render(canvas, state)

        # Check that canvas was modified from default black
        # Background is green
        bg_pixel = canvas.get_pixel(1, 1)
        self.assertEqual(bg_pixel, NOKIA_THEME.bg)

        # Snake head pixel should be snake_head color
        head_center = renderer.grid_to_screen_center(state.snake.head)
        self.assertEqual(canvas.get_pixel(head_center.x, head_center.y), NOKIA_THEME.snake_head)


if __name__ == "__main__":
    unittest.main()
