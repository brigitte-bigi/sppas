"""
:filename: tests.calculus.test_geometry.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Tests for geometry calculus

.. _This file is part of SPPAS: https://sppas.org/
..
    -------------------------------------------------------------------------

     ######   ########   ########      ###      ######
    ##    ##  ##     ##  ##     ##    ## ##    ##    ##     the automatic
    ##        ##     ##  ##     ##   ##   ##   ##            annotation
     ######   ########   ########   ##     ##   ######        and
          ##  ##         ##         #########        ##        analysis
    ##    ##  ##         ##         ##     ##  ##    ##         of speech
     ######   ##         ##         ##     ##   ######

    Copyright (C) 2011-2026  Brigitte Bigi, CNRS
    Laboratoire Parole et Langage, Aix-en-Provence, France

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU Affero General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU Affero General Public License for more details.

    You should have received a copy of the GNU Affero General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.

    This banner notice must not be removed.

    -------------------------------------------------------------------------

"""

import unittest
import random
import math

from sppas.src.calculus.geometry.distances import squared_euclidian
from sppas.src.calculus.geometry.distances import euclidian
from sppas.src.calculus.geometry.distances import manathan
from sppas.src.calculus.geometry.distances import minkowski
from sppas.src.calculus.geometry.distances import chi_squared
from sppas.src.calculus.geometry.distances import mahalanobis
from sppas.src.calculus.geometry.circle import observed_angle
from sppas.src.calculus.geometry.linear_fct import slope, intercept, slope_intercept
from sppas.src.calculus.geometry.linear_fct import reflect_point, reflect_point_from_points, ylinear_fct
from sppas.src.calculus.geometry.linear_fct import linear_fct
from sppas.src.calculus.geometry.linear_fct import linear_values
from sppas.src.calculus.calculusexc import VectorsError

# ---------------------------------------------------------------------------


def random_vectors(size):
    x = [random.randint(0, 100) for i in range(size)]
    y = [random.randint(0, 100) for i in range(size)]
    return x, y

# ---------------------------------------------------------------------------


class TestGeometryLinearFct(unittest.TestCase):

    def test_slope_intercept(self):
        """Returns the slope and the intercept."""

        a, b = slope_intercept(p1=(1, 1), p2=(3, 3))
        self.assertEqual(a, 1.)
        self.assertEqual(b, 0.)

        a, b = slope_intercept(p1=(1, 1), p2=(30., 30.))
        self.assertEqual(a, 1.)
        self.assertEqual(b, 0.)

        a, b = slope_intercept(p1=(1, 2), p2=(2., 3.))
        self.assertEqual(a, 1.)
        self.assertEqual(b, 1.)

        # errors
        with self.assertRaises(Exception):
            slope_intercept(p1=("a", "b"), p2=(30., 30.))

        a, b = slope_intercept(p1=(1, 1), p2=(1, 1))
        self.assertEqual(a, 0.)
        self.assertEqual(b, 1.)

    # -----------------------------------------------------------------------

    def test_linear_fct(self):
        """Return f(x) of the linear function f(x) = ax + b."""

        y = linear_fct(2, 1., 0.)
        self.assertEqual(y, 2.)

        y = linear_fct(2, 1., 2.)
        self.assertEqual(y, 4.)

    # -----------------------------------------------------------------------

    def test_linear_values(self):
        """Estimate the values between 2 points, step-by-step."""

        y_values = linear_values(2, p1=(2, 2), p2=(8., 8.))
        self.assertEqual(len(y_values), 4)
        self.assertEqual(y_values[0], 2.)
        self.assertEqual(y_values[1], 4.)
        self.assertEqual(y_values[2], 6.)
        self.assertEqual(y_values[3], 8.)

        y_values = linear_values(2.5, p1=(2, 2), p2=(8., 8.))
        self.assertEqual(len(y_values), 4)
        self.assertEqual(y_values[0], 2.)   # p1. x=2
        self.assertEqual(y_values[1], 4.5)  # p1+delta, x=4.5
        self.assertEqual(y_values[2], 7.)   # p2+delta, x=7
        self.assertEqual(y_values[3], 8.)   # p2. x=8.

        y_values = linear_values(0.01, p1=(0, 0), p2=(1., 1.))
        self.assertEqual(len(y_values), 101)
        self.assertEqual(y_values[100], 1.)

        y_values = linear_values(0.01, p1=(0, 0), p2=(20000., 20000.))
        self.assertEqual(len(y_values), 2000001)
        self.assertEqual(y_values[200000], 2000.)

