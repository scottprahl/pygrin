"""Tests for pygrin."""

import pytest
import numpy as np
import matplotlib.pyplot as plt
import pygrin

# Define some test cases
test_cases = [
    # Test case 1: Default offset
    (1.5, 0.1, 10.0, 0.0, (-14.603865748353549, 0.0, 3.4475050508922784, 6.552494949107722, 10.0, 24.60386574835355)),
    # Test case 2: Non-zero offset
    (1.5, 0.1, 10.0, 2.0, (-12.603865748353549, 2.0, 5.447505050892278, 8.552494949107722, 12.0, 26.60386574835355)),
    # Test case 3: Different values for n_0, pitch, and length
    (1.6, 0.2, 8.0, 1.0, (-0.2928143940846031, 1.0, 3.8908208674633746, 6.109179132536625, 9.0, 10.292814394084603)),
]


@pytest.mark.parametrize("n_0, pitch, length, offset, expected_values", test_cases)
def test_cardinal_points(n_0, pitch, length, offset, expected_values):
    """Calculate the cardinal points using the function."""
    result = pygrin.cardinal_points(n_0, pitch, length, offset)

    # Check if the calculated values match the expected values
    assert np.allclose(result, expected_values, rtol=1e-6)


# n_0, pitch, length, s (objects in front of the lens have s < 0)
imaging_cases = [
    (1.6, 0.10, 8.0, -40.0),  # real inverted image
    (1.6, 0.30, 8.0, -10.0),  # virtual image
    (1.5, 0.25, 10.0, -5.0),  # quarter pitch
    (1.5, 0.50, 10.0, -5.0),  # half pitch
]


@pytest.mark.parametrize("n_0, pitch, length, s", imaging_cases)
def test_image_mag_matches_abcd(n_0, pitch, length, s):
    """Magnification and image distance agree with the ABCD system matrix."""
    v = pygrin.image_distance(n_0, pitch, length, s)
    to_lens = np.array([[1, -s], [0, 1]])
    to_image = np.array([[1, v], [0, 1]])
    system = to_image @ pygrin.ABCD(n_0, pitch, length, length) @ to_lens

    assert np.isclose(system[0, 1], 0, atol=1e-9)
    assert np.isclose(pygrin.image_mag(n_0, pitch, length, s), system[0, 0])


def test_image_mag_vanishing_lens():
    """A lens with almost no power leaves the object unchanged."""
    assert np.isclose(pygrin.image_mag(1.5, 1e-6, 10.0, -5.0), 1)


@pytest.mark.parametrize("n_0, pitch, length, s", imaging_cases)
@pytest.mark.parametrize("r_lens", [-0.01, 0.0, 0.02])
def test_full_meridional_curve(n_0, pitch, length, s, r_lens):
    """Path runs object, front face, back face, image and is straight in air."""
    r_obj = 0.01
    npoints = 40
    z, r = pygrin.full_meridional_curve(n_0, pitch, length, s, r_obj, r_lens, npoints=npoints)
    z_img = length + pygrin.image_distance(n_0, pitch, length, s)

    assert len(z) == len(r) == npoints
    assert np.allclose(z[[0, 1, -2, -1]], [s, 0, length, z_img])
    assert np.allclose(r[:2], [r_obj, r_lens])

    # follow the paraxial ray leaving the lens to the image plane
    ray = np.array([r_lens, (r_lens - r_obj) / -s])
    r_exit, slope = pygrin.ABCD(n_0, pitch, length, length) @ ray
    assert np.isclose(r[-2], r_exit, atol=1e-6)
    assert np.isclose(r[-1], r_exit + slope * (z_img - length), atol=1e-6)


def test_period_inverts_gradient():
    """Period recovers the pitch, and a quarter pitch lens has g*length=pi/2."""
    assert np.isclose(pygrin.period(pygrin.gradient(0.29, 5.37), 5.37), 0.29)
    assert np.isclose(pygrin.period(np.pi / 2 / 8.0, 8.0), 0.25)


def test_hyperbolic_secant_profile_index():
    """Index is n_0 on axis, symmetric, decreasing, and parabolic near the axis."""
    n_0, alpha = 1.6, 0.3
    index = pygrin.hyperbolic_secant_profile_index(n_0, alpha, np.linspace(0, 5, 20))

    assert np.isclose(index[0], n_0)
    assert np.all(np.diff(index) < 0)
    assert np.isclose(
        pygrin.hyperbolic_secant_profile_index(n_0, alpha, 0.1),
        pygrin.parabolic_profile_index(n_0, pygrin.period(alpha, 5), 5, 0.1),
        rtol=1e-6,
    )
    assert np.isclose(
        pygrin.hyperbolic_secant_profile_index(n_0, alpha, -2),
        pygrin.hyperbolic_secant_profile_index(n_0, alpha, 2),
    )


