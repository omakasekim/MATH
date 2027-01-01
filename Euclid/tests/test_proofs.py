import unittest
from euclid.geometry import Polygon
from euclid.proofs import (
    ALL_PROPOSITIONS,
    construct_proposition_1,
    construct_proposition_9,
    construct_proposition_47,
    construct_proposition_ix_20,
)

class TestProofs(unittest.TestCase):
    def test_proposition_1_equilateral(self):
        prop = construct_proposition_1()
        self.assertEqual(prop.prop_id, "Prop.I.1")
        self.assertEqual(len(prop.steps), 7)
        # Verify equilateral side lengths
        pts = prop.figure.points
        ab = pts["A"].distance_to(pts["B"])
        ac = pts["A"].distance_to(pts["C"])
        bc = pts["B"].distance_to(pts["C"])
        self.assertAlmostEqual(ab, ac, places=4)
        self.assertAlmostEqual(ac, bc, places=4)

    def test_proposition_47_pythagorean(self):
        prop = construct_proposition_47()
        self.assertEqual(prop.prop_id, "Prop.I.47")
        pts = prop.figure.points
        ab = pts["A"].distance_to(pts["B"])
        ac = pts["A"].distance_to(pts["C"])
        bc = pts["B"].distance_to(pts["C"])
        # In right triangle ABC: AB^2 + AC^2 = BC^2
        self.assertAlmostEqual(ab**2 + ac**2, bc**2, places=4)

    def test_proposition_ix_20_prime_infinitude(self):
        prop = construct_proposition_ix_20()
        self.assertEqual(prop.prop_id, "Prop.IX.20")
        self.assertEqual(prop.book, 9)
        self.assertTrue(len(prop.steps) >= 5)

    def test_all_propositions_registry(self):
        self.assertIn("Prop.I.1", ALL_PROPOSITIONS)
        self.assertIn("Prop.I.47", ALL_PROPOSITIONS)
        self.assertIn("Prop.IX.20", ALL_PROPOSITIONS)

    def test_proposition_47_squares_are_labeled_as_in_the_proof(self):
        points = construct_proposition_47().figure.points
        for names, side in (("BAGF", "AB"), ("ACKH", "AC"), ("BDEC", "BC")):
            square = Polygon([points[name] for name in names])
            length = points[side[0]].distance_to(points[side[1]])
            self.assertAlmostEqual(square.area, length**2, msg=names)
            self.assertAlmostEqual(square.perimeter, 4 * length, msg=names)

        def sides(names):
            return sorted(points[names[i]].distance_to(points[names[i - 1]]) for i in range(3))

        # Step 6: triangle ABD equals triangle FBC. Step 7: each is half its parallelogram.
        for found, expected in zip(sides("ABD"), sides("FBC")):
            self.assertAlmostEqual(found, expected)
        triangle = Polygon([points[name] for name in "FBC"])
        self.assertAlmostEqual(2 * triangle.area, points["A"].distance_to(points["B"])**2)
        self.assertAlmostEqual(2 * triangle.area, Polygon([points[name] for name in "BDML"]).area)

    def test_steps_are_numbered_and_justified(self):
        for prop_id, prop in ALL_PROPOSITIONS.items():
            self.assertEqual([s.step_number for s in prop.steps], list(range(1, len(prop.steps) + 1)), prop_id)
            self.assertTrue(all(s.justification and s.action for s in prop.steps), prop_id)

if __name__ == "__main__":
    unittest.main()
