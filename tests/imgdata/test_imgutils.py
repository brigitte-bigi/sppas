"""
:filename: sppas.src.imgdata.tests.test_imgutils.py
:author:   Florian Hocquet, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the image utility class.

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
import unittest
import numpy

from sppas.core.config import paths

from sppas.src.imgdata.image import sppasImage
from sppas.src.imgdata.coordinates import sppasCoords
from sppas.src.imgdata.imageutils import sppasImageCompare
from sppas.src.imgdata.imageutils import sppasCoordsCompare
from sppas.src.imgdata.imageutils import overlay
from sppas.src.imgdata.imageutils import rotate_bound

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestImageCompare(unittest.TestCase):

    IMAGE1 = os.path.join(DATA, "BrigitteBigiSlovenie2016.jpg")
    IMAGE2 = os.path.join(DATA, "BrigitteBigi_Aix2020.png")

    def test_compare_distance(self):
        img1 = sppasImage(filename=TestImageCompare.IMAGE1)
        img2 = sppasImage(filename=TestImageCompare.IMAGE2)

        comp = sppasImageCompare(img1, img2)
        # print(comp.compare_with_distance())
        # print(comp.compare_with_mse())
        # print(comp.compare_with_kld())
        # print(comp.compare_areas())
        # print(comp.compare_sizes())

    def test_compare_areas(self):
        img1 = sppasImage(0).blank_image(w=100, h=100)

        # 2 identical areas: score=1.
        img2 = img1.copy()
        self.assertEqual(1., sppasImageCompare(img1, img2).compare_areas())
        img2 = sppasImage(0).blank_image(w=10, h=1000)
        self.assertEqual(1., sppasImageCompare(img1, img2).compare_areas())

        # two different sizes, with img is large
        img1 = sppasImage(0).blank_image(w=1000, h=1000)

        img2 = sppasImage(0).blank_image(w=10, h=10)
        self.assertEqual(0.0001, sppasImageCompare(img1, img2).compare_areas())
        img2 = sppasImage(0).blank_image(w=200, h=200)
        self.assertEqual(0.04, sppasImageCompare(img1, img2).compare_areas())
        img2 = sppasImage(0).blank_image(w=800, h=800)
        self.assertEqual(0.64, sppasImageCompare(img1, img2).compare_areas())
        img2 = sppasImage(0).blank_image(w=1200, h=1200)
        self.assertEqual(0.69, round(sppasImageCompare(img1, img2).compare_areas(), 2))

        # two different sizes, with img is small
        img1 = sppasImage(0).blank_image(w=64, h=64)
        img2 = sppasImage(0).blank_image(w=16, h=16)
        self.assertEqual(0.0625, sppasImageCompare(img1, img2).compare_areas())
        img2 = sppasImage(0).blank_image(w=48, h=48)
        self.assertEqual(0.5625, sppasImageCompare(img1, img2).compare_areas())
        img2 = sppasImage(0).blank_image(w=128, h=128)
        self.assertEqual(0.25, sppasImageCompare(img1, img2).compare_areas())
        img2 = sppasImage(0).blank_image(w=1024, h=128)
        self.assertEqual(0.03125, sppasImageCompare(img1, img2).compare_areas())

    def test_compare_sizes(self):
        img1 = sppasImage(0).blank_image(w=100, h=100)

        # 2 identical sizes: score=1.
        img2 = img1.copy()
        self.assertEqual(1., sppasImageCompare(img1, img2).compare_sizes())

        # one very small, one big
        img2 = sppasImage(0).blank_image(w=10, h=1000)
        self.assertEqual(0.1, sppasImageCompare(img1, img2).compare_sizes())

        # one side identical, the other very different
        img2 = sppasImage(0).blank_image(w=100, h=1000)
        self.assertEqual(0.55, sppasImageCompare(img1, img2).compare_sizes())

        # two approaching sides
        img2 = sppasImage(0).blank_image(w=80, h=80)
        self.assertEqual(0.8, sppasImageCompare(img1, img2).compare_sizes())
        img2 = sppasImage(0).blank_image(w=120, h=120)
        self.assertEqual(0.833, round(sppasImageCompare(img1, img2).compare_sizes(), 3))

    def test_mse(self):
        img1 = sppasImage(0).blank_image(w=100, h=100)
        img2 = img1.copy()
        result = sppasImageCompare(img1, img2).mse()
        self.assertEqual(0., result)

        img1 = sppasImage(filename=TestImageCompare.IMAGE1)
        img2 = sppasImage(filename=TestImageCompare.IMAGE1)
        self.assertEqual(0., sppasImageCompare(img1, img2).mse())

        img1 = sppasImage(filename=TestImageCompare.IMAGE1)
        self.assertEqual(30697, int(sppasImageCompare(img1, img1.ired()).mse()))
        self.assertEqual(47176, int(sppasImageCompare(img1, img1.iblue()).mse()))
        self.assertEqual(10410, int(sppasImageCompare(img1, img1.igreen()).mse()))

        img2 = sppasImage(filename=TestImageCompare.IMAGE2)
        self.assertEqual(32221, int(sppasImageCompare(img2, img2.ired()).mse()))
        self.assertEqual(45220, int(sppasImageCompare(img2, img2.iblue()).mse()))
        self.assertEqual(6518, int(sppasImageCompare(img2, img2.igreen()).mse()))
        #
        # self.assertEqual(5817, int(sppasImageCompare(img1, img2).mse()))
        #
        # self.assertEqual(13742, int(sppasImageCompare(img1, img2.ired()).mse()))
        # self.assertEqual(17356, int(sppasImageCompare(img1, img2.iblue()).mse()))
        # self.assertEqual(6499, int(sppasImageCompare(img1, img2.igreen()).mse()))
        # self.assertEqual(10764, int(sppasImageCompare(img2, img1.ired()).mse()))
        # self.assertEqual(14563, int(sppasImageCompare(img2, img1.iblue()).mse()))
        # self.assertEqual(6013, int(sppasImageCompare(img2, img1.igreen()).mse()))

        # image is cropped
        w1, h1 = img1.size()
        self.assertEqual(2548, int(sppasImageCompare(img1, img1.icrop([12, 8, w1-20, h1+20])).mse()))

    def test_compare_with_mse(self):
        # 2 identical images: score=1.
        img1 = sppasImage(0).blank_image(w=100, h=100)
        img2 = img1.copy()
        result = sppasImageCompare(img1, img2).compare_with_mse()
        self.assertEqual(1., result)

        img1 = sppasImage(filename=TestImageCompare.IMAGE1)
        img2 = sppasImage(filename=TestImageCompare.IMAGE1)
        self.assertEqual(1., sppasImageCompare(img1, img2).compare_with_mse())

        # 2 close images: score is good or pretty good
        img1 = sppasImage(filename=TestImageCompare.IMAGE1)
        w1, h1 = img1.size()
        img2 = img1.icrop([12, 8, w1 - 20, h1 + 20])
        self.assertEqual(0.78, round(sppasImageCompare(img1, img2).compare_with_mse(), 2))
        img2 = img1.icrop([50, 88, w1 - 70, h1 + 20])
        self.assertEqual(0.29, round(sppasImageCompare(img1, img2).compare_with_mse(), 2))

        # 2 very different images: score is very low
        img1 = sppasImage(filename=TestImageCompare.IMAGE1)
        img2 = sppasImage(filename=TestImageCompare.IMAGE2)
        self.assertEqual(0.03, round(sppasImageCompare(img1, img2).compare_with_mse(), 2))

        # The same image but gamma changed: score is pretty good
        img1 = sppasImage(filename=TestImageCompare.IMAGE1)
        img2 = img1.igamma(1.5)
        self.assertEqual(0.29, round(sppasImageCompare(img1, img2).compare_with_mse(), 2))

    def test_compare_with_kld(self):
        img1 = sppasImage(filename=TestImageCompare.IMAGE1)
        img2 = sppasImage(filename=TestImageCompare.IMAGE2)

        # Identical images:
        result = sppasImageCompare(img1, img1).compare_with_kld()
        self.assertGreater(result, 0.95)
        print("* img1 vs img1: {}".format(result))
        result = sppasImageCompare(img2, img2).compare_with_kld()
        self.assertGreater(result, 0.95)
        print("* img2 vs img2: {}".format(result))

        # Different images:
        result1 = sppasImageCompare(img1, img2).compare_with_kld()
        print("* img1 vs img2: {}".format(result1))
        result2 = sppasImageCompare(img2, img1).compare_with_kld()
        self.assertEqual(result1, result2)
        self.assertLess(result1, 0.5)

        result = sppasImageCompare(img1, img1.inegative()).compare_with_kld()
        print("* img1 vs neg-img1: {}".format(result))
        result = sppasImageCompare(img2, img2.inegative()).compare_with_kld()
        print("* img2 vs neg-img2: {}".format(result))

# ---------------------------------------------------------------------------


def plain_image(w, h, *color):
    """Return an image with all its pixels of the given color."""
    return sppasImage(input_array=numpy.full((h, w, len(color)), color, dtype=numpy.uint8))

# ---------------------------------------------------------------------------


class TestCoordsCompare(unittest.TestCase):

    def test_coords(self):
        c1 = sppasCoords(10, 10, 10, 10)
        self.assertEqual(1., sppasCoordsCompare(c1, c1).compare_coords())
        self.assertEqual(0.5, sppasCoordsCompare(c1, sppasCoords(15, 10, 10, 10)).compare_coords())
        self.assertEqual(0., sppasCoordsCompare(c1, sppasCoords(25, 10, 10, 10)).compare_coords())
        self.assertEqual(-1, sppasCoordsCompare(None, c1).compare_coords())
        self.assertEqual(-1, sppasCoordsCompare(c1, None).compare_coords())

    # -----------------------------------------------------------------------

    def test_points(self):
        """Points have no area."""
        self.assertEqual(0., sppasCoordsCompare(sppasCoords(1, 1), sppasCoords(1, 1)).compare_coords())
        self.assertEqual(0., sppasCoordsCompare(sppasCoords(1, 1), sppasCoords(0, 0, 5, 5)).compare_coords())

    # -----------------------------------------------------------------------

    def test_areas_sizes(self):
        cmp = sppasCoordsCompare(sppasCoords(1, 1, 10, 20), sppasCoords(5, 5, 20, 40))
        self.assertEqual(0.25, cmp.compare_areas())
        self.assertEqual(0.5, cmp.compare_sizes())
        cmp = sppasCoordsCompare(sppasCoords(1, 1), sppasCoords(5, 5))
        self.assertEqual(0., cmp.compare_areas())
        self.assertEqual(0., cmp.compare_sizes())

# ---------------------------------------------------------------------------


class TestImageCompareLimits(unittest.TestCase):

    def test_single_color(self):
        """The images have only a red value."""
        red = plain_image(20, 10, 0, 0, 200)
        self.assertEqual(1., sppasImageCompare(red, red).compare_with_mse())
        self.assertEqual(0., sppasImageCompare(red, plain_image(20, 10, 0, 0, 100)).compare_with_mse())
        self.assertGreater(sppasImageCompare(red, red).score(), 0.95)

    # -----------------------------------------------------------------------

    def test_alpha(self):
        """The transparency has no effect on the scores."""
        img1 = sppasImage(filename=TestImageCompare.IMAGE1).iresize(60)
        img2 = img1.inegative()
        expected = sppasImageCompare(img1, img2).mse()
        self.assertGreater(expected, 0.)
        self.assertEqual(0., sppasImageCompare(img1, img1.ialpha(9)).mse())
        self.assertEqual(expected, sppasImageCompare(img1.ialpha(9), img2).mse())
        self.assertEqual(expected, sppasImageCompare(img1.ialpha(9), img2.ialpha(200)).mse())
        self.assertEqual(sppasImageCompare(img1, img2).score(),
                         sppasImageCompare(img1.ialpha(9), img2.ialpha(200)).score())

    # -----------------------------------------------------------------------

    def test_distance(self):
        black = plain_image(20, 10, 0, 0, 0)
        white = plain_image(20, 10, 255, 255, 255)
        gray = plain_image(20, 10, 51, 51, 51)
        self.assertEqual(1., sppasImageCompare(black, black).compare_with_distance())
        self.assertAlmostEqual(0., sppasImageCompare(black, white).compare_with_distance())
        self.assertAlmostEqual(0.8, sppasImageCompare(black, gray).compare_with_distance())
        self.assertAlmostEqual(0.8, sppasImageCompare(gray, black).compare_with_distance())
        self.assertAlmostEqual(0.2, sppasImageCompare(gray, white).compare_with_distance())

    # -----------------------------------------------------------------------

    def test_score(self):
        """The score is a weighted mean, in which the mse is twice the other ones."""
        img1 = sppasImage(filename=TestImageCompare.IMAGE1).iresize(60)
        cmp = sppasImageCompare(img1, img1.iresize(30).inegative())
        expected = (cmp.compare_areas() + cmp.compare_sizes() + cmp.compare_with_kld()
                    + (2. * cmp.compare_with_mse())) / 5.
        self.assertAlmostEqual(expected, cmp.score())
        self.assertAlmostEqual(0.25, cmp.compare_areas(), 1)
        self.assertAlmostEqual(0.5, cmp.compare_sizes(), 1)

    # -----------------------------------------------------------------------

    def test_rgb_values(self):
        """Each color has its own value."""
        img = sppasImage(input_array=numpy.array(
            [[[255, 0, 0], [0, 1, 0], [0, 255, 0], [0, 0, 1], [1, 2, 3]]], dtype=numpy.uint8))
        values = sppasImageCompare.img_to_rgb_values(img).tolist()
        self.assertEqual([255, 256, 255*256, 65536, 1 + 2*256 + 3*65536], values)
        self.assertEqual({5: 0.75, 7: 0.25}, sppasImageCompare.img_to_rgb_dict(numpy.array([5, 7, 5, 5])))

    # -----------------------------------------------------------------------

    def test_kld(self):
        img1 = plain_image(20, 10, 0, 0, 200)
        img2 = plain_image(20, 10, 0, 200, 0)
        same = sppasImageCompare(img1, img1).kld()
        self.assertLess(same, sppasImageCompare(img1, img2).kld())
        # the size of both images is used
        img3 = plain_image(200, 100, 0, 200, 0)
        self.assertNotEqual(sppasImageCompare(img1, img2).kld(), sppasImageCompare(img1, img3).kld())

# ---------------------------------------------------------------------------


class TestImageFunctions(unittest.TestCase):

    def test_overlay(self):
        back = plain_image(40, 30, 1, 2, 3)
        over = plain_image(10, 10, 100, 110, 120)
        img = overlay(back, over, 10, 5, 10, 10)
        # x is shifted at left: 10 - 6 = 4
        self.assertEqual([1, 2, 3], img[5, 3].tolist())
        self.assertEqual([100, 110, 120], img[5, 4].tolist())
        self.assertEqual([100, 110, 120], img[14, 13].tolist())
        self.assertEqual([1, 2, 3], img[14, 14].tolist())
        # out of the image
        img = overlay(plain_image(40, 30, 1, 2, 3), over, 38, 25, 10, 10)
        self.assertEqual((40, 30), img.size())
        self.assertEqual([100, 110, 120], img[29, 39].tolist())
        img = overlay(numpy.asarray(plain_image(40, 30, 1, 2, 3)), numpy.asarray(over), 1, 0, 10, 10)
        self.assertEqual([100, 110, 120], img[0, 0].tolist())

    # -----------------------------------------------------------------------

    def test_rotate_bound(self):
        img = plain_image(40, 30, 1, 2, 3)
        self.assertEqual((40, 30), rotate_bound(img, 90).shape[:2])
        self.assertEqual((30, 40), rotate_bound(img, 180).shape[:2])

    # -----------------------------------------------------------------------

    def test_rotate_bound_position(self):
        """What is at the top-left goes at the top-right."""
        img = plain_image(40, 20, 0, 0, 0)
        img[0:10, 0:10] = 255
        rotated = rotate_bound(img, 90)
        self.assertEqual((40, 20), rotated.shape[:2])
        self.assertEqual(255, rotated[5, 15, 0])
        self.assertEqual(0, rotated[5, 5, 0])
        self.assertEqual(0, rotated[35, 5, 0])
        self.assertEqual(0, rotated[35, 15, 0])
