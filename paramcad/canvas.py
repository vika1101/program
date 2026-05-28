from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence
import math

Point = tuple[float, float]

@dataclass
class Layer:
    name: str
    color: int = 7
    linetype: str = 'CONTINUOUS'

class DXFCanvas:
    """Compact ASCII DXF writer for editable CAD geometry."""
    def __init__(self) -> None:
        self.layers: dict[str, Layer] = {}
        self.entities: list[str] = []
        self.add_layer('0', 7)
        self.add_layer('CONTOUR', 7)
        self.add_layer('THIN', 7)
        self.add_layer('CENTER', 7, 'CENTER')
        self.add_layer('HIDDEN', 7, 'DASHED')
        self.add_layer('DIM', 7)
        self.add_layer('TEXT', 7)
        self.add_layer('HATCH', 7)

    def add_layer(self, name: str, color: int = 7, linetype: str = 'CONTINUOUS') -> None:
        self.layers[name] = Layer(name, color, linetype)

    @staticmethod
    def _fmt(v: float) -> str:
        if abs(v) < 1e-9:
            v = 0
        return f'{v:.4f}'.rstrip('0').rstrip('.')

    @staticmethod
    def _txt(value: str) -> str:
        return str(value).replace('\n', '\\P')

    def line(self, p1: Point, p2: Point, layer: str = 'CONTOUR') -> None:
        self.entities.append(
            f'0\nLINE\n8\n{layer}\n10\n{self._fmt(p1[0])}\n20\n{self._fmt(p1[1])}\n30\n0\n'
            f'11\n{self._fmt(p2[0])}\n21\n{self._fmt(p2[1])}\n31\n0\n'
        )

    def polyline(self, points: Sequence[Point], closed: bool = False, layer: str = 'CONTOUR') -> None:
        if len(points) < 2:
            return
        flags = 1 if closed else 0
        out = [f'0\nPOLYLINE\n8\n{layer}\n66\n1\n70\n{flags}\n']
        for x, y in points:
            out.append(f'0\nVERTEX\n8\n{layer}\n10\n{self._fmt(x)}\n20\n{self._fmt(y)}\n30\n0\n')
        out.append('0\nSEQEND\n')
        self.entities.append(''.join(out))

    def rectangle(self, x: float, y: float, w: float, h: float, layer: str = 'CONTOUR') -> None:
        self.polyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True, layer)

    def circle(self, c: Point, r: float, layer: str = 'CONTOUR') -> None:
        self.entities.append(f'0\nCIRCLE\n8\n{layer}\n10\n{self._fmt(c[0])}\n20\n{self._fmt(c[1])}\n30\n0\n40\n{self._fmt(r)}\n')

    def arc(self, c: Point, r: float, a1: float, a2: float, layer: str = 'CONTOUR') -> None:
        self.entities.append(f'0\nARC\n8\n{layer}\n10\n{self._fmt(c[0])}\n20\n{self._fmt(c[1])}\n30\n0\n40\n{self._fmt(r)}\n50\n{self._fmt(a1)}\n51\n{self._fmt(a2)}\n')

    def text(self, value: str, p: Point, height: float = 3.0, layer: str = 'TEXT', rotation: float = 0.0, align: str = 'left') -> None:
        align_map = {'left': 0, 'center': 1, 'right': 2}
        code = align_map.get(align, 0)
        body = f'0\nTEXT\n8\n{layer}\n10\n{self._fmt(p[0])}\n20\n{self._fmt(p[1])}\n30\n0\n40\n{self._fmt(height)}\n1\n{self._txt(value)}\n50\n{self._fmt(rotation)}\n72\n{code}\n'
        if code:
            body += f'11\n{self._fmt(p[0])}\n21\n{self._fmt(p[1])}\n31\n0\n'
        self.entities.append(body)

    def multiline(self, lines: Iterable[str], p: Point, height: float = 3.0, leading: float = 1.35, layer: str = 'TEXT') -> None:
        x, y = p
        for i, line in enumerate(lines):
            self.text(line, (x, y - i * height * leading), height, layer)

    def solid(self, pts: Sequence[Point], layer: str = 'DIM') -> None:
        pts = list(pts)
        if len(pts) == 3:
            pts.append(pts[2])
        if len(pts) != 4:
            return
        self.entities.append(
            f'0\nSOLID\n8\n{layer}\n'
            f'10\n{self._fmt(pts[0][0])}\n20\n{self._fmt(pts[0][1])}\n30\n0\n'
            f'11\n{self._fmt(pts[1][0])}\n21\n{self._fmt(pts[1][1])}\n31\n0\n'
            f'12\n{self._fmt(pts[2][0])}\n22\n{self._fmt(pts[2][1])}\n32\n0\n'
            f'13\n{self._fmt(pts[3][0])}\n23\n{self._fmt(pts[3][1])}\n33\n0\n'
        )

    def dashed_line(self, p1: Point, p2: Point, dash: float = 5.0, gap: float = 2.0, layer: str = 'HIDDEN') -> None:
        x1, y1 = p1; x2, y2 = p2
        length = math.hypot(x2 - x1, y2 - y1)
        if length <= 0:
            return
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        s = 0.0
        while s < length:
            e = min(s + dash, length)
            self.line((x1 + ux * s, y1 + uy * s), (x1 + ux * e, y1 + uy * e), layer)
            s += dash + gap

    def centerline(self, p1: Point, p2: Point) -> None:
        self.dashed_line(p1, p2, 10, 3, 'CENTER')

    def hatch_rect(self, x: float, y: float, w: float, h: float, spacing: float = 3.0) -> None:
        s = x - h
        while s <= x + w:
            x1 = max(x, s)
            y1 = y + max(0, x - s)
            x2 = min(x + w, s + h)
            y2 = y + min(h, x + w - s)
            self.line((x1, y1), (x2, y2), 'HATCH')
            s += spacing

    def save(self, path: str | Path) -> None:
        path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
        linetypes = (
            '0\nTABLE\n2\nLTYPE\n70\n3\n'
            '0\nLTYPE\n2\nCONTINUOUS\n70\n0\n3\nSolid\n72\n65\n73\n0\n40\n0\n'
            '0\nLTYPE\n2\nDASHED\n70\n0\n3\nDashed\n72\n65\n73\n2\n40\n7\n49\n5\n74\n0\n49\n-2\n74\n0\n'
            '0\nLTYPE\n2\nCENTER\n70\n0\n3\nCenter\n72\n65\n73\n4\n40\n18\n49\n10\n74\n0\n49\n-3\n74\n0\n49\n2\n74\n0\n49\n-3\n74\n0\n'
            '0\nENDTAB\n'
        )
        layers = [f'0\nTABLE\n2\nLAYER\n70\n{len(self.layers)}\n']
        for layer in self.layers.values():
            layers.append(f'0\nLAYER\n2\n{layer.name}\n70\n0\n62\n{layer.color}\n6\n{layer.linetype}\n')
        layers.append('0\nENDTAB\n')
        content = (
            '0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n0\nENDSEC\n'
            '0\nSECTION\n2\nTABLES\n' + linetypes + ''.join(layers) + '0\nENDSEC\n'
            '0\nSECTION\n2\nENTITIES\n' + ''.join(self.entities) + '0\nENDSEC\n0\nEOF\n'
        )
        path.write_text(content, encoding='utf-8')

