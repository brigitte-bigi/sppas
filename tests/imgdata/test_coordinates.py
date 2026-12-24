"""
:filename: sppas.src.imgdata.tests.test_coordinates.py
:author:   Florian Hocquet, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the sppasCoordinates class.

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
import math

from sppas.core.coreutils import IntervalRangeException
from sppas.core.coreutils import sppasTypeError
from sppas.src.imgdata.coordinates import sppasCoords
from sppas.src.imgdata.image import sppasImage
from sppas.src.imgdata.imgdataexc import ImageEastingError
from sppas.src.imgdata.imgdataexc import ImageHeightError
from sppas.src.imgdata.imgdataexc import ImageNorthingError
from sppas.src.imgdata.imgdataexc import ImageWidthError

# ---------------------------------------------------------------------------


class TestCoordinates(unittest.TestCase):

    def setUp(self):
        self.__coordinates = sppasCoords(143, 17, 150, 98, 0.7)

    # ------------------------------------------------------------------------

    def test_init(self):
        confidence = self.__coordinates.get_confidence()
        self.assertEqual(confidence, 0.7)
        x = self.__coordinates.x
        self.assertEqual(x, 143)
        y = self.__coordinates.y
        self.assertEqual(y, 17)
        w = self.__coordinates.w
        self.assertEqual(w, 150)
        h = self.__coordinates.h
        self.assertEqual(h, 98)

    # ------------------------------------------------------------------------

    def test_dtype(self):
        c = sppasCoords().to_dtype(3)
        self.assertEqual(c, 3)
        self.assertTrue(isinstance(c, int))
        self.assertFalse(isinstance(c, float))

        c = sppasCoords().to_dtype(3, float)
        self.assertEqual(c, 3.)
        self.assertTrue(isinstance(c, float))
        self.assertFalse(isinstance(c, int))

        c = sppasCoords().to_dtype(3, float, unsigned=False)
        self.assertEqual(c, 3.)
        self.assertTrue(isinstance(c, float))
        self.assertFalse(isinstance(c, int))

        # The default is unsigned values
        with self.assertRaises(TypeError):
            c = sppasCoords().to_dtype(-3)

        # Force to signed value
        c = sppasCoords().to_dtype(-3, unsigned=False)
        self.assertEqual(c, -3)
        self.assertTrue(isinstance(c, int))
        self.assertFalse(isinstance(c, float))

    # ------------------------------------------------------------------------

    def test_get_set_confidence(self):
        self.__coordinates.set_confidence(0.5)
        confidence = self.__coordinates.get_confidence()
        self.assertEqual(confidence, 0.5)

        with self.assertRaises(TypeError):
            self.__coordinates.set_confidence("Bonjour")

        with self.assertRaises(ValueError):
            self.__coordinates.set_confidence(-0.7)

        with self.assertRaises(ValueError):
            self.__coordinates.set_confidence(1.1)

    # ------------------------------------------------------------------------

    def test_get_set_x(self):
        self.__coordinates.x = 18
        x = self.__coordinates.x
        self.assertEqual(x, 18)

        with self.assertRaises(TypeError):
            self.__coordinates.x = "Bonjour"
        x = self.__coordinates.x
        self.assertEqual(x, 18)

        with self.assertRaises(TypeError):
            self.__coordinates.x = -5
        x = self.__coordinates.x
        self.assertEqual(x, 18)

        with self.assertRaises(ValueError):
            self.__coordinates.x = 30721
        x = self.__coordinates.x
        self.assertEqual(x, 18)

    # ------------------------------------------------------------------------

    def test_get_set_y(self):
        self.__coordinates.y = 18
        y = self.__coordinates.y
        self.assertEqual(y, 18)

        with self.assertRaises(TypeError):
            self.__coordinates.y = "Bonjour"
        y = self.__coordinates.y
        self.assertEqual(y, 18)

        with self.assertRaises(TypeError):
            self.__coordinates.y = -5
            y = self.__coordinates.y
            self.assertEqual(y, 18)

        with self.assertRaises(ValueError):
            self.__coordinates.y = 30721
        y = self.__coordinates.y
        self.assertEqual(y, 18)

    # ------------------------------------------------------------------------

    def test_get_set_w(self):
        self.__coordinates.w = 18
        w = self.__coordinates.w
        self.assertEqual(w, 18)

        with self.assertRaises(TypeError):
            self.__coordinates.w = "Bonjour"
        w = self.__coordinates.w
        self.assertEqual(w, 18)

        with self.assertRaises(TypeError):
            self.__coordinates.w = -5
        w = self.__coordinates.w
        self.assertEqual(w, 18)

        with self.assertRaises(ValueError):
            self.__coordinates.w = 30721
        w = self.__coordinates.w
        self.assertEqual(w, 18)

    # ------------------------------------------------------------------------

    def test_get_set_h(self):
        self.__coordinates.h = 18
        h = self.__coordinates.h
        self.assertEqual(h, 18)

        with self.assertRaises(TypeError):
            self.__coordinates.h = "Bonjour"
        h = self.__coordinates.h
        self.assertEqual(h, 18)

        with self.assertRaises(TypeError):
            self.__coordinates.h = -5
        h = self.__coordinates.h
        self.assertEqual(h, 18)

        with self.assertRaises(ValueError):
            self.__coordinates.h = 30721
        h = self.__coordinates.h
        self.assertEqual(h, 18)

    # ------------------------------------------------------------------------

    def test_unsigned(self):
        with self.assertRaises(TypeError):
            coordinates = sppasCoords(-143, -17, 150, 98)
        coordinates = sppasCoords(-143, -17, 150, 98, unsigned=False)
        self.assertEqual(coordinates.x, -143)
        self.assertEqual(coordinates.y, -17)

    # ------------------------------------------------------------------------

    def test_scale(self):
        coordinates = sppasCoords(143, 17, 150, 98)
        shift_x, shift_y = coordinates.scale(2.)
        self.assertEqual(coordinates.w, 300)
        self.assertEqual(coordinates.h, 196)
        self.assertEqual(shift_x, -75)
        self.assertEqual(shift_y, -49)

        coordinates = sppasCoords(143, 17, 150, 98)
        shift_x, shift_y = coordinates.scale(3)
        self.assertEqual(coordinates.w, 450)
        self.assertEqual(coordinates.h, 294)
        self.assertEqual(shift_x, -150)

        coordinates = sppasCoords(143, 17, 150, 98)
        shift_x, shift_y = coordinates.scale("0.5")
        self.assertEqual(coordinates.w, 75)
        self.assertEqual(coordinates.h, 49)
        self.assertEqual(shift_x, 37)  # it's 37.5... rounded to 37.

        with self.assertRaises(TypeError):
            self.__coordinates.scale("a")

    # ------------------------------------------------------------------------

    def test_shift(self):
        self.__coordinates.shift(20)
        x = self.__coordinates.x
        self.assertEqual(x, 163)

        self.__coordinates.shift(-20)
        x = self.__coordinates.x
        self.assertEqual(x, 143)

        self.__coordinates.shift(20, 10)
        x = self.__coordinates.x
        y = self.__coordinates.y
        self.assertEqual(x, 163)
        self.assertEqual(y, 27)

        self.__coordinates.shift(-20, -10)
        x = self.__coordinates.x
        y = self.__coordinates.y
        self.assertEqual(x, 143)
        self.assertEqual(y, 17)

        with self.assertRaises(TypeError):
            self.__coordinates.shift("a", "a")

        self.__coordinates.shift(20, -20)
        y = self.__coordinates.y
        self.assertEqual(y, 0)

    # ------------------------------------------------------------------------

    def test_equal(self):
        self.assertTrue(self.__coordinates == ([143, 17, 150, 98, 0.2]))
        self.assertFalse(self.__coordinates != ([143, 17, 150, 98, 0.2]))
        self.assertTrue(self.__coordinates != ([14, 1, 150, 98]))

        c = sppasCoords(143, 17, 150, 98)
        self.assertTrue(self.__coordinates.__eq__(c))

        c = sppasCoords(143, 17, 150, 200)
        self.assertFalse(self.__coordinates.__eq__(c))

    # ------------------------------------------------------------------------

    def test_copy(self):
        c = self.__coordinates.copy()
        self.assertEqual(c, sppasCoords(143, 17, 150, 98))
        self.assertTrue(self.__coordinates.__eq__(c))

    # ------------------------------------------------------------------------

    def test_overlap(self):
        c1 = sppasCoords(0, 0, 30, 30)
        c2 = sppasCoords(10, 10, 40, 40)
        self.assertEqual(c1.area(), 900)
        self.assertEqual(c2.area(), 1600)
        self.assertEqual(c1.intersection_area(c2), 400)

        s, o = c1.overlap(c2)
        # the overlapped area is overlapping other of XX percent of its area
        self.assertEqual(s, float(400)/float(1600) * 100.)
        # the overlapped area is overlapping self of XX percent of its area
        self.assertEqual(o, float(400)/float(900) * 100.)

    # ------------------------------------------------------------------------

    def test_print(self):
        c = sppasCoords(143, 17, 0, 0)
        self.assertEqual(str(c), "(143,17)")

        c = sppasCoords(143, 17, 0, 0, 0.123)
        self.assertEqual(str(c), "(143,17): 0.123000")

        c = sppasCoords(143, 17, 150, 98)
        self.assertEqual(str(c), "(143,17) (150,98)")

        c = sppasCoords(143, 17, 150, 98, 0.998)
        self.assertEqual(str(c), "(143,17) (150,98): 0.998000")

    # ------------------------------------------------------------------------

    def test_euclidian_distance(self):
        c = sppasCoords(2, 2)
        self.assertEqual(0, c.euclidian_distance(c))
        self.assertEqual(round(math.sqrt(8), 0), c.euclidian_distance(sppasCoords(4, 4)))
        self.assertEqual(round(math.sqrt(68), 0), c.euclidian_distance(sppasCoords(10, 4)))

    # ------------------------------------------------------------------------

    def test_to_coords(self):
        c = sppasCoords.to_coords((143, 17))
        self.assertEqual(str(c), "(143,17)")
        c = sppasCoords.to_coords((143, 17, 0.123))
        self.assertEqual(str(c), "(143,17): 0.123000")
        c = sppasCoords.to_coords((143, 17, 150, 98))
        self.assertEqual(str(c), "(143,17) (150,98)")
        c = sppasCoords.to_coords((143, 17, 150, 98, 0.998))
        self.assertEqual(str(c), "(143,17) (150,98): 0.998000")
        c = sppasCoords.to_coords((143, 17, 150, 98, 0.998, 'a', 'b'))
        self.assertEqual(str(c), "(143,17) (150,98): 0.998000")

        with self.assertRaises(TypeError):
            sppasCoords.to_coords("toto")

        with self.assertRaises(TypeError):
            sppasCoords.to_coords(("x", "y"))

        with self.assertRaises(TypeError):
            sppasCoords.to_coords(("3", "4"))

# ---------------------------------------------------------------------------


class TestSignedCoordinates(unittest.TestCase):
    """Coordinates with a negative position."""

    def setUp(self):
        self.coords = sppasCoords(-3, 2, 4, 6, 0.5, unsigned=False)

    # -----------------------------------------------------------------------

    def test_copy(self):
        c = self.coords.copy()
        self.assertEqual(-3, c.x)
        self.assertFalse(c.get_unsigned())
        self.assertEqual(0.5, c.get_confidence())
        self.assertTrue(sppasCoords(3, 2).copy().get_unsigned())

    # -----------------------------------------------------------------------

    def test_intermediate(self):
        c = self.coords.intermediate(sppasCoords(-5, 4, 8, 2, unsigned=False))
        self.assertEqual("(-4,3) (6,4): 0.250000", str(c))
        # one of them can have a negative position
        c = self.coords.intermediate(sppasCoords(1, 4, 8, 2))
        self.assertEqual((-1, 3), (c.x, c.y))
        self.assertFalse(c.get_unsigned())

    # -----------------------------------------------------------------------

    def test_equal(self):
        self.assertTrue(self.coords == (-3, 2, 4, 6))
        self.assertFalse(self.coords == (3, 2, 4, 6))

    # -----------------------------------------------------------------------

    def test_shift(self):
        self.coords.shift(-2, -4)
        self.assertEqual((-5, -2), (self.coords.x, self.coords.y))

# ---------------------------------------------------------------------------


class TestCoordinatesLimits(unittest.TestCase):

    def test_dtype_wrong_values(self):
        for value in ("3", "a", None, float("inf"), float("nan"), [1]):
            with self.assertRaises(sppasTypeError):
                sppasCoords.to_dtype(value)
        for value in ("a", None, [1]):
            with self.assertRaises(sppasTypeError):
                sppasCoords.to_dtype(value, dtype=float)
        self.assertEqual(4, sppasCoords.to_dtype(3.6))
        self.assertEqual(0, sppasCoords.to_dtype(0))

    # -----------------------------------------------------------------------

    def test_limits(self):
        c = sppasCoords(30720, 30720, 30720, 30720, 1.)
        self.assertEqual((30720, 30720, 30720, 30720), (c.x, c.y, c.w, c.h))
        self.assertEqual(1., c.get_confidence())
        c.set_confidence(0)
        self.assertEqual(0., c.get_confidence())
        c.set_confidence(None)
        self.assertEqual("(30720,30720) (30720,30720)", str(c))

    # -----------------------------------------------------------------------

    def test_equal_wrong_values(self):
        c = sppasCoords(1, 2, 3, 4)
        for other in ((-1, 2, 3, 4), ("a", 2, 3, 4), (1, 2, 3, 30721), (1, 2), None, "(1,2) (3,4)"):
            self.assertFalse(c == other)
            self.assertTrue(c != other)
        self.assertTrue(c == (1, 2, 3, 4))
        for other in ((0, 2, 3, 4), (1, 0, 3, 4), (1, 2, 0, 4), (1, 2, 3, 0)):
            self.assertFalse(c == other)

    # -----------------------------------------------------------------------

    def test_hash(self):
        c = sppasCoords(1, 2, 3, 4, 0.5)
        self.assertEqual(hash(c), hash(sppasCoords(1, 2, 3, 4)))
        self.assertEqual(1, len({c, c.copy()}))

    # -----------------------------------------------------------------------

    def test_intermediate(self):
        c = sppasCoords(10, 20, 30, 40).intermediate(sppasCoords(20, 10, 50, 20))
        self.assertEqual("(15,15) (40,30)", str(c))
        c = sppasCoords(10, 20, 30, 40, 0.4).intermediate(sppasCoords(20, 10, 50, 20, 0.8))
        self.assertAlmostEqual(0.6, c.get_confidence())
        # only one score: the other one is 0
        c = sppasCoords(10, 20, 30, 40).intermediate(sppasCoords(20, 10, 50, 20, 0.8))
        self.assertEqual(0.4, c.get_confidence())
        with self.assertRaises(sppasTypeError):
            c.intermediate((1, 2, 3, 4))

    # -----------------------------------------------------------------------

    def test_hash_position(self):
        self.assertNotEqual(hash(sppasCoords(1, 2, 3, 4)), hash(sppasCoords(4, 3, 2, 1)))

    # -----------------------------------------------------------------------

    def test_str(self):
        self.assertEqual("(1,2)", str(sppasCoords(1, 2)))
        self.assertEqual("(1,2) (1,0)", str(sppasCoords(1, 2, 1, 0)))
        self.assertEqual("(1,2) (0,1)", str(sppasCoords(1, 2, 0, 1)))
        self.assertEqual("(1,2): 0.500000", str(sppasCoords(1, 2, confidence=0.5)))

    # -----------------------------------------------------------------------

    def test_overlap_nothing(self):
        c = sppasCoords(10, 10, 10, 10)
        self.assertEqual((0., 0.), c.overlap(sppasCoords(12, 12)))
        self.assertEqual((0., 0.), c.overlap(sppasCoords(30, 10, 5, 5)))
        self.assertEqual(0, c.intersection_area(sppasCoords(10, 30, 5, 5)))
        # x and y are both outside
        self.assertEqual(0, c.intersection_area(sppasCoords(40, 40, 5, 5)))
        with self.assertRaises(sppasTypeError):
            c.intersection_area((1, 2, 3, 4))

    # -----------------------------------------------------------------------

    def test_euclidian_distance(self):
        self.assertEqual(5, sppasCoords(1, 1).euclidian_distance(sppasCoords(4, 5)))
        with self.assertRaises(sppasTypeError):
            sppasCoords(1, 1).euclidian_distance((4, 5))

    # -----------------------------------------------------------------------

    def test_contains(self):
        c = sppasCoords(10, 20, 30, 40)
        for item in ((10, 20, 30, 40), (10, 20), (40, 60), (15, 25, 5, 5)):
            self.assertTrue(item in c)
        for item in ((9, 20), (10, 19), (41, 20), (10, 61), (10, 20, 31, 1), (10, 20, 1, 41),
                     (30, 20, 11, 1), (10, 50, 1, 11)):
            self.assertFalse(item in c)
        with self.assertRaises(sppasTypeError):
            "a" in c

# ---------------------------------------------------------------------------


class TestCoordinatesInImage(unittest.TestCase):
    """Scale, shift and portrait of coordinates in an image of 100x80."""

    def setUp(self):
        self.img = sppasImage(0).blank_image(100, 80)

    # -----------------------------------------------------------------------

    def test_scale(self):
        c = sppasCoords(10, 10, 50, 40)
        self.assertEqual((-25, -20), c.scale(2, self.img))
        self.assertEqual((10, 10, 100, 80), (c.x, c.y, c.w, c.h))
        with self.assertRaises(ImageWidthError):
            sppasCoords(10, 10, 51, 40).scale(2, self.img)
        with self.assertRaises(ImageHeightError):
            sppasCoords(10, 10, 50, 41).scale(2, self.img)
        self.assertEqual((15, 15), sppasCoords(0, 0, 40, 40).scale(0.25))
        self.assertEqual((-95, -95), sppasCoords(0, 0, 10, 10).scale(20))
        for coeff in (0.24, 20.1, -1.):
            with self.assertRaises(IntervalRangeException):
                c.scale(coeff)
        with self.assertRaises(sppasTypeError):
            c.scale(None)

    # -----------------------------------------------------------------------

    def test_scale_x_y(self):
        c = sppasCoords(10, 10, 50, 40)
        self.assertEqual(-25, c.scale_x(2., self.img))
        self.assertEqual(-20, c.scale_y("2", self.img))
        self.assertEqual((100, 80), (c.w, c.h))
        with self.assertRaises(ImageWidthError):
            c.scale_x(1.01, self.img)
        with self.assertRaises(ImageHeightError):
            c.scale_y(1.02, self.img)
        for coeff in (0., -1.):
            with self.assertRaises(ValueError):
                c.scale_x(coeff)
            with self.assertRaises(ValueError):
                c.scale_y(coeff)
        with self.assertRaises(sppasTypeError):
            c.scale_x("a")
        with self.assertRaises(sppasTypeError):
            c.scale_y("a")

    # -----------------------------------------------------------------------

    def test_shift(self):
        c = sppasCoords(10, 10, 20, 20)
        c.shift(5, 6, self.img)
        self.assertEqual((15, 16), (c.x, c.y))
        # the area can't be out of the image
        c.shift(70, 50, self.img)
        self.assertEqual((80, 60), (c.x, c.y))
        with self.assertRaises(ImageEastingError):
            c.shift(21, 0, self.img)
        with self.assertRaises(ImageNorthingError):
            c.shift(0, 21, self.img)
        c.shift(-100, -100, self.img)
        self.assertEqual((0, 0), (c.x, c.y))

    # -----------------------------------------------------------------------

    def test_shift_area_larger_than_image(self):
        c = sppasCoords(1, 2, 200, 300)
        c.shift(5, 5, self.img)
        self.assertEqual((0, 0), (c.x, c.y))
        # the coordinates are still valid ones
        self.assertEqual(c, c.copy())
        self.assertEqual((80, 100), self.img.icrop(c).shape[:2])

    # -----------------------------------------------------------------------

    def test_portrait(self):
        c = sppasCoords(50, 60, 20, 20, 0.5)
        p = c.portrait()
        self.assertEqual("(34,50) (52,60): 0.500000", str(p))
        self.assertEqual("(50,60) (20,20): 0.500000", str(c))
        # the portrait is moved inside the image
        p = c.portrait(self.img)
        self.assertEqual((34, 20, 52, 60), (p.x, p.y, p.w, p.h))
        # no ratio, and a single scale
        p = c.portrait(scale=2, xy_ratio=None)
        self.assertEqual((40, 55, 40, 40), (p.x, p.y, p.w, p.h))
        # the ratio extends either the width or the height
        p = c.portrait(scale=2, xy_ratio=0.5)
        self.assertEqual((40, 45, 40, 80), (p.x, p.y, p.w, p.h))
        p = c.portrait(scale=2, xy_ratio=2.)
        self.assertEqual((20, 55, 80, 40), (p.x, p.y, p.w, p.h))
        with self.assertRaises(sppasTypeError):
            c.portrait(scale="2")

    # -----------------------------------------------------------------------

    def test_reduce(self):
        c = sppasCoords(10, 10, 50, 40)
        self.assertEqual(12, c.scale_x(0.5, self.img))
        self.assertEqual(10, c.scale_y(0.5, self.img))
        self.assertEqual((10, 10, 25, 20), (c.x, c.y, c.w, c.h))

    # -----------------------------------------------------------------------

    def test_portrait_before_image(self):
        """The portrait starts at the border of the image."""
        p = sppasCoords(2, 1, 20, 20).portrait(self.img)
        self.assertEqual((0, 0, 52, 60), (p.x, p.y, p.w, p.h))
        p = sppasCoords(2, 30, 20, 20).portrait(self.img)
        self.assertEqual((0, 20, 52, 60), (p.x, p.y, p.w, p.h))
        p = sppasCoords(75, 5, 20, 20).portrait(self.img)
        self.assertEqual((48, 0, 52, 60), (p.x, p.y, p.w, p.h))

    # -----------------------------------------------------------------------

    def test_portrait_larger_than_image(self):
        p = sppasCoords(5, 5, 60, 60).portrait(self.img)
        self.assertEqual((0, 0, 157, 180), (p.x, p.y, p.w, p.h))
