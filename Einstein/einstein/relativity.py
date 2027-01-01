import math
from dataclasses import dataclass
from typing import Iterator, List, Tuple

C_LIGHT = 299792458.0  # Speed of light in m/s
G_GRAV = 6.67430e-11   # Gravitational constant in m^3 / (kg * s^2)
M_SUN = 1.98847e30     # Solar mass in kg

@dataclass(frozen=True)
class FourVector:
    """Minkowski 4-vector x^mu = (ct, x, y, z)."""
    ct: float
    x: float
    y: float
    z: float

    def spacetime_interval(self) -> float:
        """Minkowski metric interval ds^2 = -(ct)^2 + x^2 + y^2 + z^2."""
        return -(self.ct**2) + (self.x**2) + (self.y**2) + (self.z**2)

class LorentzBoost:
    """Special Relativistic Lorentz transformation engine."""
    @staticmethod
    def gamma(v_over_c: float) -> float:
        beta = v_over_c
        if abs(beta) >= 1.0:
            raise ValueError("Relativistic speed parameter |v/c| must be strictly less than 1.")
        return 1.0 / math.sqrt(1.0 - beta**2)

    @classmethod
    def boost_x(cls, v4: FourVector, beta: float) -> FourVector:
        """Boost along x-axis: ct' = gamma*(ct - beta*x), x' = gamma*(x - beta*ct)."""
        g = cls.gamma(beta)
        new_ct = g * (v4.ct - beta * v4.x)
        new_x = g * (v4.x - beta * v4.ct)
        return FourVector(ct=new_ct, x=new_x, y=v4.y, z=v4.z)

    @classmethod
    def time_dilation(cls, proper_time_tau: float, beta: float) -> float:
        return cls.gamma(beta) * proper_time_tau

    @classmethod
    def length_contraction(cls, rest_length_l0: float, beta: float) -> float:
        return rest_length_l0 / cls.gamma(beta)

class RelativisticDynamics:
    """Relativistic 4-momentum and invariant mass relations."""
    @classmethod
    def momentum_energy(cls, rest_mass_m0: float, v: float, c: float = C_LIGHT) -> Tuple[float, float]:
        beta = v / c
        g = LorentzBoost.gamma(beta)
        p = g * rest_mass_m0 * v
        energy = g * rest_mass_m0 * (c**2)
        return p, energy

    @classmethod
    def verify_mass_shell(cls, rest_mass_m0: float, p: float, energy: float, c: float = C_LIGHT) -> float:
        """Verifies E^2 - (p*c)^2 = (m0 * c^2)^2."""
        lhs = energy**2 - (p * c)**2
        rhs = (rest_mass_m0 * (c**2))**2
        return abs(lhs - rhs)

