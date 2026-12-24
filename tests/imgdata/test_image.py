"""
:filename: sppas.src.imgdata.tests.test_image.py
:author:   Florian Hocquet, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the sppasImage class.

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

import os
import shutil
import tempfile
import unittest
import warnings
import cv2
import numpy

from sppas.core.config import paths
from sppas.core.coreutils import NegativeValueError
from sppas.core.coreutils import sppasTypeError

from sppas.src.imgdata.coordinates import sppasCoords
from sppas.src.imgdata.image import sppasImage
from sppas.src.imgdata.imgdataexc import ImageReadError
from sppas.src.imgdata.imgdataexc import ImageWriteError

# ---------------------------------------------------------------------------

MANUAL_CHECK_OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "manual-check-out")

# ---------------------------------------------------------------------------


def setUpModule():
    if os.path.exists(MANUAL_CHECK_OUT) is False:
        os.mkdir(MANUAL_CHECK_OUT)



# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestImage(unittest.TestCase):

    # a JPG image has no transparency, so shape is 3
    fn = os.path.join(DATA, "BrigitteBigiSlovenie2016.jpg")

    def test_init(self):
        img = cv2.imread(TestImage.fn)
        self.assertEqual(len(img), 803)

        i1 = sppasImage(input_array=img)
        self.assertIsInstance(i1, numpy.ndarray)
        self.assertIsInstance(i1, sppasImage)
        self.assertEqual(len(img), len(i1))
        self.assertTrue(i1 == img)

        i2 = sppasImage(filename=TestImage.fn)
        self.assertIsInstance(i2, numpy.ndarray)
        self.assertIsInstance(i2, sppasImage)
        self.assertEqual(len(img), len(i2))
        self.assertTrue(i2 == img)

        with self.assertRaises(IOError):
            sppasImage(filename="toto.jpg")

        self.assertEqual(3, i2.shape[2])
        self.assertEqual(3, i2.channel)

    # -----------------------------------------------------------------------

    def test_size(self):
        img = sppasImage(filename=TestImage.fn)
        self.assertEqual(1488, img.width)
        self.assertEqual(803, img.height)
        self.assertEqual(3, img.channel)
        self.assertEqual((1488, 803), img.size())
        self.assertEqual((744, 401), img.center)

    # -----------------------------------------------------------------------

    def test_memory_usage(self):
        img = cv2.imread(TestImage.fn)
        i1 = sppasImage(input_array=img)
        self.assertEqual(1488, i1.width)
        self.assertEqual(803, i1.height)
        self.assertEqual(3, i1.channel)

        # Each (r,g,b) is 3 bytes (uint8)
        self.assertEqual(803*1488*3, i1.nbytes)

    # -----------------------------------------------------------------------

    def test_dist(self):
        img = cv2.imread(TestImage.fn)
        i1 = sppasImage(input_array=img)
        w, h = i1.size()
        d = i1.euclidian_distance(i1)
        self.assertEqual(d, 0.)

        # distance compared to black
        blank = sppasImage(0).blank_image(w, h)
        d = i1.euclidian_distance(blank)
        self.assertEqual(3.67896, round(d, 5))

        # distance compared to red
        red = i1.ired()
        d = i1.euclidian_distance(red)
        self.assertEqual(2.48066, round(d, 5))

        # distance compared to green
        green = i1.igreen()
        d = i1.euclidian_distance(green)
        self.assertEqual(2.46968, round(d, 5))

        # distance compared to blue
        blue = i1.iblue()
        d = i1.euclidian_distance(blue)
        self.assertEqual(2.40758, round(d, 5))

    # -----------------------------------------------------------------------

    def test_blank(self):
        blank = sppasImage(0).blank_image(100, 200)
        self.assertEqual(100, blank.width)
        self.assertEqual(200, blank.height)
        self.assertEqual(3, blank.channel)

        img = sppasImage(filename=TestImage.fn)
        blank = img.blank_image()
        self.assertEqual(1488, blank.width)
        self.assertEqual(803, blank.height)
        self.assertEqual(3, blank.channel)

        blank = img.blank_image(w=1000)
        self.assertEqual(1000, blank.width)
        self.assertEqual(803, blank.height)
        self.assertEqual(3, blank.channel)

        blank = img.blank_image(h=1000)
        self.assertEqual(1488, blank.width)
        self.assertEqual(1000, blank.height)
        self.assertEqual(3, blank.channel)

    # -----------------------------------------------------------------------

    def test_crop(self):
        image = sppasImage(filename=TestImage.fn)
        cropped = image.icrop(sppasCoords(886, 222, 177, 189))
        # The cropped image is 189 rows and 177 columns of pixels
        self.assertEqual(189, len(cropped))
        for row in cropped:
            self.assertEqual(len(row), 177)

        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-face.jpg")
        cropped.write(fnc)
        self.assertTrue(os.path.exists(fnc))
        cropped_read = sppasImage(filename=fnc)
        os.remove(fnc)

        self.assertEqual(189, len(cropped_read))
        for row in cropped_read:
            self.assertEqual(len(row), 177)

        # test if same shape, same elements values
        # self.assertTrue(numpy.array_equal(cropped, cropped_read))

        # test if broadcastable shape, same elements values
        # self.assertTrue(numpy.array_equiv(cropped, cropped_read))

    # -----------------------------------------------------------------------

    def test_gray(self):
        image = sppasImage(filename=TestImage.fn)

        result = image.igray()
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigi_Aix2020-gray.png")
        result.write(fnc)

    # -----------------------------------------------------------------------

    def test_bgr(self):
        sample = os.path.join(paths.resources, "cuedspeech", "hand-lfpc-0.png")
        if os.path.exists(sample) is False:
            sample = os.path.join(DATA, "BrigitteBigi_Aix2020.png")
        image = sppasImage(filename=sample)

        result = image.ibgr((0, 156, 32))
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigi_Aix2020-green.png")
        result.write(fnc)

    # -----------------------------------------------------------------------

    def test_alpha(self):
        sample = os.path.join(paths.resources, "cuedspeech", "hand-lfpc-0.png")
        if os.path.exists(sample) is False:
            sample = os.path.join(DATA, "BrigitteBigi_Aix2020.png")
        image = sppasImage(filename=sample)

        result = image.ialpha(64, direction=1)
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigi_Aix2020-alpha.png")
        result.write(fnc)

    # -----------------------------------------------------------------------

    def test_paste(self):
        image = sppasImage(filename=TestImage.fn)
        sample = os.path.join(paths.resources, "cuedspeech", "hand-lfpc-0.png")
        if os.path.exists(sample) is False:
            sample = os.path.join(DATA, "BrigitteBigi_Aix2020.png")
        other = sppasImage(filename=sample)

        pasted = image.ipaste(other, [100, 200, 300, 70])
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-paste.png")
        pasted.write(fnc)

    # -----------------------------------------------------------------------

    def test_overlay(self):
        image = sppasImage(filename=TestImage.fn)
        sample = os.path.join(paths.resources, "cuedspeech", "hand-lfpc-1.png")
        if os.path.exists(sample) is False:
            sample = os.path.join(DATA, "BrigitteBigi_Aix2020.png")
        other = sppasImage(filename=sample)

        result = image.ioverlay(other, coord=(700, 300, 300, 200))
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-overlay.png")
        result.write(fnc)

    # -----------------------------------------------------------------------

    def test_flip(self):
        image = sppasImage(filename=TestImage.fn)

        result = image.iflip()
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-flipped.jpg")
        # result.write(fnc)

    # -----------------------------------------------------------------------

    def test_blend(self):
        image = sppasImage(filename=TestImage.fn)
        other = sppasImage(filename=os.path.join(DATA, "BrigitteBigi_Aix2020.png"))

        result = image.iblend(other, coord=(100, 100, 200, 200), weight1=0.8, weight2=0.5)
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-blended.png")
        result.write(fnc)

    # -----------------------------------------------------------------------

    def test_contour(self):
        image = sppasImage(filename=TestImage.fn)

        result = image.icontours()
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-contour.jpg")
        # result.write(fnc)

    # -----------------------------------------------------------------------

    def test_blur(self):
        sample = os.path.join(paths.resources, "cuedspeech", "hand-lfpc-1.png")
        if os.path.exists(sample) is False:
            sample = os.path.join(DATA, "BrigitteBigi_Aix2020.png")
        image = sppasImage(filename=sample)

        result = image.iblur()
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-blur.png")
        result.write(fnc)

    # -----------------------------------------------------------------------

    def test_mask(self):
        image = sppasImage(filename=TestImage.fn)

        # we use the contours as mask
        contours = image.icontours(threshold=100, color=(255, 255, 255))
        blur = contours.iblur()
        cropped = blur.icrop(sppasCoords(86, 222, 177, 189))

        result = image.imask(cropped)
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-mask.png")
        result.write(fnc)

    # -----------------------------------------------------------------------

    def test_shift(self):
        sample = os.path.join(paths.resources, "cuedspeech", "hand-lfpc-1.png")
        if os.path.exists(sample) is False:
            sample = os.path.join(DATA, "BrigitteBigi_Aix2020.png")
        image = sppasImage(filename=sample)
        result = image.ishift(60, -120)
        fnc = os.path.join(MANUAL_CHECK_OUT, "shift.png")
        result.write(fnc)

    # -----------------------------------------------------------------------

    def test_shadow(self):
        sample = os.path.join(paths.resources, "cuedspeech", "hand-lfpc-1.png")
        if os.path.exists(sample) is False:
            sample = os.path.join(DATA, "BrigitteBigi_Aix2020.png")
        image = sppasImage(filename=sample)
        result = image.ishadow(5, 20)
        fnc = os.path.join(MANUAL_CHECK_OUT, "shadow.png")
        result.write(fnc)

# ---------------------------------------------------------------------------


def create_image(*pixels):
    """Return an image of a single row, with the given pixels."""
    return sppasImage(input_array=numpy.array([pixels], dtype=numpy.uint8))


def plain_image(w, h, *color):
    """Return an image with all its pixels of the given color."""
    return sppasImage(input_array=numpy.full((h, w, len(color)), color, dtype=numpy.uint8))

# ---------------------------------------------------------------------------


class TestImageOverloads(unittest.TestCase):

    def test_equal(self):
        img = plain_image(4, 3, 1, 2, 3)
        self.assertTrue(img == img.copy())
        self.assertFalse(img != img.copy())
        other = img.copy()
        other[2, 3, 2] = 4
        self.assertFalse(img == other)
        self.assertTrue(img != other)
        for other in (plain_image(3, 3, 1, 2, 3), plain_image(4, 2, 1, 2, 3), plain_image(4, 3, 1, 2, 3, 4)):
            self.assertFalse(img == other)
        for other in (None, 1, "a"):
            self.assertFalse(img == other)

    # -----------------------------------------------------------------------

    def test_equal_alpha(self):
        img = plain_image(4, 3, 1, 2, 3, 4)
        self.assertTrue(img == img.copy())
        self.assertFalse(img == plain_image(4, 3, 1, 2, 3, 5))

    # -----------------------------------------------------------------------

    def test_str(self):
        img = create_image((1, 2, 3), (4, 5, 6))
        self.assertEqual("[[[1 2 3]\n  [4 5 6]]]", str(img))
        self.assertEqual(str(img), "{}".format(img))
        self.assertTrue(repr(img).startswith("array([[[1, 2, 3],"))

# ---------------------------------------------------------------------------


class TestImageColors(unittest.TestCase):
    """The colors of an image, with or without an alpha channel."""

    def setUp(self):
        self.bgr = create_image((10, 20, 30), (200, 100, 0))
        self.bgra = create_image((10, 20, 30, 40), (200, 100, 0, 255))

    # -----------------------------------------------------------------------

    def assertPixels(self, expected, img):
        self.assertIsInstance(img, sppasImage)
        self.assertEqual(numpy.uint8, img.dtype)
        self.assertEqual([[list(p) for p in expected]], img.tolist())

    # -----------------------------------------------------------------------

    def test_single_color(self):
        self.assertPixels([(0, 0, 30), (0, 0, 0)], self.bgr.ired())
        self.assertPixels([(0, 20, 0), (0, 100, 0)], self.bgr.igreen())
        self.assertPixels([(10, 0, 0), (200, 0, 0)], self.bgr.iblue())
        # all the values from 0 to 255 are colors
        self.assertPixels([(255, 255, 30), (255, 255, 0)], self.bgr.ired(255))
        self.assertPixels([(255, 20, 255), (255, 100, 255)], self.bgr.igreen(255))
        self.assertPixels([(10, 254, 254), (200, 254, 254)], self.bgr.iblue(254))
        self.assertPixels([(10, 255, 255, 40), (200, 255, 255, 255)], self.bgra.iblue(255))
        # the image itself is not changed
        self.assertPixels([(10, 20, 30), (200, 100, 0)], self.bgr)

    # -----------------------------------------------------------------------

    def test_alpha(self):
        self.assertPixels([(10, 20, 30, 0), (200, 100, 0, 0)], self.bgr.ialpha())
        self.assertPixels([(10, 20, 30, 255), (200, 100, 0, 255)], self.bgr.ialpha(255))
        self.assertPixels([(10, 20, 30, 100), (200, 100, 0, 100)], self.bgra.ialpha(100))
        self.assertPixels([(10, 20, 30, 40), (200, 100, 0, 100)], self.bgra.ialpha(100, direction=-1))
        self.assertPixels([(10, 20, 30, 100), (200, 100, 0, 255)], self.bgra.ialpha(100, direction=1))
        self.assertPixels([(10, 20, 30, 40), (200, 100, 0, 255)], self.bgra)

    # -----------------------------------------------------------------------

    def test_bgr(self):
        self.assertPixels([(1, 2, 255), (1, 2, 255)], self.bgr.ibgr((1, 2, 255)))
        self.assertPixels([(1, 255, 3, 40), (1, 255, 3, 255)], self.bgra.ibgr((1, 255, 3)))
        self.assertPixels([(255, 2, 3, 4), (255, 2, 3, 4)], self.bgr.ibgr((255, 2, 3, 4)))
        with self.assertRaises(ValueError):
            self.bgr.ibgr((1, 2))
        self.assertPixels([(10, 20, 30), (200, 100, 0)], self.bgra.ibgra_to_bgr())

    # -----------------------------------------------------------------------

    def test_gray(self):
        self.assertPixels([(21, 21, 21), (81, 81, 81)], self.bgr.igray())
        # the transparency is not a color
        self.assertPixels([(21, 21, 21, 40), (81, 81, 81, 255)], self.bgra.igray())

    # -----------------------------------------------------------------------

    def test_negative(self):
        for method in ("inegative", "iinvert"):
            self.assertPixels([(245, 235, 225), (55, 155, 255)], getattr(self.bgr, method)())
            self.assertPixels([(245, 235, 225, 40), (55, 155, 255, 255)], getattr(self.bgra, method)())

    # -----------------------------------------------------------------------

    def test_reduction(self):
        self.assertPixels([(0, 0, 0), (128, 0, 0)], self.bgr.ireduction())
        self.assertPixels([(9, 18, 27), (198, 99, 0)], self.bgr.ireduction(9))
        white = create_image((255, 254, 0))
        self.assertPixels([(255, 0, 0)], white.ireduction(255))
        for value in (0, -1):
            self.assertPixels([(10, 20, 30), (200, 100, 0)], self.bgr.ireduction(value))

    # -----------------------------------------------------------------------

    def test_gamma(self):
        self.assertPixels([(10, 20, 30), (200, 100, 0)], self.bgr.igamma())
        self.assertPixels([(0, 2, 4), (157, 39, 0)], self.bgr.igamma(2.))
        self.assertPixels([(50, 71, 87, 40), (226, 160, 0, 255)], self.bgra.igamma(0.5))
        self.assertPixels([(255, 255, 255), (255, 255, 255)], self.bgr.igamma(-1.))
        # the result can be used by the other methods
        self.assertEqual((1, 2, 4), self.bgr.igamma(2.).ialpha(1).shape)

    # -----------------------------------------------------------------------

    def test_rgb(self):
        self.assertPixels([(30, 20, 10), (0, 100, 200)], self.bgr.ito_rgb())
        self.assertPixels([(30, 20, 10), (0, 100, 200)], self.bgra.ito_rgb())

    # -----------------------------------------------------------------------

    def test_overlay_color(self):
        # The color is RGB
        self.assertPixels([(30, 40, 50), (220, 120, 20)], self.bgr.ioverlay_color((100, 100, 100)))
        self.assertPixels([(10, 20, 80), (200, 100, 50)], self.bgr.ioverlay_color([100, 0, 0], intensity=0.5))

    # -----------------------------------------------------------------------

    def test_uint8(self):
        self.assertPixels([(12, 25, 38), (255, 127, 0)], self.bgr.iuint8())
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            self.assertPixels([(0, 0, 0)], create_image((0, 0, 0)).iuint8())
        img = sppasImage(input_array=numpy.array([[[0., 0.5, 1.]]]))
        self.assertPixels([(0, 127, 255)], img.iuint8())

    # -----------------------------------------------------------------------

    def test_mask(self):
        black = plain_image(4, 1, 0, 0, 0)
        white = plain_image(4, 1, 255, 255, 255)
        half = plain_image(4, 1, 51, 102, 255)
        self.assertPixels([(0, 0, 0), (0, 0, 0)], self.bgr.imask(black))
        self.assertPixels([(10, 20, 30), (200, 100, 0)], self.bgr.imask(white))
        self.assertPixels([(2, 8, 30), (40, 40, 0)], self.bgr.imask(half))
        self.assertPixels([(2, 8, 30, 40), (40, 40, 0, 255)], self.bgra.imask(half))
        self.assertPixels([(2, 8, 30), (40, 40, 0)], self.bgr.imask(half.ialpha(7)))

    # -----------------------------------------------------------------------

    def test_distance(self):
        one = plain_image(4, 3, 1, 1, 1)
        two = plain_image(4, 3, 2, 2, 2)
        self.assertEqual(0., one.euclidian_distance(one))
        # for each row and color: sqrt(4) = 2
        self.assertEqual(0.5, one.euclidian_distance(two))
        self.assertEqual(0.5, two.euclidian_distance(one))

# ---------------------------------------------------------------------------


class TestImageSize(unittest.TestCase):

    def setUp(self):
        # each pixel has its position in the image: (x, y, 0)
        self.img = plain_image(40, 30, 0, 0, 0)
        for y in range(30):
            for x in range(40):
                self.img[y, x] = (x, y, 0)

    # -----------------------------------------------------------------------

    def test_proportional_size(self):
        self.assertEqual((40, 30), self.img.get_proportional_size())
        self.assertEqual((80, 60), self.img.get_proportional_size(width=80))
        self.assertEqual((20, 15), self.img.get_proportional_size(height=15))
        self.assertEqual((7, 9), self.img.get_proportional_size(7, 9))
        with self.assertRaises(sppasTypeError):
            self.img.get_proportional_size(-1)
        self.assertEqual((0, 0), sppasImage(0).get_proportional_size(3, 4))

    # -----------------------------------------------------------------------

    def test_resize_thin_image(self):
        """At least one pixel remains."""
        self.assertEqual((10, 1), plain_image(100, 1, 1, 2, 3).iresize(width=10).size())
        self.assertEqual((1, 10), plain_image(1, 100, 1, 2, 3).iresize(height=10).size())

    # -----------------------------------------------------------------------

    def test_resize(self):
        self.assertEqual((40, 30), self.img.iresize().size())
        self.assertEqual((20, 15), self.img.iresize(20).size())
        self.assertEqual((50, 20), self.img.iresize(50, 20).size())
        self.assertEqual((40, 30), self.img.size())

    # -----------------------------------------------------------------------

    def test_crop(self):
        img = self.img.icrop((5, 7, 10, 3))
        self.assertEqual((10, 3), img.size())
        self.assertEqual([5, 7, 0], img[0, 0].tolist())
        self.assertEqual([14, 9, 0], img[2, 9].tolist())
        self.assertTrue(img == self.img.itrim(sppasCoords(5, 7, 10, 3)))

    # -----------------------------------------------------------------------

    def test_zoom_extend(self):
        for w, h in ((20, 20), (60, 20), (20, 60), (80, 60), (33, 17)):
            self.assertEqual((w, h), self.img.izoom(w, h).size())
            self.assertEqual((w, h), self.img.iextend(w, h).size())
        # black borders at left and right
        img = plain_image(40, 40, 9, 9, 9).iextend(40, 20)
        self.assertEqual([0, 0, 0], img[10, 9].tolist())
        self.assertEqual([9, 9, 9], img[10, 10].tolist())
        self.assertEqual([9, 9, 9], img[10, 29].tolist())
        self.assertEqual([0, 0, 0], img[10, 30].tolist())

    # -----------------------------------------------------------------------

    def test_center(self):
        img = self.img.icenter(20, 50)
        self.assertEqual((20, 50), img.size())
        # cropped in width, black border in height
        self.assertEqual([0, 0, 0], img[9, 0].tolist())
        self.assertEqual([10, 0, 0], img[10, 0].tolist())
        self.assertEqual([29, 29, 0], img[39, 19].tolist())
        self.assertEqual([0, 0, 0], img[40, 19].tolist())
        img = plain_image(4, 4, 1, 2, 3, 4).icenter(6, 4)
        self.assertEqual([[0, 0, 0, 0], [1, 2, 3, 4]], img[0, 0:2].tolist())

    # -----------------------------------------------------------------------

    def test_rotate(self):
        self.assertEqual((30, 40), self.img.irotate(90).size())
        self.assertEqual((40, 30), self.img.irotate(90, redimension=False).size())
        self.assertEqual((80, 60), self.img.irotate(0, scale=2.).size())
        self.assertTrue(self.img == self.img.irotate(0))

    # -----------------------------------------------------------------------

    def test_shift(self):
        img = self.img.ishift(5, -3)
        self.assertEqual([0, 0, 0], img[0, 4].tolist())
        self.assertEqual([0, 3, 0], img[0, 5].tolist())
        self.assertEqual([34, 29, 0], img[26, 39].tolist())
        self.assertEqual([0, 0, 0], img[27, 39].tolist())

    # -----------------------------------------------------------------------

    def test_flip(self):
        self.assertEqual([39, 29, 0], self.img.iflip()[0, 0].tolist())
        self.assertEqual([0, 29, 0], self.img.iflip(0)[0, 0].tolist())
        self.assertEqual([39, 0, 0], self.img.iflip(1)[0, 0].tolist())

    # -----------------------------------------------------------------------

    def test_blank(self):
        img = self.img.blank_image(3, 2, white=True, alpha=255)
        self.assertEqual((3, 2), img.size())
        self.assertEqual([255, 255, 255, 255], img[1, 2].tolist())
        for w, h in ((-1, 2), (2, -1)):
            with self.assertRaises(NegativeValueError):
                self.img.blank_image(w, h)

    # -----------------------------------------------------------------------

    def test_quantization(self):
        """The size and the transparency are the ones of the image."""
        for w, h in ((40, 30), (41, 31), (37, 50)):
            for nb in (0, 1, 2, 3):
                img = plain_image(w, h, 100, 50, 200).iquantization_color(nb)
                self.assertEqual((w, h), img.size())
                self.assertEqual([100, 50, 200], img[5, 5].tolist())
        img = plain_image(20, 10, 100, 50, 200, 7).iquantization_color()
        self.assertEqual((10, 20, 4), img.shape)
        self.assertEqual([100, 50, 200, 7], img[5, 5].tolist())

    # -----------------------------------------------------------------------

    def test_blur(self):
        img = plain_image(20, 20, 0, 0, 0)
        img[10, 10] = (90, 90, 90)
        self.assertEqual([10, 10, 10], img.iblur(3, method=None)[10, 10].tolist())
        self.assertEqual([0, 0, 0], img.iblur(3, method="median")[10, 10].tolist())
        self.assertGreater(int(img.iblur(3, method="gaussian")[10, 10, 0]), 10)
        self.assertEqual((20, 20, 3), img.iblur().shape)
        self.assertEqual([90, 90, 90], img[10, 10].tolist())

    # -----------------------------------------------------------------------

    def test_contours(self):
        for channels in (3, 4):
            img = plain_image(40, 40, *([0]*channels))
            img[10:30, 10:30] = 255
            contours = img.icontours()
            self.assertEqual(numpy.uint8, contours.dtype)
            self.assertEqual(img.shape, contours.shape)
            self.assertEqual([0, 255, 0, 255][:channels], contours[10, 15].tolist())
            self.assertEqual([0, 0, 0, 0][:channels], contours[20, 20].tolist())
            self.assertEqual([1, 2, 3], img.icontours(color=(1, 2, 3))[10, 15].tolist()[:3])

    # -----------------------------------------------------------------------

    def test_cartoon(self):
        for colorize in (True, False):
            self.assertEqual((30, 40, 3), self.img.icartoon(colorize).shape)
            img = self.img.ialpha(9).icartoon(colorize)
            self.assertEqual((30, 40, 4), img.shape)
            self.assertEqual(9, img[3, 4, 3])

# ---------------------------------------------------------------------------


class TestImageTag(unittest.TestCase):
    """Images put on another one."""

    def setUp(self):
        self.img = plain_image(40, 30, 1, 2, 3)
        self.other = plain_image(10, 6, 100, 110, 120)

    # -----------------------------------------------------------------------

    def test_paste(self):
        img = self.img.ipaste(self.other, (5, 7))
        self.assertEqual([1, 2, 3], img[7, 4].tolist())
        self.assertEqual([100, 110, 120], img[7, 5].tolist())
        self.assertEqual([100, 110, 120], img[12, 14].tolist())
        self.assertEqual([1, 2, 3], img[13, 14].tolist())
        self.assertEqual([1, 2, 3], self.img[7, 5].tolist())
        # resized
        img = self.img.ipaste(self.other, (5, 7, 2, 1))
        self.assertEqual(2, int((numpy.asarray(img)[:, :, 0] == 100).sum()))

    # -----------------------------------------------------------------------

    def test_paste_out_of_image(self):
        img = self.img.ipaste(self.other, (35, 28))
        self.assertEqual((40, 30), img.size())
        self.assertEqual(5 * 2, int((numpy.asarray(img)[:, :, 0] == 100).sum()))
        for coord in ((40, 0), (0, 30), (45, 45, 10, 10)):
            self.assertTrue(self.img == self.img.ipaste(self.other, coord))
        # the last column and the last row
        img = self.img.ipaste(self.other, (39, 0))
        self.assertEqual(6, int((numpy.asarray(img)[:, :, 0] == 100).sum()))
        img = self.img.ipaste(self.other, (0, 29))
        self.assertEqual(10, int((numpy.asarray(img)[:, :, 0] == 100).sum()))

    # -----------------------------------------------------------------------

    def test_paste_alpha(self):
        # only the pasted image has transparency: the image is still opaque
        img = self.img.ipaste(self.other.ialpha(100), (5, 7))
        self.assertEqual((30, 40, 4), img.shape)
        self.assertEqual([1, 2, 3, 255], img[7, 4].tolist())
        self.assertEqual([100, 110, 120, 100], img[7, 5].tolist())
        # only the image has transparency: the pasted one is still opaque
        img = self.img.ialpha(100).ipaste(self.other, (5, 7))
        self.assertEqual((30, 40, 4), img.shape)
        self.assertEqual([1, 2, 3, 100], img[7, 4].tolist())
        self.assertEqual([100, 110, 120, 255], img[7, 5].tolist())
        # both images have transparency
        img = self.img.ialpha(100).ipaste(self.other.ialpha(50), (5, 7))
        self.assertEqual([1, 2, 3, 100], img[7, 4].tolist())
        self.assertEqual([100, 110, 120, 50], img[7, 5].tolist())
        # nothing is pasted
        img = self.img.ipaste(self.other.ialpha(100), (40, 0))
        self.assertEqual([1, 2, 3, 255], img[7, 5].tolist())
        # the given images are not changed
        self.assertEqual((30, 40, 3), self.img.shape)
        self.assertEqual((6, 10, 3), self.other.shape)

    # -----------------------------------------------------------------------

    def test_paste_does_not_change_coord(self):
        for coord, expected in ((sppasCoords(35, 4), "(35,4)"), (sppasCoords(35, 4, 20, 20), "(35,4) (20,20)")):
            self.img.ipaste(self.other, coord)
            self.assertEqual(expected, str(coord))

    # -----------------------------------------------------------------------

    def test_overlay(self):
        img = self.img.ioverlay(self.other, (5, 7))
        self.assertEqual((30, 40, 4), img.shape)
        # rounding errors are only of 1
        self.assertTrue(numpy.allclose([1, 2, 3], img[7, 4, 0:3], atol=1))
        self.assertTrue(numpy.allclose([100, 110, 120], img[7, 5, 0:3], atol=1))
        # outside of the image
        img = self.img.ioverlay(self.other, (45, 7))
        self.assertTrue(numpy.allclose([1, 2, 3], img[:, :, 0:3], atol=1))

    # -----------------------------------------------------------------------

    def test_blend(self):
        self.assertEqual([50, 56, 62], self.img.iblend(self.other)[0, 0].tolist())
        img = self.img.iblend(self.other, weight1=1., weight2=0.1)
        self.assertEqual([11, 13, 15], img[0, 0].tolist())
        # one of the images has an alpha channel
        img = self.img.iblend(self.other.ialpha(100))
        self.assertEqual([50, 56, 62, 177], img[0, 0].tolist())
        img = self.img.ialpha(100).iblend(self.other)
        self.assertEqual([50, 56, 62, 177], img[0, 0].tolist())
        # a part of the image
        img = self.img.iblend(self.other, (5, 7), weight1=1., weight2=0.1)
        self.assertEqual([1, 2, 3], img[7, 4].tolist()[:3])
        self.assertEqual([11, 13, 15], img[7, 5].tolist()[:3])

    # -----------------------------------------------------------------------

    def test_surround_point(self):
        with self.assertRaises(sppasTypeError):
            self.img.surround_point("a", (9, 9, 9), 2)
        with self.assertRaises(sppasTypeError):
            self.img.surround_point((1, ), (9, 9, 9), 2)
        # only the circle
        self.img.surround_point((20, 15), (9, 9, 9), 2, radius=8)
        self.assertEqual([1, 2, 3], self.img[15, 20].tolist())
        self.assertEqual([9, 9, 9], self.img[15, 28].tolist())
        # a negative thickness means to fill in
        self.img.surround_point([20, 15], (8, 8, 8), -1, radius=8)
        self.assertEqual([8, 8, 8], self.img[15, 20].tolist())

    # -----------------------------------------------------------------------

    def test_surround(self):
        img = self.img.isurround([(5, 6, 20, 10, 0.5), (35, 20)], color=(9, 9, 9), thickness=2)
        self.assertEqual([9, 9, 9], img[6, 5].tolist())
        self.assertEqual([9, 9, 9], img[16, 25].tolist())
        self.assertEqual([1, 2, 3], img[11, 15].tolist())
        self.assertEqual([9, 9, 9], img[20, 35].tolist())
        self.assertEqual([1, 2, 3], self.img[6, 5].tolist())
        # filled
        img = self.img.isurround([(5, 6, 20, 10), (35, 20)], color=(9, 9, 9), thickness=-4)
        self.assertEqual([9, 9, 9], img[11, 15].tolist())
        self.assertEqual([9, 9, 9], img[20, 35].tolist())
        # the score is written
        img = self.img.blank_image(300, 200)
        with_score = img.isurround([(5, 6, 200, 100, 0.5)], score=True)
        self.assertFalse(with_score == img.isurround([(5, 6, 200, 100, 0.5)]))
        self.assertTrue(img.isurround([(5, 6, 200, 100)], score=True) == img.isurround([(5, 6, 200, 100, 0.5)]))

    # -----------------------------------------------------------------------

    def test_text(self):
        for thickness in (2, -2):
            img = self.img.blank_image(300, 200)
            img.put_text((20, 100), (9, 9, 9), thickness, "Text")
            self.assertGreater(int((img > 0).sum()), 0)

# ---------------------------------------------------------------------------


class TestImageTransparency(unittest.TestCase):

    def test_overlay(self):
        """The result is a mix of the colors if the other one is transparent."""
        back = plain_image(20, 10, 0, 100, 200, 255)
        other = plain_image(4, 4, 200, 100, 0, 51)
        img = back.ioverlay(other, (2, 3))
        self.assertTrue(numpy.allclose([40, 100, 160, 255], numpy.asarray(img)[4, 4], atol=1))
        self.assertTrue(numpy.allclose([0, 100, 200, 255], numpy.asarray(img)[2, 4], atol=1))
        # a fully transparent image is not visible
        img = back.ioverlay(other.ialpha(0), (2, 3))
        self.assertTrue(numpy.allclose(numpy.asarray(back), numpy.asarray(img), atol=1))

    # -----------------------------------------------------------------------

    def test_overlay_resized(self):
        """The other image has the size of the coords, and is cropped at the borders."""
        back = plain_image(20, 10, 0, 0, 0)
        img = back.ioverlay(plain_image(4, 4, 200, 200, 200), (15, 6, 8, 2))
        y, x = numpy.where(numpy.asarray(img)[:, :, 0] > 100)
        self.assertEqual((15, 19, 6, 7), (x.min(), x.max(), y.min(), y.max()))

    # -----------------------------------------------------------------------

    def test_cartoon(self):
        img = plain_image(20, 10, 0, 100, 200, 255)
        self.assertEqual(255, img.icartoon()[5, 5, 3])
        self.assertEqual(255, img.icartoon(colorize=False)[5, 5, 3])

# ---------------------------------------------------------------------------


class TestImagePosition(unittest.TestCase):
    """What is at the center of an image remains at its center."""

    def setUp(self):
        self.img = plain_image(40, 40, 0, 0, 0)
        self.img[16:24, 16:24] = 255

    # -----------------------------------------------------------------------

    def assertCentered(self, img, width, height):
        self.assertEqual((width, height), img.size())
        y, x = numpy.where(numpy.asarray(img)[:, :, 0] > 128)
        self.assertAlmostEqual((width - 1) / 2., (x.min() + x.max()) / 2., delta=1)
        self.assertAlmostEqual((height - 1) / 2., (y.min() + y.max()) / 2., delta=1)

    # -----------------------------------------------------------------------

    def test_resized(self):
        for method in ("izoom", "iextend", "icenter"):
            for w, h in ((40, 40), (80, 40), (40, 80), (20, 40), (40, 20), (80, 80), (20, 20)):
                self.assertCentered(getattr(self.img, method)(w, h), w, h)

    # -----------------------------------------------------------------------

    def test_rotated(self):
        for angle in (0, 45, 90, 180):
            self.assertCentered(self.img.irotate(angle, redimension=False), 40, 40)
        self.assertCentered(self.img.irotate(90), 40, 40)
        w, h = self.img.irotate(45).size()
        self.assertCentered(self.img.irotate(45), w, h)

    # -----------------------------------------------------------------------

    def test_rotated_clockwise(self):
        img = plain_image(40, 40, 0, 0, 0)
        img[0:10, 0:10] = 255
        rotated = img.irotate(90)
        # top-left becomes top-right
        self.assertEqual(255, rotated[5, 35, 0])
        self.assertEqual(0, rotated[5, 5, 0])
        self.assertEqual(0, rotated[35, 5, 0])

# ---------------------------------------------------------------------------


class TestImageFile(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.img = plain_image(4, 3, 1, 2, 3)

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def test_write_read(self):
        for img in (self.img, self.img.ialpha(255), self.img.ialpha(7)):
            filename = os.path.join(self.temp, "image.png")
            img.write(filename)
            self.assertTrue(img == sppasImage(filename=filename))

    # -----------------------------------------------------------------------

    def test_write_error(self):
        """No image file is created: an error is raised."""
        for name in ("image.toto", "image", os.path.join("unknown", "image.png"), "image.pgm"):
            filename = os.path.join(self.temp, name)
            with self.assertRaises(ImageWriteError):
                self.img.write(filename)
            self.assertFalse(os.path.exists(filename))

    # -----------------------------------------------------------------------

    def test_read_error(self):
        filename = os.path.join(self.temp, "image.png")
        with open(filename, "w") as f:
            f.write("this is not an image")
        with self.assertRaises(ImageReadError):
            sppasImage(filename=filename)
        with self.assertRaises(sppasTypeError):
            sppasImage(input_array=[1, 2, 3])
