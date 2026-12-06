"""Midpoint ellipse rasterization algorithm."""
from cg_snake.core.canvas import Canvas
from cg_snake.core.geometry import Color, Point


def draw_ellipse_midpoint(canvas: Canvas, center: Point, rx: int, ry: int, color: Color) -> None:
    """
    Renders an ellipse outline using the Midpoint Ellipse Algorithm.
    Splits computation into Region 1 (slope > -1) and Region 2 (slope <= -1)
    with 4-way symmetry.
    Used for bonus food and snake eyes.
    """
    if rx <= 0 or ry <= 0:
        if rx == 0 and ry == 0:
            canvas.set_pixel(center.x, center.y, color)
        return

    xc, yc = center.x, center.y
    x = 0
    y = ry

    rx_sq = rx * rx
    ry_sq = ry * ry
    two_rx_sq = 2 * rx_sq
    two_ry_sq = 2 * ry_sq

    # Region 1
    p1 = ry_sq - (rx_sq * ry) + (0.25 * rx_sq)
    dx = two_ry_sq * x
    dy = two_rx_sq * y

    def _plot_4_symmetric(x_val: int, y_val: int) -> None:
        canvas.set_pixel(xc + x_val, yc + y_val, color)
        canvas.set_pixel(xc - x_val, yc + y_val, color)
        canvas.set_pixel(xc + x_val, yc - y_val, color)
        canvas.set_pixel(xc - x_val, yc - y_val, color)

    while dx < dy:
        _plot_4_symmetric(x, y)
        x += 1
        dx += two_ry_sq
        if p1 < 0:
            p1 += dx + ry_sq
        else:
            y -= 1
            dy -= two_rx_sq
            p1 += dx - dy + ry_sq

    # Region 2
    p2 = (
        ry_sq * (x + 0.5) * (x + 0.5)
        + rx_sq * (y - 1) * (y - 1)
        - rx_sq * ry_sq
    )
    while y >= 0:
        _plot_4_symmetric(x, y)
        y -= 1
        dy -= two_rx_sq
        if p2 > 0:
            p2 += rx_sq - dy
        else:
            x += 1
            dx += two_ry_sq
            p2 += rx_sq - dy + dx


def draw_filled_ellipse_midpoint(
    canvas: Canvas, center: Point, rx: int, ry: int, color: Color
) -> None:
    """
    Renders a filled ellipse using the Midpoint Ellipse Algorithm.
    Fills horizontal spans between symmetric x endpoints at each y.
    Used for solid bonus food and filled snake eyes.
    """
    if rx <= 0 or ry <= 0:
        if rx == 0 and ry == 0:
            canvas.set_pixel(center.x, center.y, color)
        return

    xc, yc = center.x, center.y
    x = 0
    y = ry

    rx_sq = rx * rx
    ry_sq = ry * ry
    two_rx_sq = 2 * rx_sq
    two_ry_sq = 2 * ry_sq

    def _draw_span(x_val: int, y_val: int) -> None:
        for px in range(xc - x_val, xc + x_val + 1):
            canvas.set_pixel(px, yc + y_val, color)
            canvas.set_pixel(px, yc - y_val, color)

    # Region 1
    p1 = ry_sq - (rx_sq * ry) + (0.25 * rx_sq)
    dx = two_ry_sq * x
    dy = two_rx_sq * y

    while dx < dy:
        _draw_span(x, y)
        x += 1
        dx += two_ry_sq
        if p1 < 0:
            p1 += dx + ry_sq
        else:
            y -= 1
            dy -= two_rx_sq
            p1 += dx - dy + ry_sq

    # Region 2
    p2 = (
        ry_sq * (x + 0.5) * (x + 0.5)
        + rx_sq * (y - 1) * (y - 1)
        - rx_sq * ry_sq
    )
    while y >= 0:
        _draw_span(x, y)
        y -= 1
        dy -= two_rx_sq
        if p2 > 0:
            p2 += rx_sq - dy
        else:
            x += 1
            dx += two_ry_sq
            p2 += rx_sq - dy + dx
