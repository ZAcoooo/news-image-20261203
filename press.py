"""Small, deterministic raster press for the edition's illustrations and type."""

from collections import defaultdict
import json
from math import ceil, cos, hypot, pi, sin
from pathlib import Path
from struct import pack
from zlib import compress, crc32


SUPERSAMPLE = 2


class Canvas:
    def __init__(self, size, paper):
        self.size = size
        self.side = size * SUPERSAMPLE
        self.pixels = bytearray(bytes(paper) * (self.side * self.side))

    def span(self, y, start, end, ink):
        start = max(start, 0)
        end = min(end, self.side)
        if start < end and 0 <= y < self.side:
            address = (y * self.side + start) * 3
            count = end - start
            self.pixels[address:address + count * 3] = ink * count

    def rect(self, x, y, w, h, color):
        ink = bytes(color)
        left, top, right, bottom = (
            ceil(value * SUPERSAMPLE - .5) for value in (x, y, x + w, y + h)
        )
        for row in range(max(0, top), min(self.side, bottom)):
            self.span(row, left, right, ink)

    def paths(self, contours, color, nonzero=False):
        """Fill closed contours, preserving overlapping strokes in letterforms."""
        scanlines = defaultdict(list)
        for path in contours:
            for (x0, y0), (x1, y1) in zip(path, path[1:] + path[:1]):
                if y0 == y1:
                    continue
                direction = 1 if y0 < y1 else -1
                if y1 < y0:
                    x0, y0, x1, y1 = x1, y1, x0, y0
                rise = (x1 - x0) / (y1 - y0)
                first = max(0, ceil(y0 * SUPERSAMPLE - .5))
                last = min(self.side, ceil(y1 * SUPERSAMPLE - .5))
                for row in range(first, last):
                    at_y = (row + .5) / SUPERSAMPLE
                    crossing = x0 + (at_y - y0) * rise
                    scanlines[row].append((ceil(crossing * SUPERSAMPLE - .5), direction))
        ink = bytes(color)
        for row, crossings in scanlines.items():
            winding = 0
            for x, direction in sorted(crossings):
                previous = winding
                winding += direction if nonzero else 1 - 2 * winding
                if not previous and winding:
                    left = x
                elif previous and not winding:
                    self.span(row, left, x, ink)

    def polygon(self, points, color):
        self.paths([points], color)

    def ellipse(self, x, y, rx, ry, color):
        self.polygon(ellipse_points(x, y, rx, ry), color)

    def ring(self, x, y, rx, ry, width, color):
        self.paths([
            ellipse_points(x, y, rx, ry),
            ellipse_points(x, y, rx - width, ry - width),
        ], color)

    def line(self, points, width, color):
        radius = width / 2
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            length = hypot(x1 - x0, y1 - y0)
            if length <= 0:
                continue
            nx = (y1 - y0) * radius / length
            ny = (x0 - x1) * radius / length
            self.polygon([
                (x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                (x1 - nx, y1 - ny), (x0 - nx, y0 - ny),
            ], color)
        for x, y in points:
            self.polygon(ellipse_points(x, y, radius, radius, 12), color)

    def png(self):
        stride = self.side * 3
        raw = bytearray()
        for y in range(self.size):
            top = y * stride * SUPERSAMPLE
            bottom = top + stride
            row = bytearray(self.size * 3)
            for i in range(len(row)):
                p = (i // 3) * 6 + i % 3
                row[i] = (
                    self.pixels[top + p] + self.pixels[top + p + 3]
                    + self.pixels[bottom + p] + self.pixels[bottom + p + 3] + 2
                ) // 4
            raw.append(1)  # PNG Sub filter, with three channels per pixel.
            raw.extend(row[:3])
            raw.extend((a - b) & 255 for a, b in zip(row[3:], row))
        return b"".join((
            b"\x89PNG\r\n\x1a\n",
            chunk(b"IHDR", pack(">IIBBBBB", self.size, self.size, 8, 2, 0, 0, 0)),
            chunk(b"sRGB", b"\0"),
            chunk(b"IDAT", compress(raw, level=9)),
            chunk(b"IEND", b""),
        ))


def chunk(kind, data):
    return pack(">I", len(data)) + kind + data + pack(">I", crc32(kind + data))


def ellipse_points(x, y, rx, ry, steps=96):
    return [
        (x + rx * cos(i * 2 * pi / steps), y + ry * sin(i * 2 * pi / steps))
        for i in range(steps)
    ]


def bezier(start, control_a, control_b, end, steps=24):
    points = []
    for i in range(steps + 1):
        t = i / steps
        s = 1 - t
        points.append(tuple(
            s**3 * a + 3 * s * s * t * b + 3 * s * t * t * c + t**3 * d
            for a, b, c, d in zip(start, control_a, control_b, end)
        ))
    return points


class Type:
    def __init__(self, canvas):
        self.canvas = canvas
        source = Path(__file__).resolve().parent / "type" / "outlines.json"
        self.faces = json.loads(source.read_text(encoding="utf-8"))

    def measure(self, text, size, face, tracking=0):
        units, glyphs = self.faces[face]
        return sum(glyphs[char][0] for char in text) * size / units + tracking * (len(text) - 1)

    def draw(self, text, x, baseline, size, face, color, tracking=0, align="left"):
        units, glyphs = self.faces[face]
        scale = size / units
        if align != "left":
            width = self.measure(text, size, face, tracking)
            x -= width / 2 if align == "center" else width
        for char in text:
            advance, contours = glyphs[char]
            self.canvas.paths([
                [(x + px * scale, baseline - py * scale) for px, py in path]
                for path in contours
            ], color, nonzero=True)
            x += advance * scale + tracking