class GeneralRelativityEngine:
    """General Relativistic spacetime geometry and geodesic solvers."""
    @staticmethod
    def schwarzschild_radius(mass_m: float, g_const: float = G_GRAV, c_light: float = C_LIGHT) -> float:
        """r_s = 2 * G * M / c^2."""
        return (2.0 * g_const * mass_m) / (c_light**2)

    @classmethod
    def perihelion_precession_per_revolution(
        cls,
        mass_m: float,
        semi_major_axis_a: float,
        eccentricity_e: float,
        g_const: float = G_GRAV,
        c_light: float = C_LIGHT,
    ) -> float:
        """
        Anomalous relativistic perihelion advance (Einstein 1915):
        delta_phi = 6 * pi * G * M / (c^2 * a * (1 - e^2)) in radians per revolution.
        """
        num = 6.0 * math.pi * g_const * mass_m
        denom = (c_light**2) * semi_major_axis_a * (1.0 - eccentricity_e**2)
        return num / denom

    @classmethod
    def gravitational_light_deflection(
        cls,
        mass_m: float,
        impact_parameter_r: float,
        g_const: float = G_GRAV,
        c_light: float = C_LIGHT,
    ) -> float:
        """Einstein light bending: delta_theta = 4 * G * M / (c^2 * R)."""
        return (4.0 * g_const * mass_m) / ((c_light**2) * impact_parameter_r)

    @classmethod
    def integrate_relativistic_orbit(
        cls,
        a: float = 1.0,
        e: float = 0.5,
        gr_perturbation_scale: float = 0.015,
        num_orbits: int = 3,
        steps_per_orbit: int = 720,
    ) -> List[Tuple[float, float, float, float]]:
        """
        Integrates the relativistic Binet orbit equation:
        d^2 u / dphi^2 + u = 1/p + 3 * (GM/c^2) * u^2
        with the classical 4th-order Runge-Kutta method, starting at perihelion.

        gr_perturbation_scale is GM/c^2 in the same unit of length as a; 0 gives the Kepler
        ellipse. Returns the points (phi, r, x, y). Raises ValueError if the orbit is not
        bound, or if the body falls into the central mass.
        """
        return [
            (phi, 1.0 / u, math.cos(phi) / u, math.sin(phi) / u)
            for phi, u, _ in cls._binet_steps(a, e, gr_perturbation_scale, num_orbits, steps_per_orbit)
        ]

    @classmethod
    def integrated_perihelion_advance(
        cls,
        a: float,
        e: float,
        gr_perturbation_scale: float,
        num_orbits: int = 5,
        steps_per_orbit: int = 3600,
    ) -> float:
        """
        Perihelion advance per revolution in radians, measured on the integrated orbit as the
        average angle between perihelia (where du/dphi falls through zero) minus 2 pi.
        """
        if e == 0.0:
            raise ValueError("A circular orbit has no perihelion.")
        if num_orbits < 1:
            raise ValueError("At least one orbit is needed.")
        # The advance adds to each revolution, so allow for two more than asked
        found = 0
        previous = None
        for phi, u, du in cls._binet_steps(a, e, gr_perturbation_scale, 2 * num_orbits + 2, steps_per_orbit):
            if previous is not None and previous[1] > 0.0 >= du:
                found += 1
                if found == num_orbits:
                    # du/dphi is smooth: one Newton step from the nearer side hits the zero
                    slope = (du - previous[1]) / (phi - previous[0])
                    estimate = phi - du / slope
                    return cls._refine_perihelion(
                        a, e, gr_perturbation_scale, previous, estimate
                    ) / num_orbits - 2.0 * math.pi
            previous = (phi, du, u)
        raise ValueError("The orbit does not return to perihelion.")

    @classmethod
    def _refine_perihelion(
        cls, a: float, e: float, scale: float, start: Tuple[float, float, float], estimate: float
    ) -> float:
        """Zero of du/dphi near estimate, integrating from start = (phi, du, u)."""
        phi, du, u = start
        for _ in range(4):
            u, du = cls._rk4_step(u, du, estimate - phi, 1.0 / (a * (1.0 - e**2)), scale)
            phi = estimate
            estimate -= du / (1.0 / (a * (1.0 - e**2)) - u + 3.0 * scale * u**2)
        return estimate

    @staticmethod
    def _rk4_step(u: float, du: float, h: float, inverse_p: float, scale: float) -> Tuple[float, float]:
        def acceleration(value: float) -> float:
            return inverse_p - value + 3.0 * scale * value**2

        k1_u, k1_v = du, acceleration(u)
        k2_u, k2_v = du + 0.5 * h * k1_v, acceleration(u + 0.5 * h * k1_u)
        k3_u, k3_v = du + 0.5 * h * k2_v, acceleration(u + 0.5 * h * k2_u)
        k4_u, k4_v = du + h * k3_v, acceleration(u + h * k3_u)
        return (
            u + h / 6.0 * (k1_u + 2.0 * k2_u + 2.0 * k3_u + k4_u),
            du + h / 6.0 * (k1_v + 2.0 * k2_v + 2.0 * k3_v + k4_v),
        )

    @classmethod
    def _binet_steps(
        cls, a: float, e: float, scale: float, num_orbits: int, steps_per_orbit: int
    ) -> Iterator[Tuple[float, float, float]]:
        """Yields (phi, u, du/dphi) at num_orbits * steps_per_orbit equally spaced angles."""
        if a <= 0.0 or not 0.0 <= e < 1.0:
            raise ValueError("A bound orbit needs a > 0 and 0 <= e < 1.")
        if scale < 0.0 or num_orbits < 0 or steps_per_orbit < 1:
            raise ValueError("The scale, the number of orbits, and the steps per orbit must not be negative.")
        inverse_p = 1.0 / (a * (1.0 - e**2))
        u, du = (1.0 + e) * inverse_p, 0.0  # At perihelion phi=0, u is maximal
        dphi = 2.0 * math.pi / steps_per_orbit
        for step in range(num_orbits * steps_per_orbit):
            if u <= 0.0:
                raise ValueError("The body escapes: this orbit is not bound.")
            if 2.0 * scale * u >= 1.0:
                raise ValueError("The body falls inside the Schwarzschild radius: this orbit is not bound.")
            yield step * dphi, u, du
            u, du = cls._rk4_step(u, du, dphi, inverse_p, scale)
