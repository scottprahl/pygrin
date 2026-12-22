"""Physics checks of pygrin against exact ray traces, not against stored pygrin output.

The reference is a meridional ray in the parabolic rod of Saleh & Teich, Fundamentals of
Photonics (1991), eq. 1.3-7, n^2 = n_0^2 (1 - g^2 r^2).  The quantity L = n cos(theta) is
constant along a ray, so r'' = (1/2L^2) d(n^2)/dr = -(n_0 g/L)^2 r and the path is a pure
sinusoid.  Snell's law applies at both flat faces.

pygrin is paraxial: scaling the heights and angles of a ray by eps must give a relative
error that falls as eps^2.
"""

import numpy as np
import pytest
import pygrin

physverify = pytest.importorskip("physverify")

EPS = np.array([0.2, 0.1, 0.05, 0.025, 0.0125])

# n_0, pitch, length
LENSES = [(1.608, 0.29, 5.37), (1.5, 0.12, 10.0), (1.6, 0.6, 8.0)]

pytestmark = pytest.mark.parametrize("n_0, pitch, length", LENSES)


def assert_order(errors, expected):
    """Require errors to shrink with EPS at the expected order."""
    result = physverify.check_order(EPS, errors, expected)
    assert result.status == "PASS", result.message


def assert_exact(steps, errors, floor=1e-12):
    """Require errors to be at round-off for every step."""
    result = physverify.check_exact(steps, errors, floor=floor)
    assert result.status == "EXACT", result.message


def exact_index(n_0, g, r):
    """Index of refraction from Saleh & Teich eq. 1.3-7."""
    return n_0 * np.sqrt(1 - (g * r) ** 2)


def exact_path(n_0, g, r_0, theta, z):
    """Height and slope at z of a ray starting inside the lens at (0, r_0)."""
    k = n_0 * g / (exact_index(n_0, g, r_0) * np.cos(theta))
    slope = np.tan(theta)
    r = r_0 * np.cos(k * z) + slope / k * np.sin(k * z)
    return r, -r_0 * k * np.sin(k * z) + slope * np.cos(k * z)


def exact_exit(n_0, g, length, r_0, theta_air):
    """Height at the back face and slope in air of a ray hitting the front face at r_0."""
    theta = np.arcsin(np.sin(theta_air) / exact_index(n_0, g, r_0))
    r, slope = exact_path(n_0, g, r_0, theta, length)
    return r, np.tan(np.arcsin(exact_index(n_0, g, r) * np.sin(np.arctan(slope))))


def exact_image(n_0, g, length, s, h, hits):
    """Distance from back face and height where two rays from the object (s, h) cross."""
    (r_1, m_1), (r_2, m_2) = [exact_exit(n_0, g, length, hit, np.arctan((h - hit) / s)) for hit in hits]
    distance = -(r_1 - r_2) / (m_1 - m_2)
    return distance, r_1 + m_1 * distance


def quarter_period(index, r_0, step=2e-3):
    """Distance to the axis for a ray starting parallel to it at r_0, by RK4 on r'' = d(n^2)/dr / 2L^2."""
    delta = 1e-5

    def deriv(y):
        slope = (index(y[0] + delta) ** 2 - index(y[0] - delta) ** 2) / (2 * delta)
        return np.array([y[1], slope / (2 * index(r_0) ** 2)])

    y, z = np.array([r_0, 0.0]), 0.0
    while True:
        k_1 = deriv(y)
        k_2 = deriv(y + step / 2 * k_1)
        k_3 = deriv(y + step / 2 * k_2)
        k_4 = deriv(y + step * k_3)
        y_next = y + step / 6 * (k_1 + 2 * k_2 + 2 * k_3 + k_4)
        if y_next[0] < 0:
            return z - y[0] / y[1]
        y, z = y_next, z + step


def test_parabolic_index(n_0, pitch, length):
    """The parabola and the exact profile first differ in the fourth order term."""
    g = pygrin.gradient(pitch, length)
    radii = EPS / g
    assert_order(pygrin.parabolic_profile_index(n_0, pitch, length, radii) - exact_index(n_0, g, radii), 4)


def test_meridional_curve(n_0, pitch, length):
    """The whole path inside the lens converges to the exact sinusoid."""
    g = pygrin.gradient(pitch, length)
    errors = []
    for eps in EPS:
        r_0, theta = 0.4 * eps / g, 0.5 * eps
        z, r = pygrin.meridional_curve(n_0, pitch, length, r_0, theta)
        errors.append(np.max(np.abs(r - exact_path(n_0, g, r_0, theta, z)[0])) * g / eps)
    assert_order(errors, 2)


def test_focal_lengths(n_0, pitch, length):
    """Collimated light focuses at BFL and FFL with an effective focal length EFL."""
    g = pygrin.gradient(pitch, length)
    rays = [(eps / g, *exact_exit(n_0, g, length, eps / g, 0)) for eps in EPS]

    assert_order([(length - r / slope - pygrin.BFL(n_0, pitch, length)) / length for _, r, slope in rays], 2)
    assert_order([(-r_0 / slope - pygrin.EFL(n_0, pitch, length)) / length for r_0, _, slope in rays], 2)
    # the lens is symmetric, so light arriving from the right gives the front focus
    assert_order([(r / slope - pygrin.FFL(n_0, pitch, length)) / length for _, r, slope in rays], 2)


