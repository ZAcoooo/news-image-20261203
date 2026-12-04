"""Reduce public-domain Natural Earth geometry for the two printed map insets."""

import json
from math import hypot
from pathlib import Path
from urllib.request import urlopen


BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/"
OUTPUT = Path(__file__).resolve().parent / "assets" / "map.json"


def get_layer(name):
    with urlopen(BASE + name + ".geojson", timeout=25) as response:
        return json.load(response)["features"]


def exteriors(geometry):
    polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    for polygon in polygons:
        yield polygon[0]


def distance_to_segment(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    if dx == 0 and dy == 0:
        return hypot(point[0] - start[0], point[1] - start[1])
    t = ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / (dx * dx + dy * dy)
    t = max(0, min(1, t))
    return hypot(point[0] - start[0] - t * dx, point[1] - start[1] - t * dy)


def simplify(points, tolerance):
    if len(points) <= 2:
        return points
    distance, index = max(
        (distance_to_segment(point, points[0], points[-1]), index)
        for index, point in enumerate(points[1:-1], 1)
    )
    if distance <= tolerance:
        return [points[0], points[-1]]
    return simplify(points[:index + 1], tolerance)[:-1] + simplify(points[index:], tolerance)


def reduce_rings(rings, tolerance):
    data = []
    for ring in rings:
        points = [(round(lon * 10), round(lat * 10)) for lon, lat in simplify(ring, tolerance)]
        if len(set(points)) >= 3:
            data.append(points)
    return data


def main():
    land = get_layer("ne_110m_land")
    global_rings = [
        ring for feature in land for ring in exteriors(feature["geometry"])
        if len(ring) > 12 and max(point[1] for point in ring) > -64
    ]
    map_data = {"land": reduce_rings(global_rings, .35)}
    for feature in get_layer("ne_110m_admin_0_countries"):
        name = feature["properties"]["ADMIN"]
        if name in ("Argentina", "Chile", "Australia"):
            map_data[name] = reduce_rings(exteriors(feature["geometry"]), .08)
    if set(map_data) != {"land", "Argentina", "Chile", "Australia"}:
        raise ValueError("A required Natural Earth layer is missing")
    OUTPUT.write_text(json.dumps(map_data, separators=(",", ":")) + "\n", encoding="ascii", newline="\n")


if __name__ == "__main__":
    main()
