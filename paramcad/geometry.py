from __future__ import annotations
import math

Point = tuple[float, float]

def regular_polygon(cx: float, cy: float, r: float, n: int, start_deg: float = 0.0) -> list[Point]:
    return [(cx + r * math.cos(math.radians(start_deg + 360 * i / n)), cy + r * math.sin(math.radians(start_deg + 360 * i / n))) for i in range(n)]

def circle_points(cx: float, cy: float, r: float, n: int = 96, start: float = 0.0, end: float = 360.0) -> list[Point]:
    steps = max(2, n)
    return [(cx + r * math.cos(math.radians(start + (end-start)*i/(steps-1))), cy + r * math.sin(math.radians(start + (end-start)*i/(steps-1)))) for i in range(steps)]

def slot_polygon(cx: float, cy: float, r_inner: float, r_outer: float, width: float, angle_deg: float) -> list[Point]:
    a = math.radians(angle_deg)
    half = math.asin(min(0.95, (width / 2) / max(1.0, (r_inner + r_outer) / 2)))
    return [
        (cx + r_inner * math.cos(a - half), cy + r_inner * math.sin(a - half)),
        (cx + r_outer * math.cos(a - half), cy + r_outer * math.sin(a - half)),
        (cx + r_outer * math.cos(a + half), cy + r_outer * math.sin(a + half)),
        (cx + r_inner * math.cos(a + half), cy + r_inner * math.sin(a + half)),
    ]

def iso(x: float, y: float, z: float, origin=(205, 55), sx=0.72, sy=0.38, sz=0.72) -> Point:
    ox, oy = origin
    return (ox + sx*x - sy*y, oy + sz*z + sy*y)
