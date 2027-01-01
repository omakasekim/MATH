import re
import unittest
from xml.etree import ElementTree
from euclid.book import BookGenerator
from euclid.visualizer import SVGVisualizer
from euclid.proofs import ALL_PROPOSITIONS, construct_proposition_1

def shapes_outside(svg):
    """Shapes of an SVG drawing that reach over the edge of its canvas."""
    root = ElementTree.fromstring(svg)
    _, _, width, height = (float(v) for v in root.get("viewBox").split())
    outside = []
    for shape in root.iter():
        get = {k: float(v) for k, v in shape.attrib.items() if re.fullmatch(r"-?[\d.]+", v)}.get
        tag = shape.tag.split("}")[1]
        if tag == "line":
            points = [(get("x1"), get("y1")), (get("x2"), get("y2"))]
        elif tag == "circle":
            points = [(get("cx") + s * get("r"), get("cy") + s * get("r")) for s in (-1, 1)]
        elif tag in ("polygon", "polyline"):
            points = [tuple(map(float, p.split(","))) for p in shape.get("points").split()]
        elif tag == "text":
            points = [(get("x"), get("y") - get("font-size"))]
        elif tag == "rect" and get("width") is not None:
            points = [(get("x"), get("y")), (get("x") + get("width"), get("y") + get("height"))]
        else:
            continue
        if not all(0 <= x <= width and 0 <= y <= height for x, y in points):
            outside.append(shape.attrib)
    return outside


class TestBook(unittest.TestCase):
    def test_svg_visualizer(self):
        vis = SVGVisualizer(width=400, height=300)
        prop = construct_proposition_1()
        svg = vis.render_figure(prop.figure)
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.endswith("</svg>"))
        self.assertIn("polygon", svg)
        self.assertIn("circle", svg)
        self.assertIn("line", svg)

    def test_book_html_generation(self):
        gen = BookGenerator()
        html_out = gen.generate_html()
        self.assertIn("<!DOCTYPE html>", html_out)
        self.assertIn("Euclid's Elements", html_out)
        self.assertIn("The Five Postulates", html_out)
        self.assertIn("Common Notions", html_out)
        self.assertIn("Prop.I.47", html_out)
        self.assertIn("euclidCanvas", html_out)

    def test_every_figure_fits_its_canvas(self):
        for prop_id, prop in ALL_PROPOSITIONS.items():
            for size in ((500, 420), (300, 200), (900, 700)):
                svg = SVGVisualizer(*size).render_figure(prop.figure)
                self.assertEqual(shapes_outside(svg), [], prop_id)

if __name__ == "__main__":
    unittest.main()
