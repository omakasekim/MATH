import math
import unittest
from xml.etree import ElementTree
from hilbert.foundations import (
    HILBERT_GEOMETRY_AXIOMS,
    HILBERT_PROBLEMS_HIGHLIGHTS,
    HilbertSpaceEngine,
    HilbertVector,
)
from hilbert.visualizer import HilbertVisualizer
from hilbert.book import HilbertBookGenerator

class TestHilbert(unittest.TestCase):
    def test_cauchy_schwarz_inequality(self):
        v1 = HilbertVector([1.0, 2.0, 3.0, 4.0])
        v2 = HilbertVector([4.0, -1.0, 2.0, 0.5])
        valid, ip, bound = HilbertSpaceEngine.verify_cauchy_schwarz(v1, v2)
        self.assertTrue(valid)
        self.assertLessEqual(ip, bound)

    def test_parallelogram_law(self):
        v1 = HilbertVector([3.0, 1.0, -2.0])
        v2 = HilbertVector([1.0, 4.0, 5.0])
        valid, lhs, rhs = HilbertSpaceEngine.verify_parallelogram_law(v1, v2)
        self.assertTrue(valid)
        self.assertAlmostEqual(lhs, rhs, places=7)

    def test_gram_schmidt_orthonormalization(self):
        v1 = HilbertVector([1.0, 1.0, 0.0])
        v2 = HilbertVector([1.0, 0.0, 1.0])
        v3 = HilbertVector([0.0, 1.0, 1.0])
        ortho = HilbertSpaceEngine.gram_schmidt([v1, v2, v3])
        self.assertEqual(len(ortho), 3)

        # Each vector must have unit norm
        for u in ortho:
            self.assertAlmostEqual(u.norm(), 1.0, places=7)

        # Mutually orthogonal
        self.assertAlmostEqual(ortho[0].inner_product(ortho[1]), 0.0, places=7)
        self.assertAlmostEqual(ortho[0].inner_product(ortho[2]), 0.0, places=7)
        self.assertAlmostEqual(ortho[1].inner_product(ortho[2]), 0.0, places=7)

    def test_axioms_and_problems_registry(self):
        self.assertEqual(len(HILBERT_GEOMETRY_AXIOMS), 5)
        self.assertTrue(len(HILBERT_PROBLEMS_HIGHLIGHTS) >= 4)

    def test_visualizer_and_book_generation(self):
        vis = HilbertVisualizer()
        pasch = vis.render_pasch_axiom_svg()
        des = vis.render_desargues_svg()
        self.assertIn("<svg", pasch)
        self.assertIn("<svg", des)

        gen = HilbertBookGenerator()
        html = gen.generate_html()
        self.assertIn("David Hilbert", html)
        self.assertIn("Grundlagen der Geometrie", html)

    def test_checks_hold_at_every_scale(self):
        v1, v2 = [0.1, 0.7, -2.3, 1.9], [4.3, -1.1, 2.7, 0.5]
        for unit in (1e-150, 1e-9, 1.0, 1e9, 1e150):
            x = HilbertVector(v1).scale(unit)
            y = HilbertVector(v2).scale(unit)
            self.assertTrue(HilbertSpaceEngine.verify_cauchy_schwarz(x, y)[0], unit)
            # Equality case: y parallel to x
            self.assertTrue(HilbertSpaceEngine.verify_cauchy_schwarz(x, x.scale(3.7))[0], unit)
            self.assertTrue(HilbertSpaceEngine.verify_parallelogram_law(x, y)[0], unit)
            self.assertEqual(len(HilbertSpaceEngine.gram_schmidt([x, y])), 2, unit)
            self.assertAlmostEqual(x.normalize().norm(), 1.0)
        self.assertAlmostEqual(HilbertVector([3e200, 4e200]).norm() / 5e200, 1.0)

    def test_gram_schmidt_leaves_out_dependent_vectors(self):
        for unit in (1e-9, 1.0, 1e9):
            x = HilbertVector([0.1, 0.2, 0.3]).scale(unit)
            y = HilbertVector([0.7, -0.4, 0.1]).scale(unit)
            ortho = HilbertSpaceEngine.gram_schmidt([x, x.scale(1.0 / 3.0), y, x + y.scale(0.3)])
            self.assertEqual(len(ortho), 2, unit)

    def test_gram_schmidt_of_nearly_dependent_vectors(self):
        rows = [HilbertVector([1.0 / (i + j + 1) for j in range(6)]) for i in range(6)]  # Hilbert matrix
        ortho = HilbertSpaceEngine.gram_schmidt(rows)
        self.assertEqual(len(ortho), 6)
        for i, u in enumerate(ortho):
            for w in ortho[:i]:
                self.assertAlmostEqual(u.inner_product(w), 0.0, places=14)

    def test_marked_points_lie_on_their_lines(self):
        def parse(svg):
            root = ElementTree.fromstring(svg)
            number = lambda e, *names: tuple(float(e.get(n)) for n in names)
            lines = [(e.get("stroke"), number(e, "x1", "y1"), number(e, "x2", "y2")) for e in root.iter() if e.tag.endswith("line")]
            dots = [number(e, "cx", "cy") for e in root.iter() if e.tag.endswith("circle") and e.get("fill") == "#dc2626"]
            triangles = [[tuple(map(float, p.split(","))) for p in e.get("points").split()] for e in root.iter() if e.tag.endswith("polygon")]
            return [l[1:] for l in lines if l[0] == "#dc2626"], dots, triangles

        def distance(point, line):
            (px, py), ((ax, ay), (bx, by)) = point, line
            return abs((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / math.hypot(bx - ax, by - ay)

        vis = HilbertVisualizer()
        (line,), dots, ((a, b, c),) = parse(vis.render_pasch_axiom_svg())
        self.assertEqual(len(dots), 2)
        for dot, side in zip(dots, ((a, b), (a, c))):
            self.assertLess(distance(dot, line), 0.2)
            self.assertLess(distance(dot, side), 0.2)

        (axis,), dots, triangles = parse(vis.render_desargues_svg())
        self.assertEqual(len(dots), 3)
        for dot in dots:
            self.assertLess(distance(dot, axis), 0.2)
            # The dot is where a side of one triangle meets the corresponding side of the other
            self.assertTrue(any(
                all(distance(dot, (t[i], t[j])) < 0.3 for t in triangles) for i, j in ((0, 1), (0, 2), (1, 2))
            ))

if __name__ == "__main__":
    unittest.main()
