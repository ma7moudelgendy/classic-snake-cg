"""Digital Differential Analyzer (DDA) line rasterization algorithm."""
from cg_snake.core.canvas import Canvas
from cg_snake.core.geometry import Color, Point


def draw_line_dda(canvas: Canvas, p1: Point, p2: Point, color: Color) -> None:
    """
    Renders a line from p1 to p2 using the DDA algorithm.
    Calculates incremental steps in x and y based on line slope.
    Used for grid lines and the score bar separator.
    """
    dx = p2.x - p1.x
    dy = p2.y - p1.y

    steps = max(abs(dx), abs(dy))
    if steps == 0:
        canvas.set_pixel(p1.x, p1.y, color)
        return

    x_inc = dx / steps
    y_inc = dy / steps

    x = float(p1.x)
    y = float(p1.y)

    for _ in range(steps + 1):
        canvas.set_pixel(round(x), round(y), color)
        x += x_inc
        y += y_inc