# ---------------------------------------------------------------------------


class TestGeometryDistances(unittest.TestCase):

    def setUp(self):
        self.x = (1.0, 0.0)
        self.y = (0.0, 1.0)
        self.z = (1.0, 0.0, 1.0)

    def test_euclidian(self):
        self.assertEqual(round(euclidian(self.x, self.y), 3), 1.414)
        with self.assertRaises(VectorsError):
            euclidian(self.x, self.z)

    def test_squared_euclidian(self):
        self.assertEqual(squared_euclidian(self.x, self.y), 2.0)
        with self.assertRaises(VectorsError):
            squared_euclidian(self.x, self.z)

    def test_manathan(self):
        self.assertEqual(manathan(self.x, self.y), 2.0)
        with self.assertRaises(VectorsError):
            manathan(self.x, self.z)

    def test_minkowski(self):
        self.assertEqual(round(minkowski(self.x, self.y), 3), 1.414)
        with self.assertRaises(VectorsError):
            minkowski(self.x, self.z)

    def test_chi_squared(self):
        self.assertEqual(round(chi_squared(self.x, self.y), 3), 1.414)
        with self.assertRaises(VectorsError):
            chi_squared(self.x, self.z)

    def test_mahalanobis(self):
        cov = [[1.0, 0.0], [0.0, 1.0]]
        self.assertEqual(round(mahalanobis(self.x, self.y, cov), 3), 1.414)
        with self.assertRaises(VectorsError):
            mahalanobis(self.x, self.z, cov)

    # -----------------------------------------------------------------------

    def test_mahalanobis_correlated_formants(self):
      """Compare Mahalanobis and Euclidean distances on correlated F1/F2 formants.

      Simulates two correlated acoustic features (F1/F2). Because the covariance
      matrix encodes higher variance and correlation between dimensions, the
      Mahalanobis distance must be smaller than the Euclidean one.

      """
      x = (500, 1500)
      y = (600, 1700)
      covariance = [
        [10000, 2500],
        [2500, 90000]
      ]
      d_mahalanobis = mahalanobis(x, y, covariance)
      d_euclid = euclidian(x, y)
      self.assertLess(d_mahalanobis, d_euclid)

    # -----------------------------------------------------------------------

    def test_mahalanobis_outlier_filtering(self):
        """Simulate vowel class filtering using Mahalanobis distance with 3-sigma threshold."""
        from statistics import mean

        # Vowel tokens: (duration, F1, F2)
        tokens = [
            (0.10, 380, 2100),
            (0.12, 395, 2150),
            (0.11, 390, 2200),
            (0.09, 400, 2180),
            (0.10, 385, 2170)
        ]
        outlier = (0.25, 390, 2600)
        all_data = tokens + [outlier]

        # Mean of the non-outlier tokens
        mu = tuple(mean(vals) for vals in zip(*tokens))

        # Diagonal covariance matrix (manually estimated)
        covariance = [
            [0.0001, 0.0, 0.0],
            [0.0, 100.0, 0.0],
            [0.0, 0.0, 10000.0]
        ]

        threshold = 3.0
        for i, obs in enumerate(all_data):
            d = mahalanobis(obs, mu, covariance)
            if i < 5:
                self.assertLess(d, threshold)
            else:
                self.assertGreater(d, threshold)

# ---------------------------------------------------------------------------


