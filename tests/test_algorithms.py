"""Unit tests verifying all computer graphics rasterization algorithms."""
import unittest
from cg_snake.core.canvas import FrameBuffer
from cg_snake.core.geometry import Color, Point, PointF
from cg_snake.graphics.bezier import compute_quadratic_bezier_point, draw_quadratic_bezier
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


class TestGraphicsAlgorithms(unittest.TestCase):

    def setUp(self):
        self.white = Color(255, 255, 255)
        self.black = Color(0, 0, 0)

    # 1. DDA Line Algorithm Tests
    def test_dda_horizontal_and_vertical(self):
        canvas = FrameBuffer(20, 20, default_color=self.black)
        # Horizontal line from (2, 5) to (8, 5)
        draw_line_dda(canvas, Point(2, 5), Point(8, 5), self.white)
        for x in range(2, 9):
            self.assertEqual(canvas.get_pixel(x, 5), self.white, f"Failed at x={x}")
        self.assertEqual(canvas.get_pixel(1, 5), self.black)
        self.assertEqual(canvas.get_pixel(9, 5), self.black)

        # Vertical line from (10, 2) to (10, 7)
        draw_line_dda(canvas, Point(10, 2), Point(10, 7), self.white)
        for y in range(2, 8):
            self.assertEqual(canvas.get_pixel(10, y), self.white, f"Failed at y={y}")

    def test_dda_endpoints_and_diagonal(self):
        canvas = FrameBuffer(15, 15, default_color=self.black)
        draw_line_dda(canvas, Point(1, 1), Point(5, 5), self.white)
        # Start and end must be set
        self.assertEqual(canvas.get_pixel(1, 1), self.white)
        self.assertEqual(canvas.get_pixel(5, 5), self.white)

    # 2. Bresenham Line and Rect Algorithm Tests
    def test_bresenham_octants_and_endpoints(self):
        canvas = FrameBuffer(30, 30, default_color=self.black)
        # Test line in octant 1 (dx > dy > 0)
        draw_line_bresenham(canvas, Point(2, 2), Point(10, 6), self.white)
        self.assertEqual(canvas.get_pixel(2, 2), self.white)
        self.assertEqual(canvas.get_pixel(10, 6), self.white)

        # Test line in octant 2 (dy > dx > 0)
        draw_line_bresenham(canvas, Point(2, 2), Point(6, 12), self.white)
        self.assertEqual(canvas.get_pixel(6, 12), self.white)

        # Test reverse line (x1 > x2, y1 > y2)
        draw_line_bresenham(canvas, Point(15, 15), Point(5, 5), self.white)
        self.assertEqual(canvas.get_pixel(15, 15), self.white)
        self.assertEqual(canvas.get_pixel(5, 5), self.white)

    def test_bresenham_rect(self):
        canvas = FrameBuffer(20, 20, default_color=self.black)
        draw_rect_bresenham(canvas, Point(2, 2), Point(6, 6), self.white)
        # 4 corners
        self.assertEqual(canvas.get_pixel(2, 2), self.white)
        self.assertEqual(canvas.get_pixel(6, 2), self.white)
        self.assertEqual(canvas.get_pixel(2, 6), self.white)
        self.assertEqual(canvas.get_pixel(6, 6), self.white)
        # Interior should be empty (black)
        self.assertEqual(canvas.get_pixel(4, 4), self.black)

    def test_bresenham_filled_rect(self):
        canvas = FrameBuffer(20, 20, default_color=self.black)
        draw_filled_rect_bresenham(canvas, Point(2, 2), Point(5, 5), self.white)
        for y in range(2, 6):
            for x in range(2, 6):
                self.assertEqual(canvas.get_pixel(x, y), self.white)

    # 3. Midpoint Circle Algorithm Tests
    def test_midpoint_circle_boundary(self):
        canvas = FrameBuffer(30, 30, default_color=self.black)
        center = Point(15, 15)
        radius = 5
        draw_circle_midpoint(canvas, center, radius, self.white)

        # Extreme 4 cardinal points on circle boundary
        self.assertEqual(canvas.get_pixel(15 + radius, 15), self.white)
        self.assertEqual(canvas.get_pixel(15 - radius, 15), self.white)
        self.assertEqual(canvas.get_pixel(15, 15 + radius), self.white)
        self.assertEqual(canvas.get_pixel(15, 15 - radius), self.white)
        # Center should not be filled
        self.assertEqual(canvas.get_pixel(15, 15), self.black)

    def test_midpoint_circle_filled(self):
        canvas = FrameBuffer(30, 30, default_color=self.black)
        center = Point(15, 15)
        radius = 4
        draw_filled_circle_midpoint(canvas, center, radius, self.white)

        # Center and cardinal points should all be filled
        self.assertEqual(canvas.get_pixel(15, 15), self.white)
        self.assertEqual(canvas.get_pixel(15 + radius, 15), self.white)
        self.assertEqual(canvas.get_pixel(15 - radius, 15), self.white)
        self.assertEqual(canvas.get_pixel(15, 15 + radius), self.white)
        self.assertEqual(canvas.get_pixel(15, 15 - radius), self.white)
        # Out of radius point
        self.assertEqual(canvas.get_pixel(15 + radius + 2, 15), self.black)

    # 4. Midpoint Ellipse Algorithm Tests
    def test_midpoint_ellipse_boundary(self):
        canvas = FrameBuffer(40, 40, default_color=self.black)
        center = Point(20, 20)
        rx, ry = 8, 4
        draw_ellipse_midpoint(canvas, center, rx, ry, self.white)

        # 4 cardinal points of ellipse
        self.assertEqual(canvas.get_pixel(20 + rx, 20), self.white)
        self.assertEqual(canvas.get_pixel(20 - rx, 20), self.white)
        self.assertEqual(canvas.get_pixel(20, 20 + ry), self.white)
        self.assertEqual(canvas.get_pixel(20, 20 - ry), self.white)
        # Center is unfilled
        self.assertEqual(canvas.get_pixel(20, 20), self.black)

    def test_midpoint_ellipse_filled(self):
        canvas = FrameBuffer(40, 40, default_color=self.black)
        center = Point(20, 20)
        rx, ry = 6, 3
        draw_filled_ellipse_midpoint(canvas, center, rx, ry, self.white)

        # Center and cardinal points filled
        self.assertEqual(canvas.get_pixel(20, 20), self.white)
        self.assertEqual(canvas.get_pixel(20 + rx, 20), self.white)
        self.assertEqual(canvas.get_pixel(20, 20 + ry), self.white)

    # 5. Bézier Curve Algorithm Tests
    def test_bezier_interpolation(self):
        p0 = PointF(0.0, 0.0)
        p1 = PointF(10.0, 20.0)
        p2 = PointF(20.0, 0.0)

        # At t=0, B(0) = P0
        b0 = compute_quadratic_bezier_point(p0, p1, p2, 0.0)
        self.assertAlmostEqual(b0.x, 0.0)
        self.assertAlmostEqual(b0.y, 0.0)

        # At t=1, B(1) = P2
        b1 = compute_quadratic_bezier_point(p0, p1, p2, 1.0)
        self.assertAlmostEqual(b1.x, 20.0)
        self.assertAlmostEqual(b1.y, 0.0)

        # At t=0.5, B(0.5) = 0.25*P0 + 0.5*P1 + 0.25*P2
        b_mid = compute_quadratic_bezier_point(p0, p1, p2, 0.5)
        self.assertAlmostEqual(b_mid.x, 10.0)
        self.assertAlmostEqual(b_mid.y, 10.0)

    def test_bezier_rasterization(self):
        canvas = FrameBuffer(50, 50, default_color=self.black)
        p0 = Point(5, 5)
        p1 = Point(25, 45)
        p2 = Point(45, 5)

        draw_quadratic_bezier(canvas, p0, p1, p2, self.white, thickness=1)
        # Endpoints must be plotted
        self.assertEqual(canvas.get_pixel(5, 5), self.white)
        self.assertEqual(canvas.get_pixel(45, 5), self.white)


if __name__ == "__main__":
    unittest.main()
