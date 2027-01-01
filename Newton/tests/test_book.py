import json
import re
import shutil
import subprocess
import unittest
from xml.etree import ElementTree
from newton.book import PrincipiaBookGenerator
from newton.propositions import compute_proposition_1_discrete_impulses
from newton.visualizer import PrincipiaVisualizer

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
    def test_visualizer_svg_rendering(self):
        vis = PrincipiaVisualizer(width=500, height=400)
        steps = compute_proposition_1_discrete_impulses(num_steps=5)
        svg = vis.render_proposition_1_svg(steps)
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.endswith("</svg>"))
        self.assertIn("Center of Force", svg)
        self.assertIn("polygon", svg)

    def test_book_html_generation(self):
        gen = PrincipiaBookGenerator()
        html_out = gen.generate_html()
        self.assertIn("<!DOCTYPE html>", html_out)
        self.assertIn("Philosophiae Naturalis Principia Mathematica", html_out)
        self.assertIn("Axiomata sive Leges Motus", html_out)
        self.assertIn("orbitCanvas", html_out)
        self.assertIn("Symplectic", html_out)

    def test_figure_fits_its_canvas(self):
        svg = PrincipiaVisualizer().render_proposition_1_svg(compute_proposition_1_discrete_impulses())
        self.assertEqual(shapes_outside(svg), [])

    @unittest.skipUnless(shutil.which("node"), "needs Node.js to run the script of the page")
    def test_orbit_laboratory(self):
        """Run the script of the page with a canvas that records what is drawn."""
        script = re.findall(r"<script>(.*?)</script>", PrincipiaBookGenerator().generate_html(), re.S)[-1]
        harness = """
            const calls = [];
            const ctx = new Proxy({}, {
                get: (t, name) => (...args) => calls.push([name, ...args]), set: () => true });
            const inputs = { eccRange: { value: 50 }, speedRange: { value: 10 } };
            for (const i of Object.values(inputs)) i.addEventListener = (_, f) => { i.change = f; };
            const document = { getElementById: id => id === 'orbitCanvas'
                ? { width: 600, height: 420, getContext: () => ctx } : inputs[id] || {} };
            let next;
            const requestAnimationFrame = f => { next = f; };
            const frames = n => { for (let i = 0; i < n; i++) { calls.length = 0; next(); } };
            """ + script + """
            frames(400);
            const sweeps = () => calls.filter(c => c[0] === 'closePath').length;
            const before = sweeps(), ellipse = calls.find(c => c[0] === 'ellipse') || [];
            const planet = [...calls].reverse().find(c => c[0] === 'arc' && c[3] === 6);
            inputs.eccRange.change({ target: { value: 30 } });
            frames(40);
            console.log(JSON.stringify({ before, after: sweeps(), ellipse, planet }));
            """
        done = subprocess.run(["node", "-"], input=harness, capture_output=True, text=True, check=True)
        seen = json.loads(done.stdout)
        # Areas are swept again after the eccentricity was changed
        self.assertEqual(seen["before"], 11)
        self.assertEqual(seen["after"], 11)
        # The planet is on the ellipse that is drawn
        _, cx, cy, rx, ry, *_ = seen["ellipse"]
        _, x, y, *_ = seen["planet"]
        self.assertAlmostEqual(((x - cx) / rx)**2 + ((y - cy) / ry)**2, 1.0, places=2)

if __name__ == "__main__":
    unittest.main()