class TestGeometryLines(unittest.TestCase):
    """The functions on lines which are not only y = x."""

    def test_slope_and_intercept(self):
        for p1, p2, a, b in (((1, 5), (3, 1), -2., 7.), ((0., 2.), (4., 2.), 0., 2.), ((-1, 0), (1, 1), 0.5, 0.5)):
            self.assertEqual(a, slope(p1, p2))
            self.assertEqual(b, intercept(p1, p2))
            self.assertEqual((a, b), slope_intercept(p1, p2))
            self.assertEqual((a, b), slope_intercept(p2, p1))

    # -----------------------------------------------------------------------

    def test_vertical_line(self):
        self.assertEqual(0., slope((2, 1), (2, 5)))
        self.assertEqual(5., intercept((2, 1), (2, 5)))

    # -----------------------------------------------------------------------

    def test_ylinear_fct(self):
        self.assertEqual(3., ylinear_fct(1, -2, 7))
        self.assertEqual(1., linear_fct(3, -2, 7))
        with self.assertRaises(ZeroDivisionError):
            ylinear_fct(1, 0, 7)

    # -----------------------------------------------------------------------

    def test_reflect_point(self):
        self.assertEqual((2., 5.), reflect_point(5, 2, 1., 0.))
        self.assertEqual((5., 0.), reflect_point(5, 2, 0., 1.))
        self.assertEqual((1., 2.), reflect_point(1, 2, 1., 1.))
        self.assertEqual((2., 2.), reflect_point(5, -1, 1., -3.))
        x, y = reflect_point(3, 0, 2., -1.)
        self.assertAlmostEqual(-1., x)
        self.assertAlmostEqual(2., y)

    # -----------------------------------------------------------------------

    def test_reflect_point_from_points(self):
        # vertical, horizontal and oblique axes
        self.assertEqual((-1., 2.), reflect_point_from_points(5, 2, 2, 0, 2, 9))
        self.assertEqual((5., 0.), reflect_point_from_points(5, 2, 0, 1, 7, 1))
        x, y = reflect_point_from_points(3, 0, 1, 1, 3, 5)
        self.assertAlmostEqual(-1., x)
        self.assertAlmostEqual(2., y)
        with self.assertRaises(ZeroDivisionError):
            reflect_point_from_points(5, 2, 1, 1, 1, 1)

    # -----------------------------------------------------------------------

    def test_linear_values_number(self):
        """The rounding errors of the division never add a value."""
        for delta in (0.001, 0.005, 0.01, 0.02, 0.1, 0.3, 0.7):
            for n in range(1, 120):
                for x1 in (0., 0.13):
                    values = linear_values(delta, (x1, 0.), (round(x1 + (n * delta), 6), n))
                    self.assertEqual(n + 1, len(values), (delta, n, x1))
                    self.assertEqual([0., n], [values[0], values[-1]])

    # -----------------------------------------------------------------------

    def test_linear_values_with_a_rest(self):
        self.assertEqual([1., 1.2, 1.4, 1.5], linear_values(0.2, (0, 1), (0.5, 1.5)))
        self.assertEqual([0., 1.], linear_values(100., (0, 0), (1, 1)))

    # -----------------------------------------------------------------------

    def test_linear_values_rounded(self):
        self.assertEqual([0., 0.333, 0.667, 1.], linear_values(1, (0, 0), (3, 1), rounded=3))
        self.assertEqual([0., 0.333333, 0.666667, 1.], linear_values(1, (0, 0), (3, 1)))
        # only the values are rounded, not the steps
        self.assertEqual([0., 2., 5., 8., 10.], linear_values(0.1, (0, 0), (0.4, 10), rounded=0))

    # -----------------------------------------------------------------------

    def test_linear_values_same_x(self):
        self.assertEqual([5.], linear_values(1, (3, 3), (3, 5)))

    # -----------------------------------------------------------------------

    def test_linear_values_direction(self):
        self.assertEqual([3., 2., 1., 0.], linear_values(-1, (3, 3), (0, 0)))
        for delta, p1, p2 in ((1, (3, 3), (0, 0)), (-1, (0, 0), (3, 3)), (0, (0, 0), (3, 3))):
            with self.assertRaises(ValueError) as e:
                linear_values(delta, p1, p2)
            self.assertIn("goes from", str(e.exception))

# ---------------------------------------------------------------------------


class TestObservedAngle(unittest.TestCase):
    """The angle of S0-S1, with the y-axis which goes down."""

    def test_angles(self):
        expected = {(10, 0): 0, (10, -10): 45, (0, -10): 90, (-10, -10): 135,
                    (-10, 0): -180, (-10, 10): -135, (0, 10): -90, (10, 10): -45}
        for x, y in expected:
            for x0, y0 in ((0, 0), (15, 27)):
                self.assertEqual(expected[(x, y)], observed_angle((x0, y0), (x0 + x, y0 + y)), (x, y))

    # -----------------------------------------------------------------------

    def test_rounded_angles(self):
        """The angle is the closest integer."""
        for x, y, expected in ((3, -10, 73), (-3, -10, 107), (-3, 10, -107), (3, 10, -73)):
            angle = observed_angle((0, 0), (x, y))
            self.assertEqual(expected, angle)
            self.assertIsInstance(angle, int)
        for angle in (30.7, 120.3, 120.7, -30.7, -120.3, -120.7):
            x = 100000. * math.cos(math.radians(angle))
            y = -100000. * math.sin(math.radians(angle))
            self.assertEqual(round(angle), observed_angle((0, 0), (x, y)))

    # -----------------------------------------------------------------------

    def test_every_angle(self):
        for angle in range(-179, 180):
            if angle != 0:
                x = 100000. * math.cos(math.radians(angle))
                y = -100000. * math.sin(math.radians(angle))
                self.assertEqual(angle, observed_angle((0, 0), (x, y)))

    # -----------------------------------------------------------------------

    def test_errors(self):
        with self.assertRaises(VectorsError):
            observed_angle((0, 0), (1, 1, 1))
        with self.assertRaises(ZeroDivisionError):
            observed_angle((1, 1), (1, 1))

