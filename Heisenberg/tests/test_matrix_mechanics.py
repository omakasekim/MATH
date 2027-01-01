import math
import unittest
from xml.etree import ElementTree
from heisenberg.matrix_mechanics import (
    H_BAR,
    ComplexMatrix,
    QuantumHarmonicOscillator,
    UncertaintyPrinciple,
)
from heisenberg.visualizer import HeisenbergVisualizer
from heisenberg.book import HeisenbergBookGenerator

class TestHeisenberg(unittest.TestCase):
    def test_matrix_operations_and_hermiticity(self):
        qho = QuantumHarmonicOscillator(n_states=6, hbar=1.0, omega=1.0)
        # Position X, Momentum P, and Hamiltonian H must be Hermitian operators
        self.assertTrue(qho.X.is_hermitian())
        self.assertTrue(qho.P.is_hermitian())
        self.assertTrue(qho.H.is_hermitian())

    def test_canonical_commutation_relation(self):
        # [X, P] = i * hbar * I for truncated interior states
        qho = QuantumHarmonicOscillator(n_states=8, hbar=1.0)
        comm = qho.X.commutator(qho.P)
        # Interior diagonal elements [i, i] (i < n - 1) must equal 1.0j
        for i in range(qho.n - 1):
            val = comm.data[i][i]
            self.assertAlmostEqual(val.real, 0.0, places=7)
            self.assertAlmostEqual(val.imag, 1.0, places=7)

    def test_harmonic_oscillator_eigenvalues(self):
        omega = 2.5
        hbar = 1.0
        qho = QuantumHarmonicOscillator(n_states=6, omega=omega, hbar=hbar)
        # H is diagonal in the number basis, H[n][n] = (n + 0.5) * hbar * omega
        for n in range(qho.n):
            expected_e = (n + 0.5) * hbar * omega
            actual_e = qho.H.data[n][n].real
            self.assertAlmostEqual(actual_e, expected_e, places=7)

    def test_uncertainty_principle_ground_state(self):
        qho = QuantumHarmonicOscillator(n_states=8, hbar=1.0, omega=1.0)
        # Ground state |0> = [1, 0, 0, ...]
        ground_state = [1.0 + 0j] + [0j] * (qho.n - 1)

        valid, prod, bound = UncertaintyPrinciple.verify_uncertainty(qho.X, qho.P, ground_state, hbar=1.0)
        self.assertTrue(valid)
        # Ground state is minimum uncertainty wavepacket: sigma_X * sigma_P = hbar / 2 = 0.5
        self.assertAlmostEqual(prod, 0.5, places=7)
        self.assertEqual(bound, 0.5)

    def test_uncertainty_first_excited_state(self):
        qho = QuantumHarmonicOscillator(n_states=8, hbar=1.0, omega=1.0)
        # First excited state |1> = [0, 1, 0, ...]
        excited_state = [0j, 1.0 + 0j] + [0j] * (qho.n - 2)

        valid, prod, bound = UncertaintyPrinciple.verify_uncertainty(qho.X, qho.P, excited_state, hbar=1.0)
        self.assertTrue(valid)
        # For n=1, sigma_X * sigma_P = (n + 0.5) * hbar = 1.5 > 0.5
        self.assertAlmostEqual(prod, 1.5, places=7)

    def test_book_and_visualizer(self):
        vis = HeisenbergVisualizer()
        qho = QuantumHarmonicOscillator(n_states=5)
        comm = qho.X.commutator(qho.P)
        svg1 = vis.render_commutator_heatmap_svg(comm)
        svg2 = vis.render_uncertainty_gaussian_svg()
        self.assertIn("<svg", svg1)
        self.assertIn("<svg", svg2)

        gen = HeisenbergBookGenerator()
        html = gen.generate_html()
        self.assertIn("Werner Heisenberg", html)
        self.assertIn("Matrix Mechanics", html)

    def test_states_that_reach_the_truncation_are_refused(self):
        # |n> has sigma_X * sigma_P = (n + 1/2) hbar, but on the last level the matrices say less
        for n in range(4):
            state = [0j] * n + [1.0 + 0j] + [0j] * (4 - n)
            qho = QuantumHarmonicOscillator(n_states=5)
            self.assertAlmostEqual(UncertaintyPrinciple.verify_uncertainty(qho.X, qho.P, state)[1], n + 0.5)
        for size in (1, 2, 5):
            qho = QuantumHarmonicOscillator(n_states=size)
            with self.assertRaises(ValueError):
                UncertaintyPrinciple.verify_uncertainty(qho.X, qho.P, [0j] * (size - 1) + [1.0 + 0j])

    def test_states_need_not_be_normalized(self):
        qho = QuantumHarmonicOscillator(n_states=8)
        state = [1.0 + 0j, 2j, 0.5 + 0j] + [0j] * 5
        expected = UncertaintyPrinciple.verify_uncertainty(qho.X, qho.P, [c / math.sqrt(5.25) for c in state])
        for factor in (0.01, 1.0, 100.0):
            found = UncertaintyPrinciple.verify_uncertainty(qho.X, qho.P, [factor * c for c in state])
            self.assertTrue(found[0])
            self.assertAlmostEqual(found[1], expected[1])
        with self.assertRaises(ValueError):
            UncertaintyPrinciple.expectation_value(qho.X, [0j] * 8)
        with self.assertRaises(ValueError):
            UncertaintyPrinciple.expectation_value(qho.X, [1.0 + 0j] * 9)

    def test_checks_work_in_si_units(self):
        qho = QuantumHarmonicOscillator(n_states=4, m=9.1e-31, omega=1e16, hbar=H_BAR)
        ground_state = [1.0 + 0j, 0j, 0j, 0j]
        self.assertTrue(UncertaintyPrinciple.verify_uncertainty(qho.X, qho.P, ground_state, hbar=H_BAR)[0])
        self.assertFalse(UncertaintyPrinciple.verify_uncertainty(qho.X, qho.P, ground_state, hbar=1.1 * H_BAR)[0])
        self.assertTrue(qho.P.is_hermitian())
        self.assertFalse(qho.P.scale(1j).is_hermitian())

    def test_matrices_of_different_size_are_refused(self):
        small, large = ComplexMatrix.identity(2), ComplexMatrix.identity(3)
        for operation in (small.__add__, small.__sub__, small.__mul__, small.commutator):
            with self.assertRaises(ValueError):
                operation(large)
        with self.assertRaises(ValueError):
            ComplexMatrix(2, [[1j, 0j]])

    def test_truncated_commutator_has_no_trace(self):
        qho = QuantumHarmonicOscillator(n_states=6)
        comm = qho.X.commutator(qho.P)
        self.assertAlmostEqual(abs(comm.trace()), 0.0)
        self.assertAlmostEqual(comm.data[5][5].imag, -5.0)

    def test_heatmap_fits_its_canvas(self):
        vis = HeisenbergVisualizer()
        for size in (2, 5, 8, 12):
            qho = QuantumHarmonicOscillator(n_states=size)
            root = ElementTree.fromstring(vis.render_commutator_heatmap_svg(qho.X.commutator(qho.P)))
            for cell in root.iter("{http://www.w3.org/2000/svg}rect"):
                if cell.get("y"):
                    self.assertLessEqual(float(cell.get("y")) + float(cell.get("height")), vis.height)
        ElementTree.fromstring(vis.render_uncertainty_gaussian_svg())

if __name__ == "__main__":
    unittest.main()
