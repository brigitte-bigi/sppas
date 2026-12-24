"""
:filename: sppas.src.imgdata.tests.test_images.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the sppasExtendedImage class.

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
import cv2
import numpy

from sppas.core.config import paths

from sppas.src.imgdata.image import sppasImage
from sppas.src.imgdata.images import sppasExtendedImage

# ---------------------------------------------------------------------------

MANUAL_CHECK_OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "manual-check-out")

# ---------------------------------------------------------------------------


def setUpModule():
    if os.path.exists(MANUAL_CHECK_OUT) is False:
        os.mkdir(MANUAL_CHECK_OUT)



# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestImages(unittest.TestCase):

    # a JPG image has no transparency, so shape is 3
    fn = os.path.join(DATA, "BrigitteBigiSlovenie2016.jpg")

    def test_init(self):
        img = cv2.imread(TestImages.fn)
        self.assertEqual(len(img), 803)

        i1 = sppasExtendedImage(input_array=img)
        self.assertIsInstance(i1, numpy.ndarray)
        self.assertIsInstance(i1, sppasImage)
        self.assertIsInstance(i1, sppasExtendedImage)
        self.assertEqual(len(img), len(i1))
        self.assertTrue(i1 == img)

    # -----------------------------------------------------------------------

    def test_overlays(self):
        image = sppasExtendedImage(filename=TestImages.fn)
        sample = os.path.join(paths.resources, "cuedspeech", "hand-lfpc-1.png")
        if os.path.exists(sample) is False:
            sample = os.path.join(DATA, "BrigitteBigi_Aix2020.png")
        other = sppasImage(filename=sample)

        from_coords = (100, 0, 200, 200)
        to_coords = (800, 800, 600, 600)

        results = image.ioverlays(other, from_coords, to_coords, 10)
        fnc = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-over")
        for i in range(len(results)):
            fnci = fnc + str(i+1) + ".jpg"
            results[i].write(fnci)

# ---------------------------------------------------------------------------


class TestImagesSequences(unittest.TestCase):

    def setUp(self):
        self.img = sppasExtendedImage(input_array=numpy.full((30, 40, 3), (10, 20, 30), dtype=numpy.uint8))
        self.other = sppasImage(input_array=numpy.full((4, 4, 3), 200, dtype=numpy.uint8))

    # -----------------------------------------------------------------------

    def test_fade_in(self):
        images = self.img.ifade_in(3, color=(110, 120, 230))
        self.assertEqual(3, len(images))
        self.assertEqual([110, 120, 230], images[0][0, 0].tolist())
        self.assertEqual([60, 70, 130], images[1][0, 0].tolist())
        self.assertEqual([10, 20, 30], images[2][0, 0].tolist())
        self.assertEqual([], self.img.ifade_in())
        images = self.img.ifade_in(1)
        self.assertEqual(1, len(images))
        self.assertTrue(images[0] == self.img)
        images = self.img.ifade_in(2)
        self.assertEqual([255, 255, 255], images[0][29, 39].tolist())
        self.assertTrue(images[1] == self.img)

    # -----------------------------------------------------------------------

    def test_overlays(self):
        def left(img):
            """Return the position (x, y) of the other image."""
            y, x = numpy.where(img[:, :, 0] > 100)
            return int(x.min()), int(y.min())

        # no intermediate images
        for nb in (0, 1, 2):
            images = self.img.ioverlays(self.other, (0, 0), (20, 10), nb)
            self.assertEqual([(0, 0), (20, 10)], [left(img) for img in images])
        images = self.img.ioverlays(self.other, (0, 0), (20, 10), 4)
        self.assertEqual([(0, 0), (4, 2), (8, 4), (12, 6), (16, 8), (20, 10)], [left(img) for img in images])
        # the same x
        images = self.img.ioverlays(self.other, (5, 0), (5, 10), 4)
        self.assertEqual([(5, 0), (5, 2), (5, 4), (5, 6), (5, 8), (5, 10)], [left(img) for img in images])
        images = self.img.ioverlays(self.other, (0, 0, 4, 4), (20, 10, 8, 8), 4, blur=True)
        self.assertEqual(6, len(images))

    # -----------------------------------------------------------------------

    def test_rotates_scales(self):
        images = self.img.irotates(0, 90, nb_img=4)
        self.assertEqual(6, len(images))
        self.assertEqual((40, 30), images[0].size())
        self.assertEqual((30, 40), images[-1].size())
        self.assertEqual(2, len(self.img.irotates(0, 90, nb_img=2)))
        images = self.img.iscales(2., nb_img=3)
        self.assertEqual([(40, 30), (50, 37), (60, 45), (70, 52), (80, 60)], [img.size() for img in images])
