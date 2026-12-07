"""2D Homogeneous Geometric Transformations using 3x3 matrices."""
import math
from typing import Iterable
from cg_snake.core.geometry import Point, PointF

Matrix3x3 = tuple[
    tuple[float, float, float],
    tuple[float, float, float],
    tuple[float, float, float],
]


def identity_matrix() -> Matrix3x3:
    """Returns the 3x3 identity matrix."""
    return (
        (1.0, 0.0, 0.0),
        (0.0, 1.0, 0.0),
        (0.0, 0.0, 1.0),
    )


def translation_matrix(tx: float, ty: float) -> Matrix3x3:
    """Creates a 2D homogeneous translation matrix T(tx, ty)."""
    return (
        (1.0, 0.0, float(tx)),
        (0.0, 1.0, float(ty)),
        (0.0, 0.0, 1.0),
    )


def scaling_matrix(sx: float, sy: float) -> Matrix3x3:
    """Creates a 2D homogeneous scaling matrix S(sx, sy) about the origin."""
    return (
        (float(sx), 0.0, 0.0),
        (0.0, float(sy), 0.0),
        (0.0, 0.0, 1.0),
    )


def rotation_matrix(angle_rad: float) -> Matrix3x3:
    """Creates a 2D homogeneous counter-clockwise rotation matrix R(theta)."""
    c = math.cos(angle_rad)
    s = math.sin(angle_rad)
    return (
        (c, -s, 0.0),
        (s, c, 0.0),
        (0.0, 0.0, 1.0),
    )


def reflection_matrix(axis: str = "x") -> Matrix3x3:
    """
    Creates a 2D homogeneous reflection matrix.
    axis: 'x' (reflect across x-axis), 'y' (across y-axis), or 'origin' (both).
    """
    axis_lower = axis.lower()
    if axis_lower == "x":
        return ((1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0))
    if axis_lower == "y":
        return ((-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    if axis_lower == "origin":
        return ((-1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0))
    raise ValueError(f"Unsupported reflection axis: {axis}")


def shearing_matrix(shx: float = 0.0, shy: float = 0.0) -> Matrix3x3:
    """Creates a 2D homogeneous shearing matrix SH(shx, shy)."""
    return (
        (1.0, float(shx), 0.0),
        (float(shy), 1.0, 0.0),
        (0.0, 0.0, 1.0),
    )


def multiply_matrices(a: Matrix3x3, b: Matrix3x3) -> Matrix3x3:
    """Multiplies two 3x3 homogeneous transformation matrices (A * B)."""
    rows = []
    for i in range(3):
        row = []
        for j in range(3):
            val = a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]
            row.append(val)
        rows.append((row[0], row[1], row[2]))
    return (rows[0], rows[1], rows[2])


def compose_transforms(*matrices: Matrix3x3) -> Matrix3x3:
    """
    Composes a sequence of 3x3 matrices in application order:
    compose_transforms(M1, M2, M3) applies M1 first, then M2, then M3 -> M3 * M2 * M1.
    """
    result = identity_matrix()
    for m in matrices:
        result = multiply_matrices(m, result)
    return result


def apply_transform(matrix: Matrix3x3, point: Point | PointF) -> PointF:
    """Applies a 3x3 homogeneous matrix to a 2D point [x, y, 1]^T."""
    x = matrix[0][0] * point.x + matrix[0][1] * point.y + matrix[0][2]
    y = matrix[1][0] * point.x + matrix[1][1] * point.y + matrix[1][2]
    w = matrix[2][0] * point.x + matrix[2][1] * point.y + matrix[2][2]
    if w != 0.0 and w != 1.0:
        x /= w
        y /= w
    return PointF(x, y)


def transform_polygon(matrix: Matrix3x3, vertices: Iterable[Point | PointF]) -> list[Point]:
    """Transforms a list of polygon vertices and rounds them to integer screen Points."""
    return [apply_transform(matrix, v).to_point() for v in vertices]
