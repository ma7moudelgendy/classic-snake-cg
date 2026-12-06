"""Bresenham line and primitive rasterization algorithms."""
from cg_snake.core.canvas import Canvas
from cg_snake.core.geometry import Color, Point


def draw_line_bresenham(canvas: Canvas, p1: Point, p2: Point, color: Color) -> None:
    """
    Renders a line from p1 to p2 using Bresenham's integer-only line algorithm.
    Accurately handles all 8 octants.
    Used for arena borders and snake body segments.
    """
    x1, y1 = p1.x, p1.y
    x2, y2 = p2.x, p2.y

    dx = abs(x2 - x1)
    dy = -abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx + dy

    while True:
        canvas.set_pixel(x1, y1, color)
        if x1 == x2 and y1 == y2:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x1 += sx
        if e2 <= dx:
            err += dx
            y1 += sy


def draw_rect_bresenham(canvas: Canvas, top_left: Point, bottom_right: Point, color: Color) -> None:
    """
    Draws a rectangle outline using Bresenham lines for all 4 edges.
    Used for arena borders.
    """
    x1, y1 = top_left.x, top_left.y
    x2, y2 = bottom_right.x, bottom_right.y

    top_right = Point(x2, y1)
    bottom_left = Point(x1, y2)

    draw_line_bresenham(canvas, top_left, top_right, color)
    draw_line_bresenham(canvas, top_right, bottom_right, color)
    draw_line_bresenham(canvas, bottom_right, bottom_left, color)
    draw_line_bresenham(canvas, bottom_left, top_left, color)


def draw_filled_rect_bresenham(canvas: Canvas, top_left: Point, bottom_right: Point, color: Color) -> None:
    """
    Draws a filled rectangle by rasterizing horizontal Bresenham spans.
    Used for filled snake body segments.
    """
    min_y = min(top_left.y, bottom_right.y)
    max_y = max(top_left.y, bottom_right.y)
    min_x = min(top_left.x, bottom_right.x)
    max_x = max(top_left.x, bottom_right.x)

    for y in range(min_y, max_y + 1):
        draw_line_bresenham(canvas, Point(min_x, y), Point(max_x, y), color)