def test_hyperbolic_secant_substrate_index():
    """Index falls from n_0 on axis to n_s far away, and is their rms where sech^2 is 1/2."""
    n_0, alpha, n_s = 1.6, 0.3, 1.5
    r_half = np.arccosh(np.sqrt(2)) / alpha
    index = pygrin.hyperbolic_secant_profile_index(n_0, alpha, np.array([0, r_half, 100]), n_s=n_s)

    assert np.allclose(index, [n_0, np.sqrt((n_0**2 + n_s**2) / 2), n_s])


def test_acceptance_near_catalog():
    """NA and full acceptance angle are close to the Melles Griot lens in the README."""
    n_0, length, diameter = 1.608, 5.37, 1.8
    pitch = pygrin.period(0.339, length)

    assert np.isclose(pygrin.NA(n_0, pitch, length, diameter), 0.46, atol=0.04)
    full_angle = np.degrees(2 * pygrin.max_angle(n_0, pitch, length, diameter))
    assert np.isclose(full_angle, 55, atol=4)


def test_marginal_ray_grazes_edge():
    """A ray entering on axis at the acceptance angle just reaches the lens edge."""
    n_0, pitch, length, diameter = 1.6, 0.25, 8.0, 2.0
    theta_air = pygrin.max_angle(n_0, pitch, length, diameter)
    theta_lens = np.arcsin(np.sin(theta_air) / n_0)
    _, r = pygrin.meridional_curve(n_0, pitch, length, 0, theta_lens)

    assert np.isclose(np.sin(theta_air), pygrin.NA(n_0, pitch, length, diameter))
    assert np.isclose(np.max(r), diameter / 2)


def test_max_angle_is_capped():
    """Every ray in air is accepted when the numerical aperture exceeds one."""
    assert pygrin.NA(1.6, 0.25, 8.0, 8.0) > 1
    assert np.isclose(pygrin.max_angle(1.6, 0.25, 8.0, 8.0), np.pi / 2)


def test_effective_aperture_limits():
    """Aperture matches NA for an object on the face and the full lens for a distant one."""
    lens = (1.6, 0.25, 8.0)
    radius, na = pygrin.effective_aperture(*lens, 2.0, 0)
    assert np.isclose(radius, 0)
    assert np.isclose(na, pygrin.NA(*lens, 2.0))

    radius, na = pygrin.effective_aperture(*lens, 2.0, -1e6)
    assert np.isclose(radius, 1)
    assert np.isclose(na, 1e-6)

    # numerical aperture is limited to one when the gradient is strong
    assert np.isclose(pygrin.effective_aperture(*lens, 8.0, 0)[1], 1)


def test_effective_aperture_paraxial():
    """A thin lens agrees with Gomez-Reino et al. (2002) eq. 3.89c."""
    n_0, pitch, length, diameter = 1.6, 0.25, 8.0, 0.002
    s = -np.array([1.0, 3.0, 20.0])
    slope = n_0 * pygrin.gradient(pitch, length) * np.abs(s)
    expected = diameter / 2 * slope / np.sqrt(1 + slope**2)
    assert np.allclose(pygrin.effective_aperture(n_0, pitch, length, diameter, s)[0], expected, rtol=1e-6)


def test_spot_radius_book_example():
    """Quarter pitch lens in Gomez-Reino et al. (2002) p. 77 has a 1.67 micron spot."""
    n_0, length, diameter, wavelength = 1.591, np.pi / 2 / 0.199, 3.0, 1.3e-3
    radius = pygrin.spot_radius(n_0, 0.25, length, diameter, wavelength)
    assert np.isclose(radius, 1.67e-3, atol=5e-6)
    assert np.isclose(radius, 0.61 * wavelength / pygrin.NA(n_0, 0.25, length, diameter))


@pytest.mark.parametrize("pitch", [0.15, 0.25, 0.7])
def test_spot_radius_is_dark_ring(pitch):
    """The diffraction integral of the converging cone vanishes at the spot radius."""
    n_0, length, diameter, wavelength = 1.6, 8.0, 0.1, 0.633e-3
    # slope in air of the ray that enters parallel to the axis at the edge of the lens
    slope = abs(pygrin.ABCD(n_0, pitch, length, length)[1, 0]) * diameter / 2
    x = 2 * np.pi / wavelength * slope * pygrin.spot_radius(n_0, pitch, length, diameter, wavelength)
    # the field is proportional to J_1(x) / x
    t = (np.arange(200) + 0.5) * np.pi / 200
    assert abs(np.mean(np.cos(t - x * np.sin(t)))) < 1e-3


# n_0, pitch, length, s, w_0, wavelength
beams = [
    (1.6, 0.25, 8.0, 0.0, 0.005, 1.55e-3),
    (1.6, 0.23, 8.0, -2.0, 0.3, 0.633e-3),
    (1.5, 0.40, 10.0, -5.0, 0.03, 0.633e-3),
]


