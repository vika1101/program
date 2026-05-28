from __future__ import annotations
import math
from typing import Protocol

Point = tuple[float, float]

class Canvas(Protocol):
    def line(self, p1: Point, p2: Point, layer: str = 'CONTOUR') -> None: ...
    def text(self, value: str, p: Point, height: float = 3.0, layer: str = 'TEXT', rotation: float = 0.0, align: str = 'left') -> None: ...
    def solid(self, pts, layer: str = 'DIM') -> None: ...
    def circle(self, c: Point, r: float, layer: str = 'CONTOUR') -> None: ...
    def centerline(self, p1: Point, p2: Point) -> None: ...

def arrow(canvas: Canvas, p1: Point, p2: Point, size: float = 2.0, layer: str = 'DIM') -> None:
    canvas.line(p1, p2, layer)
    x1, y1 = p1; x2, y2 = p2
    a = math.atan2(y2-y1, x2-x1)
    p_left = (x2 + size*math.cos(a + math.radians(155)), y2 + size*math.sin(a + math.radians(155)))
    p_right = (x2 + size*math.cos(a - math.radians(155)), y2 + size*math.sin(a - math.radians(155)))
    canvas.solid([p2, p_left, p_right], layer)

def double_arrow(canvas: Canvas, p1: Point, p2: Point, size: float = 2.0, layer: str = 'DIM') -> None:
    arrow(canvas, p1, p2, size, layer); arrow(canvas, p2, p1, size, layer)

def dim_horizontal(canvas: Canvas, x1: float, x2: float, y_obj: float, y_dim: float, label: str, text_above: bool = True) -> None:
    canvas.line((x1, y_obj), (x1, y_dim), 'DIM'); canvas.line((x2, y_obj), (x2, y_dim), 'DIM')
    double_arrow(canvas, (x1, y_dim), (x2, y_dim), 1.8, 'DIM')
    canvas.text(label, ((x1+x2)/2, y_dim + (2.2 if text_above else -4.2)), 2.8, 'TEXT', 0, 'center')

def dim_vertical(canvas: Canvas, y1: float, y2: float, x_obj: float, x_dim: float, label: str, text_side: str = 'right') -> None:
    canvas.line((x_obj, y1), (x_dim, y1), 'DIM'); canvas.line((x_obj, y2), (x_dim, y2), 'DIM')
    double_arrow(canvas, (x_dim, y1), (x_dim, y2), 1.8, 'DIM')
    x = x_dim + 3 if text_side == 'right' else x_dim - 3
    canvas.text(label, (x, (y1+y2)/2), 2.8, 'TEXT', 90, 'center')

def leader(canvas: Canvas, from_point: Point, to_point: Point, text: str, text_point: Point, height: float = 2.8) -> None:
    arrow(canvas, to_point, from_point, 1.8, 'DIM')
    canvas.line(to_point, (text_point[0]-2, text_point[1]), 'DIM')
    canvas.text(text, text_point, height, 'TEXT')

def center_mark(canvas: Canvas, c: Point, radius: float = 8.0) -> None:
    x, y = c
    canvas.centerline((x-radius, y), (x+radius, y)); canvas.centerline((x, y-radius), (x, y+radius))

def diameter_leader(canvas: Canvas, c: Point, r: float, label: str, text_point: Point, angle: float = 45.0) -> None:
    a = math.radians(angle)
    p_on = (c[0] + r*math.cos(a), c[1] + r*math.sin(a))
    p_mid = (p_on[0] + 14*math.cos(a), p_on[1] + 14*math.sin(a))
    arrow(canvas, p_mid, p_on, 1.8, 'DIM')
    canvas.line(p_mid, (text_point[0]-2, text_point[1]), 'DIM')
    canvas.text(label, text_point, 2.9, 'TEXT')
