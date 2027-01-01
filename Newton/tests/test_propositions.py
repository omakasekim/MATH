import math
import unittest
from newton.propositions import (
    LAWS_OF_MOTION,
    compute_proposition_1_discrete_impulses,
    get_principia_propositions,
)

class TestPropositions(unittest.TestCase):
    def test_proposition_1_equal_areas_in_equal_times(self):
        # Compute discrete impulse steps of Proposition 1
        steps = compute_proposition_1_discrete_impulses(
            r0=200.0,
            v0=120.0,
            mu=2000000.0,
            delta_t=0.4,
            num_steps=6,
        )
        self.assertGreaterEqual(len(steps), 4)

        # In Proposition 1, every triangle area S-A-B, S-B-C, S-C-D... must be equal!
        # Step 1 is triangle SAB
        area_sab = steps[1].triangle_area
        self.assertGreater(area_sab, 0.0)

        for step in steps[2:]:
            # Area of triangle formed by each discrete impulse interval
            self.assertAlmostEqual(step.triangle_area, area_sab, places=5)

    def test_laws_of_motion_registry(self):
        self.assertEqual(len(LAWS_OF_MOTION), 3)
        identifiers = [l.identifier for l in LAWS_OF_MOTION]
        self.assertEqual(identifiers, ["Lex.I", "Lex.II", "Lex.III"])

    def test_principia_propositions_structure(self):
        props = get_principia_propositions()
        self.assertIn("Prop.I.1", props)
        self.assertIn("Prop.I.11", props)
        self.assertTrue(len(props["Prop.I.1"].steps) >= 5)
        self.assertTrue(len(props["Prop.I.11"].steps) >= 4)

    def test_proposition_1_gives_as_many_points_as_asked(self):
        for count in (2, 3, 10, 12, 60):
            steps = compute_proposition_1_discrete_impulses(mu=2e5, delta_t=0.1, num_steps=count)
            self.assertEqual(len(steps), count)
            names = [s.point_name for s in steps]
            self.assertEqual(len(set(names)), count)
            self.assertNotIn("S", names)
            for step in steps[2:]:
                self.assertAlmostEqual(step.triangle_area / steps[1].triangle_area, 1.0)
        with self.assertRaises(ValueError):
            compute_proposition_1_discrete_impulses(num_steps=1)

    def test_proposition_11_limit_on_an_ellipse(self):
        a, e = 1.0, 0.6
        latus_rectum = 2.0 * a * (1.0 - e**2)

        def point(anomaly):  # eccentric anomaly, focus S at the origin
            return a * (math.cos(anomaly) - e), a * math.sqrt(1.0 - e**2) * math.sin(anomaly)

        for start in (0.3, 1.7, 2.9):
            (px, py), (qx, qy) = point(start), point(start + 1e-4)
            tx, ty = -a * math.sin(start), a * math.sqrt(1.0 - e**2) * math.cos(start)
            sp = math.hypot(px, py)
            # R on the tangent at P with QR parallel to SP; T on SP with QT perpendicular to SP
            qt = abs((qx - px) * py - (qy - py) * px) / sp
            qr = abs((qx - px) * ty - (qy - py) * tx) / abs(px * ty - py * tx) * sp
            self.assertAlmostEqual(qr / qt**2 * latus_rectum, 1.0, places=3)

if __name__ == "__main__":
    unittest.main()
