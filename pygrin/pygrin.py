# pylint: disable=invalid-name
# pylint: disable=too-many-arguments
# pylint: disable=consider-using-f-string
"""
Gradient Index lens calculations and plots.

More documentation at <https://pygrin.readthedocs.io>

Typical usage::

    >>> import pygrin

    >>> length = 7               # mm
    >>> diameter = 2             # mm
    >>> r = np.linspace(-1,1,11) # mm
    >>> n_0 = 1.48               # refractive index at r=0
    >>> theta_i = 0              # launch angle
    >>> pitch = 0.25             # quarter pitch lens

    >>> pygrin.plot_principal_planes(n_0, pitch, length, diameter)
    >>> for r_i in r:
    >>>     z,r = pygrin.meridional_curve(n_0, pitch, length, r_i, theta_i)
    >>>     plt.plot(z,r,color='blue')
    >>> plt.show()

Functions to locate focal points and cardinal points::

    >>> BFL(n_0, pitch, length)
    >>> EFL(n_0, pitch, length)
    >>> FFL(n_0, pitch, length)
    >>> NA(n_0, pitch, length, diameter)
    >>> cardinal_points(n_0, pitch, length)

Functions to find properties of GRIN lens::

    >>> gradient(pitch, length)
    >>> period(grad, length)
    >>> max_angle(n_0, pitch, length, diameter)
    >>> effective_aperture(n_0, pitch, length, diameter, s)
    >>> spot_radius(n_0, pitch, length, diameter, wavelength)
    >>> ABCD(n_0, pitch, length, z)
    >>> image_distance(n_0, pitch, length, s)
    >>> image_mag(n_0, pitch, length, s)

Functions for Gaussian beams::

    >>> gaussian_image(n_0, pitch, length, s, w_0, wavelength)
    >>> gaussian_mode_radius(n_0, pitch, length, wavelength)
    >>> gaussian_radius(n_0, pitch, length, z, w_0, wavelength, s)

Functions to determine refractive index profile::

    >>> hyperbolic_secant_profile_index(n_0, alpha, r, n_s)
    >>> parabolic_profile_index(n_0, pitch, length, r)

Functions to help raytrace through GRIN lens::

    >>> full_meridional_curve(n_0, pitch, length, z_obj, r_obj, r_lens)
    >>> meridional_curve(n_0, pitch, length, r_i, theta_i)
    >>> plot_principal_planes(n_0, pitch, length, diameter)
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import patches

__all__ = (
    "ABCD",
    "BFL",
    "EFL",
    "FFL",
    "NA",
    "cardinal_points",
    "effective_aperture",
    "full_meridional_curve",
    "gaussian_image",
    "gaussian_mode_radius",
    "gaussian_radius",
    "gradient",
    "hyperbolic_secant_profile_index",
    "image_distance",
    "image_mag",
    "max_angle",
    "meridional_curve",
    "parabolic_profile_index",
    "period",
    "plot_principal_planes",
    "spot_radius",
)


def gradient(pitch, length):
    """
    Gradient of a grin lens based on its pitch and length.

    Args:
        pitch: pitch or period of the lens [unitless]
        length: length of grin lens [mm]

    Returns:
        float: the gradient characterizing the index of refraction profile [1/mm]
    """
    return 2 * np.pi * pitch / length


def period(grad, length):
    """
    Period or pitch of a grin lens based on its gradient and length.

    Args:
        grad: geometric gradient of the lens [1/mm]
        length: length of grin lens [mm]

    Returns:
        float: the pitch or period of the grin lens [unitless]
    """
    return length * grad / (2 * np.pi)


def parabolic_profile_index(n_0, pitch, length, r):
    """
    Index of a parabolic grin lens at a particular radius.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        r: distance from center of lens [mm]

    Returns:
        float: the index of a parabolic grin lens at r [unitless]
    """
    return n_0 * (1 - 2 * (np.pi * pitch * r / length) ** 2)


def hyperbolic_secant_profile_index(n_0, alpha, r, n_s=0):
    """
    Index of a hyperbolic secant grin lens at a particular radius.

    The profile is n**2 = n_s**2 + (n_0**2 - n_s**2) * sech(alpha * r)**2, equation 6.1
    in Gomez-Reino, Perez, and Bao, Gradient-Index Optics, 2002.

    The default, n_s=0, is n_0 * sech(alpha * r), which focuses meridional rays without
    aberration.  It matches the parabolic profile near the axis when alpha equals
    the gradient of the parabolic lens.  When n_s is not zero, the focus depends on
    the height of the ray.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        alpha: gradient parameter of the profile [1/mm]
        r: distance from center of lens [mm]
        n_s: (optional) index of refraction far from the axis [unitless]

    Returns:
        float: the index of a hyperbolic secant grin lens at r [unitless]
    """
    return np.sqrt(n_s**2 + (n_0**2 - n_s**2) / np.cosh(alpha * r) ** 2)


def EFL(n_0, pitch, length):
    """
    Effective focal length of a grin lens.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]

    Returns:
        float: the effective focal length of the grin lens [mm]
    """
    return length / np.sin(2 * np.pi * pitch) / (2 * np.pi * pitch * n_0)


def FFL(n_0, pitch, length):
    """
    Front focal length of a grin lens.

    This is the position of the front focal point relative to the front face.  It is
    negative when the focal point is in front of the lens.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]

    Returns:
        float: the front focal length of the grin lens [mm]
    """
    return -length / np.tan(2 * np.pi * pitch) / (2 * np.pi * pitch * n_0)


def BFL(n_0, pitch, length):
    """
    Back focal length of a grin lens.

    This is the position of the back focal point relative to the front face, so it
    includes the length of the lens.  Subtract length to get the usual distance from
    the back face.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]

    Returns:
        float: the back focal length of the grin lens [mm]
    """
    return length + length / np.tan(2 * np.pi * pitch) / (2 * np.pi * pitch * n_0)


def max_angle(n_0, pitch, length, diameter):
    """
    Maximum acceptance angle of a grin lens in air.

    This is the half-angle of the cone of rays, entering at the center of the
    front face, that stay within the lens.  It is arcsin(NA), or pi/2 when the
    numerical aperture exceeds one.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        diameter: diameter of the lens [mm]

    Returns:
        float: the maximum acceptance angle of the lens in air [radians]
    """
    return np.arcsin(np.minimum(NA(n_0, pitch, length, diameter), 1))


def NA(n_0, pitch, length, diameter):
    """
    Numerical aperture of a grin lens in air.

    For a parabolic profile this is n_0 * gradient * radius.  See equation 1.3-16
    in Saleh and Teich, Fundamentals of Photonics, 1991.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        diameter: diameter of the lens [mm]

    Returns:
        float: the numerical aperture of the grin lens in air [unitless]
    """
    return n_0 * gradient(pitch, length) * diameter / 2


def ABCD(n_0, pitch, length, z):
    """
    ABCD matrix for meridional ray propagation.

    The matrix acts on the column vector (r, n_0 * sin(theta)) where r is the height of
    the ray and theta is its angle inside the lens.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        z: distance within lens from front surface [mm]

    Returns:
        array: the 2x2 ABCD matrix for meridional ray propagation
    """
    g = gradient(pitch, length)
    cos = np.cos(g * z)
    sin = np.sin(g * z)
    return np.array([[cos, sin / g / n_0], [-n_0 * g * sin, cos]])


def image_distance(n_0, pitch, length, s):
    """
    Image distance for an object.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        s: position of object relative to front face, negative in front of the lens [mm]

    Returns:
        float: position of image relative to back face, positive beyond the lens [mm]
    """
    g = gradient(pitch, length)
    numer = s * np.cos(2 * np.pi * pitch) - np.sin(2 * np.pi * pitch) / g / n_0
    denom = n_0 * g * s * np.sin(2 * np.pi * pitch) + np.cos(2 * np.pi * pitch)
    return numer / denom


def image_mag(n_0, pitch, length, s):
    """
    Transverse magnification of an object located at s.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        s: position of object relative to front face, negative in front of the lens [mm]

    Returns:
        float: the transverse magnification [unitless]
    """
    g = gradient(pitch, length)
    twopp = 2 * np.pi * pitch
    return 1 / (g * n_0 * s * np.sin(twopp) + np.cos(twopp))


def effective_aperture(n_0, pitch, length, diameter, s):
    """
    Usable aperture of a grin lens for an object on the axis.

    Rays that enter near the edge of the front face can hit the side of the lens.  This
    finds the largest height at which a ray from an on-axis object can enter and stay
    within the lens, and the numerical aperture of the cone of rays that does so.

    The lens is assumed to be long enough for rays to reach their greatest height, as is
    the case for NA().  A shorter lens may accept more light.  When the object touches the
    lens (s=0), the numerical aperture equals NA(), up to a maximum of one.

    This is exact for the index profile in equation 1.3-7 of Saleh and Teich,
    Fundamentals of Photonics, 1991.  The paraxial result is equation 3.89c in
    Gomez-Reino, Perez, and Bao, Gradient-Index Optics, 2002.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        diameter: diameter of the lens [mm]
        s: position of object relative to front face, negative in front of the lens [mm]

    Returns:
        float: radius of the usable part of the front face [mm]
        float: numerical aperture in air of the accepted cone [unitless]
    """
    a_sqr = (diameter / 2) ** 2
    s_sqr = np.square(s)
    # A ray entering at r with angle theta in air reaches the edge when
    # (n_0 * g)**2 * (a**2 - r**2) = sin(theta)**2 = r**2 / (r**2 + s**2),
    # which is x**2 + b * x - a**2 * s**2 = 0 for x = r**2
    b = s_sqr + 1 / (n_0 * gradient(pitch, length)) ** 2 - a_sqr
    root = (np.abs(b) + np.sqrt(b**2 + 4 * a_sqr * s_sqr)) / 2
    r_sqr = np.where(b > 0, a_sqr * s_sqr / root, root)
    sin_sqr = np.where(b > 0, a_sqr / (a_sqr + root), root / (root + s_sqr))
    return np.sqrt(r_sqr)[()], np.sqrt(sin_sqr)[()]


def spot_radius(n_0, pitch, length, diameter, wavelength):
    """
    Diffraction-limited spot radius for collimated light that fills a grin lens.

    This is the radius of the first dark ring of the Airy pattern at the back focal point,
    0.61 * wavelength * EFL / (diameter / 2).  For a quarter pitch lens it equals
    0.61 * wavelength / NA, equation 3.139 in Gomez-Reino, Perez, and Bao, Gradient-Index
    Optics, 2002.  It is paraxial and does not include aberrations.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        diameter: diameter of the lens [mm]
        wavelength: wavelength in vacuum [mm]

    Returns:
        float: radius of the first dark ring [mm]
    """
    return 0.61 * wavelength * np.abs(EFL(n_0, pitch, length)) / (diameter / 2)


def _gaussian_ray(w_0, wavelength, s):
    """
    Complex ray at the front face of a lens for a Gaussian beam with a waist at s.

    The height q and optical direction cosine p follow the same ABCD law as a real ray and
    the beam radius is abs(q).  See section 4.2 of Gomez-Reino, Perez, and Bao,
    Gradient-Index Optics, 2002.
    """
    p = 1j * wavelength / (np.pi * w_0)
    return w_0 - s * p, p


def gaussian_mode_radius(n_0, pitch, length, wavelength):
    """
    Radius of the Gaussian beam that does not change size inside a grin lens.

    This is equation 4.62 in Gomez-Reino, Perez, and Bao, Gradient-Index Optics, 2002.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        wavelength: wavelength in vacuum [mm]

    Returns:
        float: the 1/e**2 irradiance radius of the beam [mm]
    """
    return np.sqrt(wavelength / (np.pi * n_0 * gradient(pitch, length)))


def gaussian_radius(n_0, pitch, length, z, w_0, wavelength, s=0):
    """
    Radius of a Gaussian beam inside a grin lens.

    The beam is paraxial and is not clipped by the edge of the lens.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        z: distance within lens from front surface [mm]
        w_0: 1/e**2 irradiance radius of the waist of the incident beam [mm]
        wavelength: wavelength in vacuum [mm]
        s: (optional) position of waist relative to front face, negative in front of the lens [mm]

    Returns:
        float: the 1/e**2 irradiance radius of the beam at z [mm]
    """
    q, p = _gaussian_ray(w_0, wavelength, s)
    (A, B), _ = ABCD(n_0, pitch, length, z)
    return np.abs(A * q + B * p)


def gaussian_image(n_0, pitch, length, s, w_0, wavelength):
    """
    Waist of a Gaussian beam after passing through a grin lens.

    The location usually differs from image_distance(), which it approaches as w_0 becomes
    small.  The beam is paraxial and is not clipped by the edge of the lens.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        s: position of incident waist relative to front face, negative in front of the lens [mm]
        w_0: 1/e**2 irradiance radius of the waist of the incident beam [mm]
        wavelength: wavelength in vacuum [mm]

    Returns:
        float: position of waist relative to back face, positive beyond the lens [mm]
        float: the 1/e**2 irradiance radius of the waist [mm]
    """
    q, p = _gaussian_ray(w_0, wavelength, s)
    (A, B), (C, D) = ABCD(n_0, pitch, length, length)
    q, p = A * q + B * p, C * q + D * p
    # the beam radius abs(q + d * p) is smallest at this distance from the back face
    distance = -np.real(q * np.conj(p)) / np.abs(p) ** 2
    return distance, wavelength / (np.pi * np.abs(p))


def cardinal_points(n_0, pitch, length, offset=0):
    """
    Cardinal points of a grin lens relative to first surface.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        offset: float (optional)
            origin relative to first lens surface

    Returns:
        float: location of the front focal point [mm]
        float: location of the first lens surface [mm]
        float: location of the first principal plane [mm]
        float: location of the second principal plane [mm]
        float: location of the second lens surface [mm]
        float: location of the back focal point [mm]
    """
    efl = EFL(n_0, pitch, length)
    ffl = FFL(n_0, pitch, length)
    bfl = BFL(n_0, pitch, length)

    FF = offset + ffl
    FL = offset
    FPP = offset + ffl + efl
    SPP = offset + bfl - efl
    SL = offset + length
    BF = offset + bfl

    return FF, FL, FPP, SPP, SL, BF


def meridional_curve(n_0, pitch, length, r_i, theta_i, npoints=40):
    """
    Points on path of a ray passing through a grin lens.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        r_i: radial distance that ray hits grin lens [mm]
        theta_i: angle of ray just inside the front face [radians]
        npoints: integer
            number of points in the returned curve

    Returns:
        z: array
            axial points along the curve inside the grin lens [mm]
        r: array
            radial points along the curve inside the grin lens [mm]
    """
    z = np.linspace(0, length, npoints)
    V = np.array([r_i, n_0 * np.cos(np.pi / 2 - theta_i)])

    # there must be a better way to do this
    r = np.zeros(npoints)
    for i in range(npoints):
        abcd = ABCD(n_0, pitch, length, z[i])
        r[i], _ = np.dot(abcd, V)
    return z, r


def full_meridional_curve(n_0, pitch, length, z_obj, r_obj, r_lens, npoints=40):
    """
    Points on a path from an object to image through a GRIN lens.

    The light ray starts at (z_obj,r_obj) and hits the front surface of
    the front face of the GRIN lens at (0,r_lens).

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        z_obj: axial position of the object, negative in front of the lens [mm]
        r_obj: radius at which the ray leaves the object [mm]
        r_lens: radius at which the ray hits the lens [mm]
        npoints: integer
            (optional) number of points in the returned curve

    Returns:
        z: array
            axial points along path from object to image [mm]
        r: array
            radial points along path from object to image [mm]
    """
    if z_obj == 0:
        raise ValueError("z_obj must not be zero because the ray angle is undefined. Use meridional_curve().")

    # angle in air
    theta_i = np.arctan((r_obj - r_lens) / z_obj)

    # angle inside lens at front surface
    n_lens = parabolic_profile_index(n_0, pitch, length, r_lens)
    theta_lens = np.arcsin(np.sin(theta_i) / n_lens)

    z, r = meridional_curve(n_0, pitch, length, r_lens, theta_lens, npoints=npoints - 2)

    # insert point at top of object
    z = np.insert(z, 0, z_obj)
    r = np.insert(r, 0, r_obj)

    # append point at image of object
    z_img = image_distance(n_0, pitch, length, z_obj)
    mag = image_mag(n_0, pitch, length, z_obj)
    z = np.append(z, length + z_img)
    r = np.append(r, mag * r_obj)

    return z, r


def plot_principal_planes(n_0, pitch, length, diameter):
    """
    Draw a grin lens and its cardinal points on the current axes.

    Args:
        n_0: index of refraction at center of grin lens [unitless]
        pitch: pitch or period of the lens [unitless]
        length: axial length of the lens [mm]
        diameter: diameter of the lens [mm]
    """
    FF, FL, FPP, SPP, SL, BF = cardinal_points(n_0, pitch, length)
    radius = diameter / 2

    rect = patches.Rectangle((FL, -radius), length, diameter, lw=0, facecolor="lightgray", alpha=0.3)

    plt.gca().add_patch(rect)
    plt.plot([FL, SL], [0, 0], lw=0.5, color="black")

    if np.abs(FPP) < 10 * length:
        plt.plot([FPP, FPP], [-radius, radius], ":k")
        plt.annotate("H ", xy=(FPP, -radius), ha="right", fontsize=16)

    if np.abs(SPP) < 10 * length:
        plt.plot([SPP, SPP], [-radius, radius], ":k")
        plt.annotate(" H'", xy=(SPP, -radius), ha="left", fontsize=16)

    if np.abs(FF) < 10 * length:
        plt.scatter([FF], [0], s=50, color="black")
        plt.annotate("f ", xy=(FF, 0), ha="right", fontsize=16)

    if np.abs(BF) < 10 * length:
        plt.scatter([BF], [0], s=50, color="black")
        plt.annotate(" f'", xy=(BF, 0), ha="left", fontsize=16)

    plt.title(r"pitch=%.2f, n$_0$=%.3f" % (pitch, n_0))
