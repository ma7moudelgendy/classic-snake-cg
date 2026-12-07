"""Unit tests verifying all computer graphics rasterization and transformation algorithms."""
import math
import unittest
from cg_snake.core.canvas import FrameBuffer
from cg_snake.core.geometry import Color, Point, PointF
from cg_snake.graphics.bresenham import (
    draw_filled_rect_bresenham,
    draw_line_bresenham,
    draw_rect_bresenham,
)
from cg_snake.graphics.dda import draw_line_dda
from cg_snake.graphics.hermite import compute_cubic_hermite_point, draw_cubic_hermite
from cg_snake.graphics.midpoint_circle import (
    draw_circle_midpoint,
    draw_filled_circle_midpoint,
)
from cg_snake.graphics.midpoint_ellipse import (
    draw_ellipse_midpoint,
    draw_filled_ellipse_midpoint,
)
from cg_snake.graphics.parametric_line import (
    compute_parametric_line_point,
    draw_line_parametric,
)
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
    translation_matrix,
)


class TestGraphicsAlgorithms(unittest.TestCase):

    def setUp(self):
        self.white = Color(255, 255, 255)
        self.black = Color(0, 0, 0)

    # 1. DDA Line Algorithm Tests
    def test_dda_horizontal_and_vertical(self):
        canvas = FrameBuffer(20, 20, default_color=self.black)
        draw_line_dda(canvas, Point(2, 5), Point(8, 5), self.white)
        for x in range(2, 9):
            self.assertEqual(canvas.get_pixel(x, 5), self.white)
        self.assertEqual(canvas.get_pixel(1, 5), self.black)
        self.assertEqual(canvas.get_pixel(9, 5), self.black)

        draw_line_dda(canvas, Point(10, 2), Point(10, 7), self.white)
        for y in range(2, 8):
            self.assertEqual(canvas.get_pixel(10, y), self.white)

    def test_dda_endpoints_and_diagonal(self):
        canvas = FrameBuffer(15, 15, default_color=self.black)
        draw_line_dda(canvas, Point(1, 1), Point(5, 5), self.white)
        self.assertEqual(canvas.get_pixel(1, 1), self.white)
        self.assertEqual(canvas.get_pixel(5, 5), self.white)

    # 2. Bresenham Line and Rect Algorithm Tests
    def test_bresenham_octants_and_endpoints(self):
        canvas = FrameBuffer(30, 30, default_color=self.black)
        draw_line_bresenham(canvas, Point(2, 2), Point(10, 6), self.white)
        self.assertEqual(canvas.get_pixel(2, 2), self.white)
        self.assertEqual(canvas.get_pixel(10, 6), self.white)

        draw_line_bresenham(canvas, Point(2, 2), Point(6, 12), self.white)
        self.assertEqual(canvas.get_pixel(6, 12), self.white)

        draw_line_bresenham(canvas, Point(15, 15), Point(5, 5), self.white)
        self.assertEqual(canvas.get_pixel(15, 15), self.white)
        self.assertEqual(canvas.get_pixel(5, 5), self.white)

    def test_bresenham_rect_and_filled_rect(self):
        canvas = FrameBuffer(20, 20, default_color=self.black)
        draw_rect_bresenham(canvas, Point(2, 2), Point(6, 6), self.white)
        self.assertEqual(canvas.get_pixel(2, 2), self.white)
        self.assertEqual(canvas.get_pixel(6, 6), self.white)
        self.assertEqual(canvas.get_pixel(4, 4), self.black)

        draw_filled_rect_bresenham(canvas, Point(10, 10), Point(13, 13), self.white)
        for y in range(10, 14):
            for x in range(10, 14):
                self.assertEqual(canvas.get_pixel(x, y), self.white)

    # 3. Parametric Line Algorithm Tests
    def test_parametric_line(self):
        p0 = Point(2, 4)
        p1 = Point(10, 8)
        self.assertEqual(compute_parametric_line_point(p0, p1, 0.0), p0)
        self.assertEqual(compute_parametric_line_point(p0, p1, 1.0), p1)
        self.assertEqual(compute_parametric_line_point(p0, p1, 0.5), Point(6, 6))

        canvas = FrameBuffer(20, 20, default_color=self.black)
        draw_line_parametric(canvas, p0, p1, self.white)
        self.assertEqual(canvas.get_pixel(2, 4), self.white)
        self.assertEqual(canvas.get_pixel(6, 6), self.white)
        self.assertEqual(canvas.get_pixel(10, 8), self.white)

    # 4. Midpoint Circle Algorithm Tests
    def test_midpoint_circle_boundary_and_filled(self):
        canvas = FrameBuffer(30, 30, default_color=self.black)
        center = Point(15, 15)
        radius = 5
        draw_circle_midpoint(canvas, center, radius, self.white)
        self.assertEqual(canvas.get_pixel(15 + radius, 15), self.white)
        self.assertEqual(canvas.get_pixel(15 - radius, 15), self.white)
        self.assertEqual(canvas.get_pixel(15, 15 + radius), self.white)
        self.assertEqual(canvas.get_pixel(15, 15 - radius), self.white)
        self.assertEqual(canvas.get_pixel(15, 15), self.black)

        canvas.clear(self.black)
        draw_filled_circle_midpoint(canvas, center, 4, self.white)
        self.assertEqual(canvas.get_pixel(15, 15), self.white)
        self.assertEqual(canvas.get_pixel(19, 15), self.white)
        self.assertEqual(canvas.get_pixel(21, 15), self.black)

    # 5. Midpoint Ellipse Algorithm Tests
    def test_midpoint_ellipse_boundary_and_filled(self):
        canvas = FrameBuffer(40, 40, default_color=self.black)
        center = Point(20, 20)
        rx, ry = 8, 4
        draw_ellipse_midpoint(canvas, center, rx, ry, self.white)
        self.assertEqual(canvas.get_pixel(20 + rx, 20), self.white)
        self.assertEqual(canvas.get_pixel(20 - rx, 20), self.white)
        self.assertEqual(canvas.get_pixel(20, 20 + ry), self.white)
        self.assertEqual(canvas.get_pixel(20, 20 - ry), self.white)
        self.assertEqual(canvas.get_pixel(20, 20), self.black)

        canvas.clear(self.black)
        draw_filled_ellipse_midpoint(canvas, center, 6, 3, self.white)
        self.assertEqual(canvas.get_pixel(20, 20), self.white)
        self.assertEqual(canvas.get_pixel(26, 20), self.white)
        self.assertEqual(canvas.get_pixel(20, 23), self.white)

    # 6. Cubic Hermite Curve Algorithm Tests
    def test_cubic_hermite_interpolation_and_rasterization(self):
        p0 = PointF(0.0, 0.0)
        p1 = PointF(20.0, 20.0)
        r0 = PointF(20.0, 0.0)
        r1 = PointF(0.0, 20.0)

        h0 = compute_cubic_hermite_point(p0, p1, r0, r1, 0.0)
        h1 = compute_cubic_hermite_point(p0, p1, r0, r1, 1.0)
        self.assertAlmostEqual(h0.x, 0.0)
        self.assertAlmostEqual(h0.y, 0.0)
        self.assertAlmostEqual(h1.x, 20.0)
        self.assertAlmostEqual(h1.y, 20.0)

        # At t=0.5: h00=0.5, h01=0.5, h10=0.125, h11=-0.125
        h_mid = compute_cubic_hermite_point(p0, p1, r0, r1, 0.5)
        self.assertAlmostEqual(h_mid.x, 12.5)
        self.assertAlmostEqual(h_mid.y, 7.5)

        canvas = FrameBuffer(40, 40, default_color=self.black)
        draw_cubic_hermite(canvas, Point(5, 5), Point(25, 25), r0, r1, self.white, thickness=1)
        self.assertEqual(canvas.get_pixel(5, 5), self.white)
        self.assertEqual(canvas.get_pixel(25, 25), self.white)

    # 7. Convex Polygon Scan-Line Fill Tests
    def test_convex_polygon_scanline_fill(self):
        canvas = FrameBuffer(30, 30, default_color=self.black)
        # Convex diamond centered at (15, 15)
        diamond = [Point(15, 10), Point(20, 15), Point(15, 20), Point(10, 15)]
        fill_convex_polygon_scanline(canvas, diamond, self.white)

        self.assertEqual(canvas.get_pixel(15, 15), self.white)
        self.assertEqual(canvas.get_pixel(15, 10), self.white)
        self.assertEqual(canvas.get_pixel(10, 10), self.black)

    # 8. General Scan-Line Polygon Fill Tests (Concave U-shape)
    def test_general_polygon_scanline_fill_concave(self):
        canvas = FrameBuffer(30, 30, default_color=self.black)
        # Concave U-shaped polygon: notch between x=8..12, y=2..10 must stay empty!
        u_shape = [
            Point(4, 2),
            Point(8, 2),
            Point(8, 10),
            Point(12, 10),
            Point(12, 2),
            Point(16, 2),
            Point(16, 16),
            Point(4, 16),
        ]
        fill_general_polygon_scanline(canvas, u_shape, self.white)

        # Left arm filled
        self.assertEqual(canvas.get_pixel(6, 5), self.white)
        # Right arm filled
        self.assertEqual(canvas.get_pixel(14, 5), self.white)
        # Bottom bridge filled
        self.assertEqual(canvas.get_pixel(10, 13), self.white)
        # Concave notch in middle-top MUST remain black (empty)
        self.assertEqual(canvas.get_pixel(10, 5), self.black)

    # 9. 2D Homogeneous Geometric Transformations Tests
    def test_2d_homogeneous_transformations(self):
        pt = PointF(2.0, 3.0)

        # Translation
        t_pt = apply_transform(translation_matrix(5.0, -2.0), pt)
        self.assertAlmostEqual(t_pt.x, 7.0)
        self.assertAlmostEqual(t_pt.y, 1.0)

        # Scaling
        s_pt = apply_transform(scaling_matrix(3.0, 2.0), pt)
        self.assertAlmostEqual(s_pt.x, 6.0)
        self.assertAlmostEqual(s_pt.y, 6.0)

        # Rotation by 90 degrees CCW: (2, 3) -> (-3, 2)
        r_pt = apply_transform(rotation_matrix(math.pi / 2.0), pt)
        self.assertAlmostEqual(r_pt.x, -3.0, places=5)
        self.assertAlmostEqual(r_pt.y, 2.0, places=5)

        # Reflection across X-axis: (2, 3) -> (2, -3)
        rx_pt = apply_transform(reflection_matrix("x"), pt)
        self.assertAlmostEqual(rx_pt.x, 2.0)
        self.assertAlmostEqual(rx_pt.y, -3.0)

        # Shearing along X: (2, 3) with shx=2 -> (2 + 2*3, 3) = (8, 3)
        sh_pt = apply_transform(shearing_matrix(shx=2.0, shy=0.0), pt)
        self.assertAlmostEqual(sh_pt.x, 8.0)
        self.assertAlmostEqual(sh_pt.y, 3.0)

        # Composition: Scale(2, 2) then Translate(10, 10) on (2, 3) -> (14, 16)
        comp = compose_transforms(scaling_matrix(2.0, 2.0), translation_matrix(10.0, 10.0))
        c_pt = apply_transform(comp, pt)
        self.assertAlmostEqual(c_pt.x, 14.0)
        self.assertAlmostEqual(c_pt.y, 16.0)


if __name__ == "__main__":
    unittest.main()
