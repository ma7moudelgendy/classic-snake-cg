"""Convex and General Scan-Line Polygon Fill algorithms."""
from dataclasses import dataclass
from cg_snake.core.canvas import Canvas
from cg_snake.core.geometry import Color, Point


def _fill_horizontal_span(canvas: Canvas, x_start: int, x_end: int, y: int, color: Color) -> None:
    """Plots pixels along a horizontal scan-line span from x_start to x_end."""
    for x in range(x_start, x_end + 1):
        canvas.set_pixel(x, y, color)


def fill_convex_polygon_scanline(
    canvas: Canvas,
    vertices: list[Point],
    color: Color,
) -> None:
    """
    Convex Polygon Scan-Line Fill Algorithm.
    For each horizontal scan line y from y_min to y_max:
    finds left/right edge intersections with the convex polygon and fills the
    single horizontal span [x_min, x_max] between them.
    """
    n = len(vertices)
    if n < 3:
        return

    y_min = min(v.y for v in vertices)
    y_max = max(v.y for v in vertices)

    for y in range(y_min, y_max + 1):
        intersections: list[float] = []
        for i in range(n):
            p1 = vertices[i]
            p2 = vertices[(i + 1) % n]

            if p1.y == p2.y:
                continue

            edge_y_min = min(p1.y, p2.y)
            edge_y_max = max(p1.y, p2.y)

            # Half-open upper bound [y_min, y_max) avoids double-counting shared vertices
            if edge_y_min <= y < edge_y_max:
                x_intersect = p1.x + (y - p1.y) * (p2.x - p1.x) / (p2.y - p1.y)
                intersections.append(x_intersect)

        if len(intersections) >= 2:
            x_left = round(min(intersections))
            x_right = round(max(intersections))
            _fill_horizontal_span(canvas, x_left, x_right, y, color)


@dataclass
class _EdgeEntry:
    """Edge entry for the Edge Table (ET) and Active Edge Table (AET)."""
    y_max: int
    x_current: float
    inv_slope: float


def _build_edge_table(vertices: list[Point]) -> tuple[dict[int, list[_EdgeEntry]], int, int]:
    """Builds the Edge Table (ET) bucketed by each non-horizontal edge's y_min."""
    edge_table: dict[int, list[_EdgeEntry]] = {}
    n = len(vertices)
    y_min_global = min(v.y for v in vertices)
    y_max_global = max(v.y for v in vertices)

    for i in range(n):
        p1 = vertices[i]
        p2 = vertices[(i + 1) % n]

        # Skip horizontal edges
        if p1.y == p2.y:
            continue

        if p1.y < p2.y:
            lower, upper = p1, p2
        else:
            lower, upper = p2, p1

        inv_slope = (upper.x - lower.x) / (upper.y - lower.y)
        entry = _EdgeEntry(
            y_max=upper.y,
            x_current=float(lower.x),
            inv_slope=inv_slope,
        )
        edge_table.setdefault(lower.y, []).append(entry)

    return edge_table, y_min_global, y_max_global


def fill_general_polygon_scanline(
    canvas: Canvas,
    vertices: list[Point],
    color: Color,
) -> None:
    """
    General Scan-Line Polygon Fill Algorithm using Edge Table (ET) and
    Active Edge Table (AET) with even-odd parity pairing.
    Correctly handles concave, self-intersecting, and arbitrary simple polygons.
    """
    if len(vertices) < 3:
        return

    edge_table, y_min, y_max = _build_edge_table(vertices)
    active_edges: list[_EdgeEntry] = []

    for y in range(y_min, y_max):
        # 1. Move edges starting at scanline y from ET to AET
        if y in edge_table:
            active_edges.extend(edge_table[y])

        # 2. Remove edges whose y_max == y (half-open interval [y_min, y_max))
        active_edges = [e for e in active_edges if e.y_max > y]

        # 3. Sort AET by current x-intersection
        active_edges.sort(key=lambda e: e.x_current)

        # 4. Pair intersections (even-odd parity rule) and fill spans
        for i in range(0, len(active_edges) - 1, 2):
            x_start = round(active_edges[i].x_current)
            x_end = round(active_edges[i + 1].x_current)
            if x_end >= x_start:
                _fill_horizontal_span(canvas, x_start, x_end, y, color)

        # 5. Update x_current for the next scanline using inverse slope (1/m)
        for edge in active_edges:
            edge.x_current += edge.inv_slope
