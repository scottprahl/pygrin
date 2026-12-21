"""Tests for pygrin."""

import pytest
import numpy as np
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


# Run the tests
if __name__ == "__main__":
    pytest.main()
