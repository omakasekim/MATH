from typing import Tuple

Point = Tuple[float, float]

def line_intersection(p: Point, q: Point, r: Point, s: Point) -> Point:
    """Point where the line through p and q meets the line through r and s."""
    (px, py), (qx, qy), (rx, ry), (sx, sy) = p, q, r, s
    det = (qx - px) * (sy - ry) - (qy - py) * (sx - rx)
    if det == 0:
        raise ValueError("The lines are parallel and have no single point in common.")
    t = ((rx - px) * (sy - ry) - (ry - py) * (sx - rx)) / det
    return (px + t * (qx - px), py + t * (qy - py))

def _label(text: str, at: Point, color: str = "#0f172a", size: int = 16) -> str:
    return (f'<text x="{at[0]:g}" y="{at[1]:g}" font-family="serif" font-weight="bold" '
            f'font-size="{size}" fill="{color}">{text}</text>')

def _dot(at: Point, color: str, radius: float = 5) -> str:
    return f'<circle cx="{at[0]:.1f}" cy="{at[1]:.1f}" r="{radius:g}" fill="{color}"/>'

def _line(a: Point, b: Point, color: str, width: float, dash: str = "") -> str:
    dashes = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
            f'stroke="{color}" stroke-width="{width:g}"{dashes}/>')

def _triangle(points: Tuple[Point, ...], fill: str, color: str, width: float) -> str:
    corners = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polygon points="{corners}" fill="{fill}" stroke="{color}" stroke-width="{width:g}"/>'

class HilbertVisualizer:
    """Renders vector diagrams of Hilbert's axiomatic geometry in SVG format."""
    def __init__(self, width: int = 600, height: int = 400):
        self.width = width
        self.height = height

    def _frame(self, title: str) -> list:
        return [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" width="100%" height="{self.height}">',
            '<rect width="100%" height="100%" fill="#ffffff" rx="8" stroke="#e2e8f0" stroke-width="1"/>',
            f'<text x="20" y="30" font-family="sans-serif" font-weight="bold" font-size="16" fill="#0f172a">{title}</text>',
        ]

    def render_pasch_axiom_svg(self) -> str:
        """Illustrates Pasch's Axiom: line entering triangle through AB must exit through AC or BC."""
        a, b, c = (300, 70), (120, 320), (480, 320)
        left, right = (50, 260), (520, 120)
        svg = self._frame("Axiom II.4: Pasch's Axiom of Planar Betweenness")
        svg += [
            _triangle((a, b, c), "rgba(37, 99, 235, 0.08)", "#2563eb", 2.5),
            _line(left, right, "#dc2626", 2.5, "6,4"),
            # Where line a enters through AB and leaves through AC
            _dot(line_intersection(left, right, a, b), "#dc2626"),
            _dot(line_intersection(left, right, a, c), "#dc2626"),
            _dot(a, "#0f172a"), _label("A", (295, 55)),
            _dot(b, "#0f172a"), _label("B", (100, 335)),
            _dot(c, "#0f172a"), _label("C", (490, 335)),
            _label("line a", (60, 285), "#dc2626"),
            '</svg>',
        ]
        return "\n".join(svg)

    def render_desargues_svg(self) -> str:
        """Illustrates Desargues's Theorem: perspective from point implies collinear edge intersections."""
        o = (70, 230)
        rays = ((420, -150), (420, -20), (420, 110))

        def on_ray(ray: Point, t: float) -> Point:
            return (o[0] + t * ray[0], o[1] + t * ray[1])

        first = tuple(on_ray(ray, t) for ray, t in zip(rays, (0.35, 0.6, 0.5)))
        second = tuple(on_ray(ray, t) for ray, t in zip(rays, (1.0, 1.0, 0.65)))
        svg = self._frame("Desargues's Theorem: Projective Perspective")
        svg += [_line(o, on_ray(ray, 1.05), "#cbd5e1", 1.5) for ray in rays]
        svg.append(_triangle(first, "rgba(37, 99, 235, 0.15)", "#2563eb", 2))
        svg.append(_triangle(second, "rgba(16, 185, 129, 0.15)", "#059669", 2))
        # Corresponding sides, extended until they meet on the axis
        meetings = []
        for i, j in ((0, 1), (1, 2), (0, 2)):
            meeting = line_intersection(first[i], first[j], second[i], second[j])
            meetings.append(meeting)
            for triangle, color in ((first, "#2563eb"), (second, "#059669")):
                start = min(triangle[i], triangle[j], key=lambda p: abs(p[0] - meeting[0]) + abs(p[1] - meeting[1]))
                svg.append(_line(start, meeting, color, 1, "4,3"))
        # Axis of perspective, through the three meeting points
        meetings.sort()
        (x1, y1), (x2, y2) = meetings[0], meetings[-1]
        dx, dy = (x2 - x1) * 0.12, (y2 - y1) * 0.12
        svg.append(_line((x1 - dx, y1 - dy), (x2 + dx, y2 + dy), "#dc2626", 2.5))
        svg += [_dot(meeting, "#dc2626") for meeting in meetings]
        svg += [
            _dot(o, "#7c3aed"), _label("O", (48, 225), "#7c3aed", 15),
            _label("A", (first[0][0] - 8, first[0][1] - 10), "#2563eb", 14),
            _label("B", (first[1][0] + 6, first[1][1] - 6), "#2563eb", 14),
            _label("C", (first[2][0] - 18, first[2][1] + 16), "#2563eb", 14),
            _label("A'", (second[0][0] + 8, second[0][1]), "#059669", 14),
            _label("B'", (second[1][0] + 8, second[1][1]), "#059669", 14),
            _label("C'", (second[2][0] - 20, second[2][1] - 4), "#059669", 14),
            _label("Desargues Axis", (385, 368), "#dc2626", 14),
            '</svg>',
        ]
        return "\n".join(svg)
