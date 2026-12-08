
import numpy as np
import pytest

from airfoillab.geometry.naca import generate_naca4


def test_naca0012_geometry():
    airfoil = generate_naca4("0012")

    assert airfoil["upper"].shape == (100, 2)
    assert airfoil["lower"].shape == (100, 2)

    # Symmetrical airfoil must have zero camber
    assert np.allclose(airfoil["camber"][:, 1], 0)


def test_naca0012_thickness():
    airfoil = generate_naca4("0012")

    upper = airfoil["upper"]
    lower = airfoil["lower"]

    thickness = upper[:, 1] - lower[:, 1]

    assert np.max(thickness) > 0.11
    assert np.max(thickness) < 0.13


def test_naca2412_camber():
    airfoil = generate_naca4("2412")

    camber = airfoil["camber"]

    assert np.isclose(np.max(camber[:, 1]), 0.02, atol=0.001)


def test_chord_scaling():
    airfoil = generate_naca4("0012", chord=2.0)

    assert np.isclose(airfoil["x"][-1], 2.0)


def test_invalid_designation():
    with pytest.raises(ValueError):
        generate_naca4("123")


def test_invalid_chord():
    with pytest.raises(ValueError):
        generate_naca4("0012", chord=-1)
