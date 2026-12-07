"""Cubic Hermite curve rasterization algorithm."""
from cg_snake.core.canvas import Canvas
from cg_snake.core.geometry import Color, Point, PointF
from cg_snake.graphics.bresenham import draw_line_bresenham
from cg_snake.graphics.midpoint_circle import draw_filled_circle_midpoint


def compute_cubic_hermite_point(
    p0: PointF,
    p1: PointF,
    r0: PointF,
    r1: PointF,
    t: float,
) -> PointF:
    """
    Evaluates a point on a Cubic Hermite curve at parameter t in [0, 1]:
        P(t) = h00(t)*P0 + h10(t)*R0 + h01(t)*P1 + h11(t)*R1
    where:
        h00(t) =  2t^3 - 3t^2 + 1
        h01(t) = -2t^3 + 3t^2
        h10(t) =   t^3 - 2t^2 + t
        h11(t) =   t^3 -  t^2
    """
    t2 = t * t
    t3 = t2 * t

    h00 = 2.0 * t3 - 3.0 * t2 + 1.0
    h01 = -2.0 * t3 + 3.0 * t2
    h10 = t3 - 2.0 * t2 + t
    h11 = t3 - t2

    x = h00 * p0.x + h01 * p1.x + h10 * r0.x + h11 * r1.x
    y = h00 * p0.y + h01 * p1.y + h10 * r0.y + h11 * r1.y
    return PointF(x, y)


def draw_cubic_hermite(
    canvas: Canvas,
    p0: Point,
    p1: Point,
    r0: PointF,
    r1: PointF,
    color: Color,
    thickness: int = 1,
) -> None:
    """
    Rasterizes a Cubic Hermite curve from p0 to p1 with endpoint tangents r0 and r1.
    Uses Bresenham line segments and Midpoint Circle brushes to render smooth,
    gap-free curves of the requested thickness.
    Used for smooth C1-continuous turns in the snake body.
    """
    chord = ((p1.x - p0.x) ** 2 + (p1.y - p0.y) ** 2) ** 0.5
    tangent_mag = (
        (r0.x ** 2 + r0.y ** 2) ** 0.5 + (r1.x ** 2 + r1.y ** 2) ** 0.5
    ) * 0.5
    steps = max(int((chord + tangent_mag) * 1.5), 16)

    p0_f = PointF(float(p0.x), float(p0.y))
    p1_f = PointF(float(p1.x), float(p1.y))

    prev_pt = p0
    half_th = thickness // 2

    for i in range(steps + 1):
        t = i / steps
        cur_pt = compute_cubic_hermite_point(p0_f, p1_f, r0, r1, t).to_point()

        if thickness <= 1:
            draw_line_bresenham(canvas, prev_pt, cur_pt, color)
        else:
            draw_filled_circle_midpoint(canvas, cur_pt, half_th, color)
            draw_line_bresenham(canvas, prev_pt, cur_pt, color)

        prev_pt = cur_pt
