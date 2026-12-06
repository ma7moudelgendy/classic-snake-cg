"""Game renderer mapping game state to pixel-level computer graphics algorithms."""
from cg_snake.core.canvas import Canvas
from cg_snake.core.geometry import Color, Point
from cg_snake.graphics.bezier import draw_quadratic_bezier
from cg_snake.graphics.bresenham import (
    draw_filled_rect_bresenham,
    draw_line_bresenham,
    draw_rect_bresenham,
)
from cg_snake.graphics.dda import draw_line_dda
from cg_snake.graphics.midpoint_circle import (
    draw_circle_midpoint,
    draw_filled_circle_midpoint,
)
from cg_snake.graphics.midpoint_ellipse import (
    draw_ellipse_midpoint,
    draw_filled_ellipse_midpoint,
)
from cg_snake.model.direction import Direction
from cg_snake.model.food import BonusFood, Food
from cg_snake.model.game_state import GameState, GameStatus
from cg_snake.model.snake import Snake
from cg_snake.rendering.font import draw_text_pixel
from cg_snake.rendering.theme import NOKIA_THEME, Theme


class GameRenderer:
    """
    Renders the Snake game onto a pixel Canvas using fundamental CG algorithms:
    - DDA: Grid lines and Score bar separator
    - Bresenham: Arena border and Snake body segments
    - Midpoint Circle: Regular food and Snake head
    - Midpoint Ellipse: Bonus food and Snake eyes
    - Quadratic Bézier: Smooth rounded turns in the snake body
    """

    def __init__(
        self,
        cell_size: int = 20,
        hud_height: int = 40,
        theme: Theme = NOKIA_THEME
    ):
        self.cell_size = cell_size
        self.hud_height = hud_height
        self.theme = theme

    def grid_to_screen_center(self, grid_pos: Point) -> Point:
        """Converts grid coordinate to screen pixel center coordinate."""
        cx = grid_pos.x * self.cell_size + self.cell_size // 2
        cy = self.hud_height + grid_pos.y * self.cell_size + self.cell_size // 2
        return Point(cx, cy)

    def grid_to_screen_rect(self, grid_pos: Point) -> tuple[Point, Point]:
        """Converts grid coordinate to top-left and bottom-right pixel coordinates."""
        x1 = grid_pos.x * self.cell_size
        y1 = self.hud_height + grid_pos.y * self.cell_size
        x2 = x1 + self.cell_size - 1
        y2 = y1 + self.cell_size - 1
        return Point(x1, y1), Point(x2, y2)

    def render(self, canvas: Canvas, state: GameState) -> None:
        """Main render dispatch."""
        canvas.clear(self.theme.bg)

        self.draw_grid_dda(canvas, state.grid_width, state.grid_height)
        self.draw_arena_border_bresenham(canvas, state.grid_width, state.grid_height)
        self.draw_hud(canvas, state)

        if state.food:
            self.draw_food_midpoint_circle(canvas, state.food)

        if state.bonus_food:
            self.draw_bonus_food_midpoint_ellipse(canvas, state.bonus_food)

        self.draw_snake(canvas, state.snake)
        self.draw_overlays(canvas, state)

    # 1. DDA ALGORITHM USAGE
    def draw_grid_dda(self, canvas: Canvas, grid_w: int, grid_h: int) -> None:
        """Draws arena grid lines using DDA line algorithm."""
        arena_top = self.hud_height
        arena_bottom = self.hud_height + grid_h * self.cell_size
        arena_right = grid_w * self.cell_size

        # Vertical grid lines
        for x_col in range(1, grid_w):
            x = x_col * self.cell_size
            draw_line_dda(
                canvas,
                Point(x, arena_top),
                Point(x, arena_bottom),
                self.theme.grid
            )

        # Horizontal grid lines
        for y_row in range(1, grid_h):
            y = arena_top + y_row * self.cell_size
            draw_line_dda(
                canvas,
                Point(0, y),
                Point(arena_right, y),
                self.theme.grid
            )

    def draw_hud(self, canvas: Canvas, state: GameState) -> None:
        """
        Draws the score bar and HUD text.
        Uses DDA to draw the horizontal separator line between HUD and arena.
        """
        # Score bar separator using DDA
        separator_y = self.hud_height - 2
        total_w = state.grid_width * self.cell_size
        draw_line_dda(
            canvas,
            Point(0, separator_y),
            Point(total_w, separator_y),
            self.theme.hud_separator
        )

        # Text rendering with pixel font
        score_str = f"SCORE:{state.score:04d}"
        draw_text_pixel(canvas, score_str, 8, 12, self.theme.hud_text, scale=2)

        hi_score_str = f"HI:{state.high_score:04d}"
        draw_text_pixel(canvas, hi_score_str, total_w - 140, 12, self.theme.hud_text, scale=2)

        # Draw bonus food timer bar if active
        if state.bonus_food:
            bar_w = int(60 * state.bonus_food.life_ratio)
            draw_line_dda(
                canvas,
                Point(total_w // 2 - 30, separator_y - 4),
                Point(total_w // 2 - 30 + bar_w, separator_y - 4),
                self.theme.bonus_rim
            )

    # 2. BRESENHAM ALGORITHM USAGE
    def draw_arena_border_bresenham(self, canvas: Canvas, grid_w: int, grid_h: int) -> None:
        """Draws outer bounding box of arena using Bresenham rectangle outline."""
        top_left = Point(0, self.hud_height)
        bottom_right = Point(
            grid_w * self.cell_size - 1,
            self.hud_height + grid_h * self.cell_size - 1
        )
        draw_rect_bresenham(canvas, top_left, bottom_right, self.theme.border)

    def draw_snake(self, canvas: Canvas, snake: Snake) -> None:
        """
        Draws the snake body and head:
        - Straight body sections with Bresenham
        - Turns with Bézier curves
        - Head with Midpoint circle
        - Eyes with Midpoint ellipse
        """
        body = snake.body
        if not body:
            return

        corner_indices = set(snake.get_corner_indices())
        body_thickness = self.cell_size - 4
        half_thick = body_thickness // 2

        # 1. Draw straight segments with Bresenham filled rects/lines
        for i, segment in enumerate(body[1:], start=1):
            if i in corner_indices:
                continue  # Corners are rendered smoothly with Bézier curves below
            center = self.grid_to_screen_center(segment)
            top_left = Point(center.x - half_thick, center.y - half_thick)
            bottom_right = Point(center.x + half_thick, center.y + half_thick)
            draw_filled_rect_bresenham(canvas, top_left, bottom_right, self.theme.snake_body)

        # 2. Connect consecutive non-corner segments with Bresenham lines to remove gaps
        for i in range(len(body) - 1):
            if i in corner_indices or (i + 1) in corner_indices:
                continue
            c1 = self.grid_to_screen_center(body[i])
            c2 = self.grid_to_screen_center(body[i + 1])
            # Draw line with thickness
            for offset in range(-half_thick, half_thick + 1):
                if c1.x == c2.x:
                    draw_line_bresenham(
                        canvas,
                        Point(c1.x + offset, c1.y),
                        Point(c2.x + offset, c2.y),
                        self.theme.snake_body
                    )
                else:
                    draw_line_bresenham(
                        canvas,
                        Point(c1.x, c1.y + offset),
                        Point(c2.x, c2.y + offset),
                        self.theme.snake_body
                    )

        # 3. Draw smooth turns using Quadratic Bézier curves!
        for idx in corner_indices:
            self.draw_turn_bezier(canvas, body, idx, body_thickness)

        # 4. Draw head with Midpoint circle
        self.draw_snake_head_midpoint_circle(canvas, snake)

        # 5. Draw eyes with Midpoint ellipse
        self.draw_snake_eyes_midpoint_ellipse(canvas, snake)

    # 3. BÉZIER CURVES FOR SMOOTH TURNS
    def draw_turn_bezier(
        self,
        canvas: Canvas,
        body: list[Point],
        corner_idx: int,
        thickness: int
    ) -> None:
        """
        Renders a smooth Bézier turn curve at corner vertex body[corner_idx].
        Control points:
        - P0: center of incoming arm (midpoint between prev and corner)
        - P1: corner center
        - P2: center of outgoing arm (midpoint between corner and next)
        """
        p_prev = self.grid_to_screen_center(body[corner_idx - 1])
        p_curr = self.grid_to_screen_center(body[corner_idx])
        p_next = self.grid_to_screen_center(body[corner_idx + 1])

        # Arm midpoints
        p0 = Point((p_prev.x + p_curr.x) // 2, (p_prev.y + p_curr.y) // 2)
        p1 = p_curr
        p2 = Point((p_curr.x + p_next.x) // 2, (p_curr.y + p_next.y) // 2)

        draw_quadratic_bezier(canvas=canvas, p0=p0, p1=p1, p2=p2, color=self.theme.turn_curve, thickness=thickness)

    # 4. MIDPOINT CIRCLE ALGORITHM USAGE
    def draw_food_midpoint_circle(self, canvas: Canvas, food: Food) -> None:
        """Renders standard food using Midpoint Circle algorithm."""
        center = self.grid_to_screen_center(food.position)
        radius = self.cell_size // 2 - 3
        draw_filled_circle_midpoint(canvas, center, radius, self.theme.food)
        draw_circle_midpoint(canvas, center, radius, self.theme.food_highlight)

    def draw_snake_head_midpoint_circle(self, canvas: Canvas, snake: Snake) -> None:
        """Renders snake head using Midpoint Circle algorithm."""
        center = self.grid_to_screen_center(snake.head)
        radius = self.cell_size // 2 - 2
        draw_filled_circle_midpoint(canvas, center, radius, self.theme.snake_head)

    # 5. MIDPOINT ELLIPSE ALGORITHM USAGE
    def draw_bonus_food_midpoint_ellipse(self, canvas: Canvas, bonus_food: BonusFood) -> None:
        """
        Renders bonus food using Midpoint Ellipse algorithm.
        Semi-major rx and semi-minor ry form an oval fruit/insect shape.
        """
        center = self.grid_to_screen_center(bonus_food.position)
        rx = self.cell_size // 2 - 2
        ry = self.cell_size // 3
        draw_filled_ellipse_midpoint(canvas, center, rx, ry, self.theme.bonus_food)
        draw_ellipse_midpoint(canvas, center, rx, ry, self.theme.bonus_rim)

    def draw_snake_eyes_midpoint_ellipse(self, canvas: Canvas, snake: Snake) -> None:
        """
        Renders two directional snake eyes using Midpoint Ellipse algorithm.
        Eyes are oriented according to snake's heading direction.
        """
        center = self.grid_to_screen_center(snake.head)
        direction = snake.direction
        offset = self.cell_size // 5

        # Compute left and right eye centers relative to heading direction
        if direction == Direction.UP:
            eye1 = Point(center.x - offset, center.y - offset)
            eye2 = Point(center.x + offset, center.y - offset)
            rx, ry = 2, 4
        elif direction == Direction.DOWN:
            eye1 = Point(center.x - offset, center.y + offset)
            eye2 = Point(center.x + offset, center.y + offset)
            rx, ry = 2, 4
        elif direction == Direction.LEFT:
            eye1 = Point(center.x - offset, center.y - offset)
            eye2 = Point(center.x - offset, center.y + offset)
            rx, ry = 4, 2
        else:  # RIGHT
            eye1 = Point(center.x + offset, center.y - offset)
            eye2 = Point(center.x + offset, center.y + offset)
            rx, ry = 4, 2

        # Draw whites with Midpoint Ellipse
        draw_filled_ellipse_midpoint(canvas, eye1, rx, ry, self.theme.snake_eye)
        draw_filled_ellipse_midpoint(canvas, eye2, rx, ry, self.theme.snake_eye)

        # Draw pupils with small 1px dot
        canvas.set_pixel(eye1.x, eye1.y, self.theme.snake_pupil)
        canvas.set_pixel(eye2.x, eye2.y, self.theme.snake_pupil)

    def draw_overlays(self, canvas: Canvas, state: GameState) -> None:
        """Draws pause or game over banner messages pixel by pixel."""
        total_w = state.grid_width * self.cell_size
        center_y = self.hud_height + (state.grid_height * self.cell_size) // 2

        if state.status == GameStatus.START:
            msg = "PRESS SPACE TO START"
            x = (total_w - len(msg) * 12) // 2
            draw_text_pixel(canvas, msg, max(10, x), center_y - 10, self.theme.hud_text, scale=2)

        elif state.status == GameStatus.PAUSED:
            msg = "PAUSED"
            x = (total_w - len(msg) * 18) // 2
            draw_text_pixel(canvas, msg, max(10, x), center_y - 15, self.theme.hud_text, scale=3)

        elif state.status == GameStatus.GAME_OVER:
            msg1 = "GAME OVER"
            msg2 = "PRESS SPACE TO RETRY"
            x1 = (total_w - len(msg1) * 18) // 2
            x2 = (total_w - len(msg2) * 12) // 2
            draw_text_pixel(canvas, msg1, max(10, x1), center_y - 25, self.theme.hud_text, scale=3)
            draw_text_pixel(canvas, msg2, max(10, x2), center_y + 10, self.theme.hud_text, scale=2)