def test_gaussian_mode_radius():
    """Mode radius follows eq. 4.62 and a beam of that size does not change."""
    n_0, length, wavelength = 1.591, 5.0, 1.3e-3
    pitch = pygrin.period(0.199, length)
    w_m = pygrin.gaussian_mode_radius(n_0, pitch, length, wavelength)
    assert np.isclose(w_m, 0.03615, atol=1e-5)

    z = np.linspace(0, length, 11)
    assert np.allclose(pygrin.gaussian_radius(n_0, pitch, length, z, w_m, wavelength), w_m)


@pytest.mark.parametrize("n_0, pitch, length, s, w_0, wavelength", beams)
def test_gaussian_beam_matches_at_faces(n_0, pitch, length, s, w_0, wavelength):
    """Radius inside the lens joins free space beams with waists on either side."""

    def free_space(waist, distance):
        return waist * np.sqrt(1 + (wavelength * distance / (np.pi * waist**2)) ** 2)

    front, back = pygrin.gaussian_radius(n_0, pitch, length, np.array([0, length]), w_0, wavelength, s)
    distance, waist = pygrin.gaussian_image(n_0, pitch, length, s, w_0, wavelength)
    assert np.isclose(front, free_space(w_0, s))
    assert np.isclose(back, free_space(waist, distance))


@pytest.mark.parametrize("n_0, pitch, length, _s, w_0, wavelength", beams)
def test_gaussian_working_distance(n_0, pitch, length, _s, w_0, wavelength):
    """Waist position agrees with Gomez-Reino et al. (2002) eq. 4.71 for a waist on the face."""
    g = pygrin.gradient(pitch, length)
    z_r_sqr = (np.pi * n_0 * w_0**2 / wavelength) ** 2
    h_a, dh_a = np.sin(g * length) / g, np.cos(g * length)
    h_f, dh_f = np.cos(g * length), -g * np.sin(g * length)
    expected = -(h_f * dh_f * z_r_sqr + h_a * dh_a) / (n_0 * (dh_f**2 * z_r_sqr + dh_a**2))
    distance, _ = pygrin.gaussian_image(n_0, pitch, length, 0, w_0, wavelength)
    assert np.isclose(distance, expected, atol=1e-12)


def test_gaussian_wide_beam_focuses_at_bfl():
    """A nearly collimated beam has its waist at the back focal point."""
    n_0, pitch, length = 1.6, 0.2, 8.0
    distance, _ = pygrin.gaussian_image(n_0, pitch, length, -10, 5, 0.633e-3)
    assert np.isclose(distance, pygrin.BFL(n_0, pitch, length) - length, rtol=1e-6)


@pytest.fixture(name="axes")
def fixture_axes():
    """Provide a clean non-interactive figure and close it afterwards."""
    plt.switch_backend("Agg")
    plt.figure()
    yield plt.gca
    plt.close("all")


def test_plot_principal_planes(axes):
    """Lens outline, principal planes, and focal points are drawn in place."""
    n_0, pitch, length, diameter = 1.6, 0.2, 8.0, 2.0
    FF, FL, FPP, SPP, _, BF = pygrin.cardinal_points(n_0, pitch, length)
    pygrin.plot_principal_planes(n_0, pitch, length, diameter)
    ax = axes()

    lens = ax.patches[0]
    assert np.allclose([*lens.get_xy(), lens.get_width(), lens.get_height()], [FL, -1, length, diameter])
    assert np.allclose([line.get_xdata()[0] for line in ax.lines], [FL, FPP, SPP])
    assert np.allclose([dots.get_offsets()[0] for dots in ax.collections], [[FF, 0], [BF, 0]])
    assert [text.get_text().strip() for text in ax.texts] == ["H", "H'", "f", "f'"]


def test_plot_principal_planes_afocal(axes):
    """Cardinal points of a half pitch lens are at infinity and not drawn."""
    pygrin.plot_principal_planes(1.6, 0.5, 8.0, 2.0)
    ax = axes()

    assert len(ax.patches) == 1
    assert len(ax.lines) == 1
    assert len(ax.collections) == 0
    assert len(ax.texts) == 0


def test_plot_principal_planes_uses_current_axes(axes):
    """The lens is drawn on the selected subplot without adding axes."""
    _, (left, right) = plt.subplots(1, 2)
    plt.sca(right)
    pygrin.plot_principal_planes(1.6, 0.2, 8.0, 2.0)

    assert axes() is right
    assert len(right.figure.axes) == 2
    assert len(right.patches) == 1
    assert len(left.patches) == 0


def test_full_meridional_curve_object_on_face():
    """An object touching the lens does not determine the angle of the ray."""
    with pytest.raises(ValueError, match="z_obj"):
        pygrin.full_meridional_curve(1.6, 0.2, 8.0, 0, 0.1, 0.1)


# Run the tests
if __name__ == "__main__":
    pytest.main()
