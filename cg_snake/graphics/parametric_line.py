"""Parametric line rasterization algorithm."""
from cg_snake.core.canvas import Canvas
from cg_snake.core.geometry import Color, Point


def compute_parametric_line_point(p0: Point, p1: Point, t: float) -> Point:
    """
    Evaluates a point along the parametric line P(t) = P0 + t * (P1 - P0)
    for parameter t in [0, 1].
    """
    x = p0.x + t * (p1.x - p0.x)
    y = p0.y + t * (p1.y - p0.y)
    return Point(round(x), round(y))


def draw_line_parametric(canvas: Canvas, p0: Point, p1: Point, color: Color) -> None:
    """
    Renders a line from p0 to p1 using the Parametric Line equation:
        x(t) = x0 + t * (x1 - x0)
        y(t) = y0 + t * (y1 - y0),  t in [0, 1]
    Steps t uniformly based on the dominant axis length so no pixel gaps occur.
    """
    dx = p1.x - p0.x
    dy = p1.y - p0.y
    steps = max(abs(dx), abs(dy))

    if steps == 0:
        canvas.set_pixel(p0.x, p0.y, color)
        return

    for i in range(steps + 1):
        t = i / steps
        pt = compute_parametric_line_point(p0, p1, t)
        canvas.set_pixel(pt.x, pt.y, color)
