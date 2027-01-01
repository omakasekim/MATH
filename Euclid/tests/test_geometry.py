import math
import unittest
from euclid.geometry import Circle, Line, Point, Polygon, Segment

class TestGeometry(unittest.TestCase):
    def test_point_distance_and_midpoint(self):
        p1 = Point(0.0, 0.0)
        p2 = Point(3.0, 4.0)
        self.assertEqual(p1.distance_to(p2), 5.0)
        mid = p1.midpoint_to(p2)
        self.assertEqual(mid, Point(1.5, 2.0))

    def test_line_intersection(self):
        # Line 1: through (0, 0) and (2, 2) -> x - y = 0
        l1 = Line.from_points(Point(0.0, 0.0), Point(2.0, 2.0))
        # Line 2: through (0, 2) and (2, 0) -> x + y - 2 = 0
        l2 = Line.from_points(Point(0.0, 2.0), Point(2.0, 0.0))
        inter = l1.intersect_line(l2)
        self.assertIsNotNone(inter)
        self.assertAlmostEqual(inter.x, 1.0)
        self.assertAlmostEqual(inter.y, 1.0)

    def test_circle_circle_intersection_prop1(self):
        # Construct equilateral triangle base points
        pA = Point(100.0, 200.0)
        pB = Point(300.0, 200.0)
        r = 200.0
        cA = Circle(pA, r)
        cB = Circle(pB, r)
        intersections = cA.intersect_circle(cB)
        self.assertEqual(len(intersections), 2)
        # Expected intersection y: 200 - sqrt(200^2 - 100^2) = 200 - 173.205 = 26.7949
        top_pt = min(intersections, key=lambda p: p.y)
        self.assertAlmostEqual(top_pt.x, 200.0)
        self.assertAlmostEqual(top_pt.y, 200.0 - 100.0 * math.sqrt(3), places=4)
        # Verify equilateral side lengths
        self.assertAlmostEqual(pA.distance_to(top_pt), 200.0, places=4)
        self.assertAlmostEqual(pB.distance_to(top_pt), 200.0, places=4)

    def test_polygon_shoelace_area(self):
        # Right triangle with base 3, height 4, area = 6.0
        poly = Polygon([Point(0.0, 0.0), Point(3.0, 0.0), Point(0.0, 4.0)])
        self.assertAlmostEqual(poly.area, 6.0)
        self.assertAlmostEqual(poly.perimeter, 12.0)

    def test_circle_intersections_at_every_scale(self):
        for unit in (1e-9, 1.0, 1e9):
            left = Circle(Point(0.0, 0.0), unit)
            crossing = left.intersect_circle(Circle(Point(unit, 0.0), unit))
            self.assertEqual(len(crossing), 2, unit)
            for p in crossing:
                self.assertAlmostEqual(p.x / unit, 0.5)
                self.assertAlmostEqual(abs(p.y) / unit, math.sqrt(0.75))
            self.assertEqual(left.intersect_circle(Circle(Point(2.1 * unit, 0.0), unit)), [])
            self.assertEqual(left.intersect_circle(Circle(Point(0.0, 0.0), 0.5 * unit)), [])

            chord = left.intersect_line(Line(0.0, 1.0, -0.6 * unit))  # y = 0.6
            self.assertEqual(len(chord), 2, unit)
            for p in chord:
                self.assertAlmostEqual(abs(p.x) / unit, 0.8)
            self.assertEqual(left.intersect_line(Line(0.0, 1.0, -1.1 * unit)), [])

    def test_touching_circles_and_lines_meet_in_one_point(self):
        # Centers 0.1 * 3 apart in floating point: the sum of the radii is off by rounding
        for unit in (1.0, 1000.0):
            a = Circle(Point(0.0, 0.0), 0.1 * unit)
            for other in (Circle(Point(0.18 * unit, 0.24 * unit), 0.2 * unit),  # outside
                          Circle(Point(0.12 * unit, 0.16 * unit), 0.3 * unit)):  # inside
                self.assertEqual(len(a.intersect_circle(other)), 1)
            tangent = Line.from_points(Point(0.06 * unit, 0.08 * unit), Point(0.14 * unit, 0.02 * unit))
            touching = a.intersect_line(tangent)
            self.assertEqual(len(touching), 1)
            self.assertAlmostEqual(touching[0].x / unit, 0.06)
            self.assertAlmostEqual(touching[0].y / unit, 0.08)

    def test_line_through_close_points(self):
        line = Line.from_points(Point(0.0, 0.0), Point(1e-13, 1e-13))
        self.assertAlmostEqual(line.a * 5.0 + line.b * 5.0 + line.c, 0.0)
        with self.assertRaises(ValueError):
            Line.from_points(Point(1.0, 1.0), Point(1.0, 1.0))

if __name__ == "__main__":
    unittest.main()