class SVGCanvas:
    """Browser preview with the same drawing commands."""
    def __init__(self, width: float = 297, height: float = 210) -> None:
        self.width = width; self.height = height; self.items: list[str] = []

    def _p(self, p: Point) -> Point:
        return (p[0], self.height - p[1])

    def _line_style(self, layer: str) -> str:
        width = 0.55 if layer == 'CONTOUR' else 0.32
        dash = ' stroke-dasharray="5 2"' if layer in {'CENTER', 'HIDDEN'} else ''
        return f'stroke="black" stroke-width="{width}" fill="none"{dash}'

    def line(self, p1: Point, p2: Point, layer: str = 'CONTOUR') -> None:
        x1, y1 = self._p(p1); x2, y2 = self._p(p2)
        self.items.append(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" {self._line_style(layer)}/>')

    def polyline(self, points: Sequence[Point], closed: bool = False, layer: str = 'CONTOUR') -> None:
        if not points: return
        pts = ' '.join(f'{self._p(p)[0]:.3f},{self._p(p)[1]:.3f}' for p in points)
        tag = 'polygon' if closed else 'polyline'
        self.items.append(f'<{tag} points="{pts}" {self._line_style(layer)}/>')

    def rectangle(self, x: float, y: float, w: float, h: float, layer: str = 'CONTOUR') -> None:
        sx, sy = self._p((x, y + h))
        self.items.append(f'<rect x="{sx:.3f}" y="{sy:.3f}" width="{w:.3f}" height="{h:.3f}" {self._line_style(layer)}/>')

    def circle(self, c: Point, r: float, layer: str = 'CONTOUR') -> None:
        x, y = self._p(c)
        self.items.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" {self._line_style(layer)}/>')

    def arc(self, c: Point, r: float, a1: float, a2: float, layer: str = 'CONTOUR') -> None:
        x1 = c[0] + r * math.cos(math.radians(a1)); y1 = c[1] + r * math.sin(math.radians(a1))
        x2 = c[0] + r * math.cos(math.radians(a2)); y2 = c[1] + r * math.sin(math.radians(a2))
        sx1, sy1 = self._p((x1, y1)); sx2, sy2 = self._p((x2, y2))
        large = 1 if abs(a2 - a1) > 180 else 0
        self.items.append(f'<path d="M {sx1:.3f} {sy1:.3f} A {r:.3f} {r:.3f} 0 {large} 0 {sx2:.3f} {sy2:.3f}" {self._line_style(layer)}/>')

    def text(self, value: str, p: Point, height: float = 3.0, layer: str = 'TEXT', rotation: float = 0.0, align: str = 'left') -> None:
        x, y = self._p(p)
        anchor = {'left': 'start', 'center': 'middle', 'right': 'end'}.get(align, 'start')
        safe = str(value).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
        transform = f' transform="rotate({-rotation:.3f} {x:.3f} {y:.3f})"' if rotation else ''
        weight = '700' if height >= 4.0 else '400'
        self.items.append(f'<text x="{x:.3f}" y="{y:.3f}" font-family="Arial, Helvetica, sans-serif" font-size="{height:.3f}" font-weight="{weight}" text-anchor="{anchor}" fill="black"{transform}>{safe}</text>')

    def multiline(self, lines: Iterable[str], p: Point, height: float = 3.0, leading: float = 1.35, layer: str = 'TEXT') -> None:
        x, y = p
        for i, line in enumerate(lines):
            self.text(line, (x, y - i * height * leading), height, layer)

    def solid(self, pts: Sequence[Point], layer: str = 'DIM') -> None:
        pts = list(pts)[:3]
        points = ' '.join(f'{self._p(p)[0]:.3f},{self._p(p)[1]:.3f}' for p in pts)
        self.items.append(f'<polygon points="{points}" fill="black" stroke="black" stroke-width="0.1"/>')

    def dashed_line(self, p1: Point, p2: Point, dash: float = 5.0, gap: float = 2.0, layer: str = 'HIDDEN') -> None:
        self.line(p1, p2, layer)

    def centerline(self, p1: Point, p2: Point) -> None:
        self.line(p1, p2, 'CENTER')

    def hatch_rect(self, x: float, y: float, w: float, h: float, spacing: float = 3.0) -> None:
        s = x - h
        while s <= x + w:
            x1 = max(x, s); y1 = y + max(0, x - s)
            x2 = min(x + w, s + h); y2 = y + min(h, x + w - s)
            self.line((x1, y1), (x2, y2), 'HATCH')
            s += spacing

    def save(self, path: str | Path) -> None:
        path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
        body = '\n'.join(self.items)
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}mm" height="{self.height}mm" viewBox="0 0 {self.width} {self.height}">\n<rect width="100%" height="100%" fill="white"/>\n{body}\n</svg>\n', encoding='utf-8')
