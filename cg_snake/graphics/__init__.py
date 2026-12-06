"""Graphics algorithms package."""
from cg_snake.graphics.dda import draw_line_dda
from cg_snake.graphics.bresenham import (
    draw_line_bresenham,
    draw_rect_bresenham,
    draw_filled_rect_bresenham,
)
from cg_snake.graphics.midpoint_circle import (
    draw_circle_midpoint,
    draw_filled_circle_midpoint,
)
from cg_snake.graphics.midpoint_ellipse import (
    draw_ellipse_midpoint,
    draw_filled_ellipse_midpoint,
)
from cg_snake.graphics.bezier import draw_quadratic_bezier

__all__ = [
    "draw_line_dda",
    "draw_line_bresenham",
    "draw_rect_bresenham",
    "draw_filled_rect_bresenham",
    "draw_circle_midpoint",
    "draw_filled_circle_midpoint",
    "draw_ellipse_midpoint",
    "draw_filled_ellipse_midpoint",
    "draw_quadratic_bezier",
]