# ---------------------------------------------------------------------------


class TestDistancesAxioms(unittest.TestCase):
    """d(x,x) = 0, d(x,y) = d(y,x) and d(x,z) <= d(x,y) + d(y,z)."""

    COVARIANCE = [[2., 0.5, 0.1], [0.5, 1., 0.2], [0.1, 0.2, 3.]]

    def setUp(self):
        self.distances = {
            "manathan": manathan,
            "euclidian": euclidian,
            "minkowski1": lambda x, y: minkowski(x, y, 1),
            "minkowski3": lambda x, y: minkowski(x, y, 3),
            "chi_squared": chi_squared,
            "mahalanobis": lambda x, y: mahalanobis(x, y, self.COVARIANCE)
        }
        self.vectors = ((0., 0., 0.), (1., 0., 2.), (0., 3., 1.), (2., 5., 0.))
        self.positive_vectors = ((1., 1., 1.), (1., 4., 2.), (6., 3., 1.), (2., 5., 9.))

    # -----------------------------------------------------------------------

    def test_axioms(self):
        for name in self.distances:
            function = self.distances[name]
            with self.subTest(name=name):
                vectors = self.vectors
                if name == "chi_squared":
                    vectors = self.positive_vectors
                for x in vectors:
                    self.assertEqual(0., function(x, x))
                    for y in vectors:
                        self.assertAlmostEqual(function(x, y), function(y, x))
                        if x != y:
                            self.assertGreater(function(x, y), 0.)
                        for z in vectors:
                            self.assertLessEqual(function(x, z), function(x, y) + function(y, z) + 0.000001)

    # -----------------------------------------------------------------------

    def test_values(self):
        x, y = (1., 5., 2.), (4., 1., 2.)
        self.assertEqual(7., manathan(x, y))
        self.assertEqual(25., squared_euclidian(x, y))
        self.assertEqual(5., euclidian(x, y))
        self.assertAlmostEqual(7., minkowski(x, y, 1))
        self.assertAlmostEqual(5., minkowski(x, y))
        self.assertAlmostEqual((27. + 64.) ** (1. / 3.), minkowski(x, y, p=3))
        self.assertAlmostEqual((9. / 5. + 16. / 6.) ** 0.5, chi_squared(x, y))
        for x, y in (((1., 2.), (-1., 2.)), ((0., 1.), (0., 2.))):
            with self.assertRaises(ZeroDivisionError):
                chi_squared(x, y)

    # -----------------------------------------------------------------------

    def test_mahalanobis_values(self):
        # diagonal matrix: each difference is divided by the variance
        self.assertAlmostEqual((9. / 9. + 16. / 4.) ** 0.5, mahalanobis((1, 5), (4, 1), [[9, 0], [0, 4]]))
        # the inverse of [[2, 1], [1, 2]] is [[2, -1], [-1, 2]] / 3
        self.assertAlmostEqual((38. / 3.) ** 0.5, mahalanobis((3, 0), (1, 3), [[2, 1], [1, 2]]))
        covariance = [[2., 1.], [1., 2.]]
        mahalanobis((3, 0), (1, 3), covariance)
        self.assertEqual([[2., 1.], [1., 2.]], covariance)

    # -----------------------------------------------------------------------

    def test_mahalanobis_errors(self):
        for covariance in ([[1.]], [[1., 0., 0.], [0., 1., 0.], [0., 0., 1.]], [[1.], [1.]], list(),
                           [[0., 0.], [0., 0.]], [[1., 1.], [1., 1.]], [[-1., 0.], [0., -1.]]):
            with self.assertRaises(VectorsError):
                mahalanobis((1., 2.), (3., 5.), covariance)
