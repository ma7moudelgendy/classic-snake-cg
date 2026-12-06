"""Midpoint circle rasterization algorithm."""
from cg_snake.core.canvas import Canvas
from cg_snake.core.geometry import Color, Point


def draw_circle_midpoint(canvas: Canvas, center: Point, radius: int, color: Color) -> None:
    """
    Renders a circle outline using the Midpoint Circle Algorithm.
    Uses 8-way symmetry with decision parameter p = 1 - radius.
    Used for circular outlines and food indicators.
    """
    if radius < 0:
        return
    if radius == 0:
        canvas.set_pixel(center.x, center.y, color)
        return

    xc, yc = center.x, center.y
    x = 0
    y = radius
    p = 1 - radius

    def _plot_8_symmetric(x_val: int, y_val: int) -> None:
        canvas.set_pixel(xc + x_val, yc + y_val, color)
        canvas.set_pixel(xc - x_val, yc + y_val, color)
        canvas.set_pixel(xc + x_val, yc - y_val, color)
        canvas.set_pixel(xc - x_val, yc - y_val, color)
        canvas.set_pixel(xc + y_val, yc + x_val, color)
        canvas.set_pixel(xc - y_val, yc + x_val, color)
        canvas.set_pixel(xc + y_val, yc - x_val, color)
        canvas.set_pixel(xc - y_val, yc - x_val, color)

    _plot_8_symmetric(x, y)

    while x < y:
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
        _plot_8_symmetric(x, y)


def draw_filled_circle_midpoint(canvas: Canvas, center: Point, radius: int, color: Color) -> None:
    """
    Renders a filled circle using the Midpoint Circle Algorithm.
    Draws horizontal pixel spans across symmetric pairs.
    Used for the food items and snake head.
    """
    if radius < 0:
        return
    if radius == 0:
        canvas.set_pixel(center.x, center.y, color)
        return

    xc, yc = center.x, center.y
    x = 0
    y = radius
    p = 1 - radius

    def _draw_horizontal_span(x_start: int, x_end: int, y_val: int) -> None:
        for px in range(x_start, x_end + 1):
            canvas.set_pixel(px, y_val, color)

    def _fill_spans(x_val: int, y_val: int) -> None:
        _draw_horizontal_span(xc - x_val, xc + x_val, yc + y_val)
        _draw_horizontal_span(xc - x_val, xc + x_val, yc - y_val)
        _draw_horizontal_span(xc - y_val, xc + y_val, yc + x_val)
        _draw_horizontal_span(xc - y_val, xc + y_val, yc - x_val)

    _fill_spans(x, y)

    while x < y:
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
        _fill_spans(x, y)
