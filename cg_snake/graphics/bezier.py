"""Bézier curve rasterization algorithms."""
from cg_snake.core.canvas import Canvas
from cg_snake.core.geometry import Color, Point, PointF
from cg_snake.graphics.bresenham import draw_line_bresenham
from cg_snake.graphics.midpoint_circle import draw_filled_circle_midpoint


def compute_quadratic_bezier_point(p0: PointF, p1: PointF, p2: PointF, t: float) -> PointF:
    """
    Computes a point on a quadratic Bézier curve at parameter t in [0, 1].
    B(t) = (1 - t)^2 * P0 + 2(1 - t)t * P1 + t^2 * P2
    """
    u = 1.0 - t
    tt = t * t
    uu = u * u
    x = uu * p0.x + 2 * u * t * p1.x + tt * p2.x
    y = uu * p0.y + 2 * u * t * p1.y + tt * p2.y
    return PointF(x, y)


def draw_quadratic_bezier(
    canvas: Canvas,
    p0: Point,
    p1: Point,
    p2: Point,
    color: Color,
    thickness: int = 1
) -> None:
    """
    Rasterizes a quadratic Bézier curve from p0 to p2 using control point p1.
    Connects evaluated points using Bresenham lines and midpoint circles for thickness
    to avoid pixel gaps.
    Used for smooth turns in the snake body.
    """
    # Estimate curve length to determine step count
    chord1 = ((p1.x - p0.x) ** 2 + (p1.y - p0.y) ** 2) ** 0.5
    chord2 = ((p2.x - p1.x) ** 2 + (p2.y - p1.y) ** 2) ** 0.5
    approx_length = chord1 + chord2
    steps = max(int(approx_length * 2), 12)

    p0_f = PointF(p0.x, p0.y)
    p1_f = PointF(p1.x, p1.y)
    p2_f = PointF(p2.x, p2.y)

    prev_pt = p0
    half_th = thickness // 2

    for i in range(steps + 1):
        t = i / steps
        cur_pt_f = compute_quadratic_bezier_point(p0_f, p1_f, p2_f, t)
        cur_pt = cur_pt_f.to_point()

        if thickness <= 1:
            draw_line_bresenham(canvas, prev_pt, cur_pt, color)
        else:
            # Draw thickness brush along the curve
            draw_filled_circle_midpoint(canvas, cur_pt, half_th, color)
            draw_line_bresenham(canvas, prev_pt, cur_pt, color)

        prev_pt = cur_pt
