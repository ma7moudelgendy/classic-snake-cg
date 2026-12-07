"""Game renderer mapping game state to pixel-level computer graphics algorithms."""
import math
from cg_snake.core.canvas import Canvas
from cg_snake.core.geometry import Color, Point, PointF
from cg_snake.graphics.bresenham import (
    draw_filled_rect_bresenham,
    draw_line_bresenham,
    draw_rect_bresenham,
)
from cg_snake.graphics.dda import draw_line_dda
from cg_snake.graphics.hermite import draw_cubic_hermite
from cg_snake.graphics.midpoint_circle import (
    draw_circle_midpoint,
    draw_filled_circle_midpoint,
)
from cg_snake.graphics.midpoint_ellipse import (
    draw_ellipse_midpoint,
    draw_filled_ellipse_midpoint,
)
from cg_snake.graphics.parametric_line import draw_line_parametric
from cg_snake.graphics.polygon_fill import (
    fill_convex_polygon_scanline,
    fill_general_polygon_scanline,
)
from cg_snake.graphics.transformations import (
    apply_transform,
    compose_transforms,
    reflection_matrix,
    rotation_matrix,
    scaling_matrix,
    shearing_matrix,
    transform_polygon,
    translation_matrix,
)
from cg_snake.model.direction import Direction
from cg_snake.model.food import BonusFood, Food
from cg_snake.model.game_state import GameState, GameStatus
from cg_snake.model.snake import Snake
from cg_snake.rendering.font import draw_text_pixel
from cg_snake.rendering.theme import NOKIA_THEME, Theme


def _direction_angle_rad(direction: Direction) -> float:
    """Returns rotation angle in radians (screen Y-down) for a Direction."""
    angles = {
        Direction.RIGHT: 0.0,
        Direction.DOWN: math.pi / 2.0,
        Direction.LEFT: math.pi,
        Direction.UP: -math.pi / 2.0,
    }
    return angles[direction]


def _build_star_vertices(outer_r: float, inner_r: float, points: int = 5) -> list[PointF]:
    """Generates local-space vertices of a concave 5-pointed star centered at (0, 0)."""
    verts: list[PointF] = []
    step = math.pi / points
    for i in range(points * 2):
        r = outer_r if i % 2 == 0 else inner_r
        angle = i * step - math.pi / 2.0
        verts.append(PointF(r * math.cos(angle), r * math.sin(angle)))
    return verts