@pytest.mark.parametrize("s_over_length", [-0.4, -3])
def test_imaging(n_0, pitch, length, s_over_length):
    """Two exact rays from an off-axis object cross at the image pygrin predicts."""
    g = pygrin.gradient(pitch, length)
    s = s_over_length * length
    distance, mag, end = [], [], []
    for eps in EPS:
        h, hits = 0.3 * eps / g, (0.5 * eps / g, -0.4 * eps / g)
        z_img, r_img = exact_image(n_0, g, length, s, h, hits)
        z, r = pygrin.full_meridional_curve(n_0, pitch, length, s, h, hits[0])
        distance.append((z_img - pygrin.image_distance(n_0, pitch, length, s)) / length)
        mag.append(r_img / h - pygrin.image_mag(n_0, pitch, length, s))
        end.append(np.hypot((z[-1] - length - z_img) / length, (r[-1] - r_img) / h))
    assert_order(distance, 2)
    assert_order(mag, 2)
    assert_order(end, 2)


def test_acceptance_angle(n_0, pitch, length):
    """The exact ray launched on axis at max_angle turns around at the lens edge."""
    g = pygrin.gradient(pitch, length)
    fractions = np.array([0.1, 0.2, 0.4, 0.5])
    # the path is tan(theta)/k sin(k z) with k = g/cos(theta), so its amplitude is sin(theta)/g
    errors = [np.sin(pygrin.max_angle(n_0, pitch, length, 2 * f / g)) / n_0 / f - 1 for f in fractions]
    assert_exact(fractions, errors)


def test_effective_aperture(n_0, pitch, length):
    """The exact ray entering at the effective radius turns around at the lens edge."""
    g = pygrin.gradient(pitch, length)
    a = 0.4 / g
    distances = np.array([0.1, 0.5, 2, 10]) / g
    errors = []
    for s in -distances:
        r_0, na = pygrin.effective_aperture(n_0, pitch, length, 2 * a, s)
        theta = np.arcsin(np.sin(np.arctan(-r_0 / s)) / exact_index(n_0, g, r_0))
        k = n_0 * g / (exact_index(n_0, g, r_0) * np.cos(theta))
        errors.append(np.hypot(r_0, np.tan(theta) / k) / a - 1)
        assert np.isclose(na, np.sin(np.arctan(-r_0 / s)))
    assert_exact(distances, errors)


def test_gaussian_image_ray_limit(n_0, pitch, length):
    """The image of a small waist approaches the ray image as (Rayleigh range)^2 or w_0^4."""
    s, wavelength = -length, 1e-3
    waists = EPS * np.sqrt(wavelength * length / np.pi)
    images = [pygrin.gaussian_image(n_0, pitch, length, s, w_0, wavelength) for w_0 in waists]
    mag = abs(pygrin.image_mag(n_0, pitch, length, s))
    assert_order([(d - pygrin.image_distance(n_0, pitch, length, s)) / length for d, _ in images], 4)
    assert_order([w / w_0 - mag for (_, w), w_0 in zip(images, waists)], 4)


def test_abcd(n_0, pitch, length):
    """ABCD matrices have unit determinant and compose along the axis."""
    steps = np.array([0.1, 0.3, 0.7, 1.0])
    start = pygrin.ABCD(n_0, pitch, length, 0.4 * length)
    matrices = [pygrin.ABCD(n_0, pitch, length, f * length) for f in steps]
    sums = [pygrin.ABCD(n_0, pitch, length, (f + 0.4) * length) for f in steps]

    assert_exact(steps, [np.linalg.det(m) - 1 for m in matrices])
    assert_exact(steps, [np.max(np.abs(start @ m - total)) for m, total in zip(matrices, sums)])


def test_sech_profile_with_substrate(n_0, pitch, length):
    """Rays reach the axis at pi/(2 alpha gamma), Gomez-Reino et al. (2002) eqs. 6.6 and 6.10."""
    g = pygrin.gradient(pitch, length)
    heights = np.array([0.1, 0.2, 0.4]) / g
    n_s = 1.0
    errors = []
    for h in heights:
        # a ray parallel to the axis has invariant l = n(h), with n from eq. 6.1
        l_sqr = n_s**2 + (n_0**2 - n_s**2) / np.cosh(g * h) ** 2
        gamma = np.sqrt(1 - n_s**2 / l_sqr)
        focus = quarter_period(lambda r: pygrin.hyperbolic_secant_profile_index(n_0, g, r, n_s=n_s), h)
        errors.append(focus * g * gamma / (np.pi / 2) - 1)
    assert_exact(heights, errors, floor=1e-6)


def test_sech_profile_has_no_aberration(n_0, pitch, length):
    """Every ray in a hyperbolic secant lens reaches the axis after a quarter period."""
    g = pygrin.gradient(pitch, length)
    heights = np.array([0.1, 0.2, 0.4]) / g
    focus = [quarter_period(lambda r: pygrin.hyperbolic_secant_profile_index(n_0, g, r), h) for h in heights]
    assert_exact(heights, np.array(focus) * g / (np.pi / 2) - 1, floor=1e-6)
