"""Graphics algorithms package."""
from cg_snake.graphics.dda import draw_line_dda
from cg_snake.graphics.bresenham import (
    draw_line_bresenham,
    draw_rect_bresenham,
    draw_filled_rect_bresenham,
)
from cg_snake.graphics.parametric_line import (
    compute_parametric_line_point,
    draw_line_parametric,
)
from cg_snake.graphics.midpoint_circle import (
    draw_circle_midpoint,
    draw_filled_circle_midpoint,
)
from cg_snake.graphics.midpoint_ellipse import (
    draw_ellipse_midpoint,
    draw_filled_ellipse_midpoint,
)
from cg_snake.graphics.hermite import (
    compute_cubic_hermite_point,
    draw_cubic_hermite,
)
from cg_snake.graphics.polygon_fill import (
    fill_convex_polygon_scanline,
    fill_general_polygon_scanline,
)
from cg_snake.graphics.transformations import (
    Matrix3x3,
    identity_matrix,
    translation_matrix,
    scaling_matrix,
    rotation_matrix,
    reflection_matrix,
    shearing_matrix,
    multiply_matrices,
    compose_transforms,
    apply_transform,
    transform_polygon,
)

__all__ = [
    "draw_line_dda",
    "draw_line_bresenham",
    "draw_rect_bresenham",
    "draw_filled_rect_bresenham",
    "compute_parametric_line_point",
    "draw_line_parametric",
    "draw_circle_midpoint",
    "draw_filled_circle_midpoint",
    "draw_ellipse_midpoint",
    "draw_filled_ellipse_midpoint",
    "compute_cubic_hermite_point",
    "draw_cubic_hermite",
    "fill_convex_polygon_scanline",
    "fill_general_polygon_scanline",
    "Matrix3x3",
    "identity_matrix",
    "translation_matrix",
    "scaling_matrix",
    "rotation_matrix",
    "reflection_matrix",
    "shearing_matrix",
    "multiply_matrices",
    "compose_transforms",
    "apply_transform",
    "transform_polygon",
]