class GameRenderer:
    """
    Renders the Snake game onto a pixel Canvas using 9 fundamental CG algorithms:
    1. DDA: Grid lines and HUD score bar separator
    2. Bresenham: Arena border and straight snake body segments
    3. Parametric Line: Bonus timer bar and snake's forked tongue
    4. Midpoint Circle: Regular food and snake head
    5. Midpoint Ellipse: Bonus food and directional snake eyes
    6. Cubic Hermite Curve: Smooth C1 turns in the snake body
    7. Convex Polygon Scan-Line Fill: Snake tail tip and food leaf accent
    8. General Scan-Line Polygon Fill (ET/AET): Concave 5-pointed star emblems
    9. 2D Homogeneous Transformations: Translation, Scaling, Rotation, Reflection, Shearing
    """

    def __init__(
        self,
        cell_size: int = 20,
        hud_height: int = 40,
        theme: Theme = NOKIA_THEME,
    ):
        self.cell_size = cell_size
        self.hud_height = hud_height
        self.theme = theme
        self._frame_tick = 0

    def grid_to_screen_center(self, grid_pos: Point) -> Point:
        """Converts grid coordinate to screen pixel center coordinate."""
        cx = grid_pos.x * self.cell_size + self.cell_size // 2
        cy = self.hud_height + grid_pos.y * self.cell_size + self.cell_size // 2
        return Point(cx, cy)

    def render(self, canvas: Canvas, state: GameState) -> None:
        """Main render dispatch."""
        self._frame_tick += 1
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

        for x_col in range(1, grid_w):
            x = x_col * self.cell_size
            draw_line_dda(canvas, Point(x, arena_top), Point(x, arena_bottom), self.theme.grid)

        for y_row in range(1, grid_h):
            y = arena_top + y_row * self.cell_size
            draw_line_dda(canvas, Point(0, y), Point(arena_right, y), self.theme.grid)

    def draw_hud(self, canvas: Canvas, state: GameState) -> None:
        """
        Draws the score bar, HUD text, and concave star emblem.
        Uses DDA for the horizontal separator, General Scan-Line Fill for the star,
        and Parametric Line for the bonus countdown bar.
        """
        separator_y = self.hud_height - 2
        total_w = state.grid_width * self.cell_size
        draw_line_dda(canvas, Point(0, separator_y), Point(total_w, separator_y), self.theme.hud_separator)

        score_str = f"SCORE:{state.score:04d}"
        draw_text_pixel(canvas, score_str, 8, 12, self.theme.hud_text, scale=2)

        hi_score_str = f"HI:{state.high_score:04d}"
        draw_text_pixel(canvas, hi_score_str, total_w - 140, 12, self.theme.hud_text, scale=2)

        # Concave 5-pointed star emblem in HUD (General Scan-Line Fill + 2D Rotation/Translation)
        star_local = _build_star_vertices(outer_r=8.0, inner_r=3.5)
        star_xform = compose_transforms(
            rotation_matrix(self._frame_tick * 0.03),
            translation_matrix(total_w // 2, self.hud_height // 2 - 4),
        )
        star_screen = transform_polygon(star_xform, star_local)
        fill_general_polygon_scanline(canvas, star_screen, self.theme.bonus_rim)

        # Bonus food timer bar drawn with Parametric Line Algorithm
        if state.bonus_food:
            bar_w = int(60 * state.bonus_food.life_ratio)
            bar_start = Point(total_w // 2 - 30, separator_y - 4)
            bar_end = Point(total_w // 2 - 30 + bar_w, separator_y - 4)
            draw_line_parametric(canvas, bar_start, bar_end, self.theme.bonus_rim)

    # 2. BRESENHAM ALGORITHM USAGE
    def draw_arena_border_bresenham(self, canvas: Canvas, grid_w: int, grid_h: int) -> None:
        """Draws outer bounding box of arena using Bresenham rectangle outline."""
        top_left = Point(0, self.hud_height)
        bottom_right = Point(
            grid_w * self.cell_size - 1,
            self.hud_height + grid_h * self.cell_size - 1,
        )
        draw_rect_bresenham(canvas, top_left, bottom_right, self.theme.border)

    def draw_snake(self, canvas: Canvas, snake: Snake) -> None:
        """
        Draws the snake body, turns, tail, head, eyes, and tongue:
        - Straight body sections with Bresenham
        - Tail tip with Convex Polygon Scan-Line Fill + 2D Transformations
        - Turns with Cubic Hermite curves
        - Head with Midpoint Circle
        - Eyes with Midpoint Ellipse
        - Forked tongue with Parametric Line + 2D Reflection/Rotation/Translation
        """
        body = snake.body
        if not body:
            return

        corner_indices = set(snake.get_corner_indices())
        body_thickness = self.cell_size - 4
        half_thick = body_thickness // 2
        tail_idx = len(body) - 1

        # 1. Draw straight interior segments with Bresenham filled rects
        for i, segment in enumerate(body[1:], start=1):
            if i in corner_indices or (i == tail_idx and len(body) > 1):
                continue
            center = self.grid_to_screen_center(segment)
            top_left = Point(center.x - half_thick, center.y - half_thick)
            bottom_right = Point(center.x + half_thick, center.y + half_thick)
            draw_filled_rect_bresenham(canvas, top_left, bottom_right, self.theme.snake_body)

        # 2. Connect consecutive non-corner segments with Bresenham lines
        for i in range(len(body) - 1):
            if i in corner_indices or (i + 1) in corner_indices:
                continue
            c1 = self.grid_to_screen_center(body[i])
            c2 = self.grid_to_screen_center(body[i + 1])
            for offset in range(-half_thick, half_thick + 1):
                if c1.x == c2.x:
                    draw_line_bresenham(
                        canvas,
                        Point(c1.x + offset, c1.y),
                        Point(c2.x + offset, c2.y),
                        self.theme.snake_body,
                    )
                else:
                    draw_line_bresenham(
                        canvas,
                        Point(c1.x, c1.y + offset),
                        Point(c2.x, c2.y + offset),
                        self.theme.snake_body,
                    )

        # 3. Draw smooth turns using Cubic Hermite Curves
        for idx in corner_indices:
            self.draw_turn_hermite(canvas, body, idx, body_thickness)

        # 4. Draw tapered tail tip using Convex Polygon Scan-Line Fill + 2D Transforms
        if len(body) >= 2:
            self.draw_snake_tail_convex(canvas, body[-2], body[-1], half_thick)

        # 5. Draw head with Midpoint Circle & eyes with Midpoint Ellipse
        self.draw_snake_head_midpoint_circle(canvas, snake)
        self.draw_snake_eyes_midpoint_ellipse(canvas, snake)

        # 6. Draw forked tongue using Parametric Line + 2D Reflection/Rotation/Translation
        self.draw_snake_tongue_parametric(canvas, snake)

    # 3. CUBIC HERMITE CURVES FOR SMOOTH TURNS
    def draw_turn_hermite(
        self,
        canvas: Canvas,
        body: list[Point],
        corner_idx: int,
        thickness: int,
    ) -> None:
        """
        Renders a smooth C1 Cubic Hermite curve at corner vertex body[corner_idx].
        Endpoints P0, P1 are the incoming and outgoing arm midpoints;
        tangents R0, R1 align with the incoming and outgoing body directions.
        """
        p_prev = self.grid_to_screen_center(body[corner_idx - 1])
        p_curr = self.grid_to_screen_center(body[corner_idx])
        p_next = self.grid_to_screen_center(body[corner_idx + 1])

        p0 = Point((p_prev.x + p_curr.x) // 2, (p_prev.y + p_curr.y) // 2)
        p1 = Point((p_curr.x + p_next.x) // 2, (p_curr.y + p_next.y) // 2)

        r0 = PointF((p_curr.x - p_prev.x) * 0.9, (p_curr.y - p_prev.y) * 0.9)
        r1 = PointF((p_next.x - p_curr.x) * 0.9, (p_next.y - p_curr.y) * 0.9)

        draw_cubic_hermite(
            canvas=canvas,
            p0=p0,
            p1=p1,
            r0=r0,
            r1=r1,
            color=self.theme.turn_curve,
            thickness=thickness,
        )

    # 4. CONVEX POLYGON SCAN-LINE FILL + 2D TRANSFORMATIONS
    def draw_snake_tail_convex(
        self,
        canvas: Canvas,
        prev_seg: Point,
        tail_seg: Point,
        half_thick: int,
    ) -> None:
        """Draws a tapered convex tail polygon rotated toward the previous segment."""
        c_prev = self.grid_to_screen_center(prev_seg)
        c_tail = self.grid_to_screen_center(tail_seg)
        angle = math.atan2(c_prev.y - c_tail.y, c_prev.x - c_tail.x)

        # Local-space convex diamond/arrowhead pointing along +X
        h = float(half_thick)
        local_tail = [
            PointF(h, -h),
            PointF(h, h),
            PointF(-h, 0.0),
        ]
        xform = compose_transforms(
            rotation_matrix(angle),
            translation_matrix(c_tail.x, c_tail.y),
        )
        screen_tail = transform_polygon(xform, local_tail)
        fill_convex_polygon_scanline(canvas, screen_tail, self.theme.snake_body)

    # 5. PARAMETRIC LINE + 2D REFLECTION / ROTATION / TRANSLATION
    def draw_snake_tongue_parametric(self, canvas: Canvas, snake: Snake) -> None:
        """Draws a forked tongue from the snake head using Parametric Lines and 2D transforms."""
        if (self._frame_tick // 12) % 2 == 1:
            return  # Subtle flick animation

        center = self.grid_to_screen_center(snake.head)
        angle = _direction_angle_rad(snake.direction)
        base_r = float(self.cell_size // 2 - 2)

        # Local tongue stem and upper fork (pointing +X)
        stem_start = PointF(base_r, 0.0)
        stem_fork = PointF(base_r + 4.0, 0.0)
        upper_tip = PointF(base_r + 7.0, -3.0)
        # Reflect upper tip across local X-axis to obtain symmetric lower fork
        lower_tip = apply_transform(reflection_matrix("x"), upper_tip)

        xform = compose_transforms(
            rotation_matrix(angle),
            translation_matrix(center.x, center.y),
        )
        p_start = apply_transform(xform, stem_start).to_point()
        p_fork = apply_transform(xform, stem_fork).to_point()
        p_up = apply_transform(xform, upper_tip).to_point()
        p_low = apply_transform(xform, lower_tip).to_point()

        draw_line_parametric(canvas, p_start, p_fork, self.theme.food)
        draw_line_parametric(canvas, p_fork, p_up, self.theme.food)
        draw_line_parametric(canvas, p_fork, p_low, self.theme.food)

    # 6. MIDPOINT CIRCLE + SHEARED CONVEX LEAF
    def draw_food_midpoint_circle(self, canvas: Canvas, food: Food) -> None:
        """Renders standard food with Midpoint Circle and a sheared convex leaf."""
        center = self.grid_to_screen_center(food.position)
        radius = self.cell_size // 2 - 3
        draw_filled_circle_midpoint(canvas, center, radius, self.theme.food)
        draw_circle_midpoint(canvas, center, radius, self.theme.food_highlight)

        # Small convex diamond leaf sheared + translated to top of apple
        local_leaf = [
            PointF(0.0, -3.0),
            PointF(3.0, 0.0),
            PointF(0.0, 3.0),
            PointF(-3.0, 0.0),
        ]
        leaf_xform = compose_transforms(
            shearing_matrix(shx=0.35, shy=0.0),
            translation_matrix(center.x + 2, center.y - radius - 1),
        )
        screen_leaf = transform_polygon(leaf_xform, local_leaf)
        fill_convex_polygon_scanline(canvas, screen_leaf, self.theme.food_highlight)

    def draw_snake_head_midpoint_circle(self, canvas: Canvas, snake: Snake) -> None:
        """Renders snake head using Midpoint Circle algorithm."""
        center = self.grid_to_screen_center(snake.head)
        radius = self.cell_size // 2 - 2
        draw_filled_circle_midpoint(canvas, center, radius, self.theme.snake_head)

    # 7. MIDPOINT ELLIPSE + GENERAL SCAN-LINE STAR (SCALING & ROTATION)
    def draw_bonus_food_midpoint_ellipse(self, canvas: Canvas, bonus_food: BonusFood) -> None:
        """
        Renders bonus food using Midpoint Ellipse and overlays a rotating,
        pulsing concave star filled with General Scan-Line Polygon Fill.
        """
        center = self.grid_to_screen_center(bonus_food.position)
        rx = self.cell_size // 2 - 2
        ry = self.cell_size // 3
        draw_filled_ellipse_midpoint(canvas, center, rx, ry, self.theme.bonus_food)
        draw_ellipse_midpoint(canvas, center, rx, ry, self.theme.bonus_rim)

        # Pulsing + rotating 5-pointed star inside bonus food
        pulse = 0.85 + 0.15 * math.sin(self._frame_tick * 0.2)
        star_local = _build_star_vertices(outer_r=float(ry), inner_r=float(ry) * 0.45)
        star_xform = compose_transforms(
            scaling_matrix(pulse, pulse),
            rotation_matrix(self._frame_tick * 0.08),
            translation_matrix(center.x, center.y),
        )
        star_screen = transform_polygon(star_xform, star_local)
        fill_general_polygon_scanline(canvas, star_screen, self.theme.bonus_rim)

    def draw_snake_eyes_midpoint_ellipse(self, canvas: Canvas, snake: Snake) -> None:
        """Renders two directional snake eyes using Midpoint Ellipse algorithm."""
        center = self.grid_to_screen_center(snake.head)
        direction = snake.direction
        offset = self.cell_size // 5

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

        draw_filled_ellipse_midpoint(canvas, eye1, rx, ry, self.theme.snake_eye)
        draw_filled_ellipse_midpoint(canvas, eye2, rx, ry, self.theme.snake_eye)

        canvas.set_pixel(eye1.x, eye1.y, self.theme.snake_pupil)
        canvas.set_pixel(eye2.x, eye2.y, self.theme.snake_pupil)

    def draw_overlays(self, canvas: Canvas, state: GameState) -> None:
        """Draws start, pause, or game over banner messages pixel by pixel."""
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
