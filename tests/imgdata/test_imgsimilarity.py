"""
:filename: sppas.src.imgdata.tests.test_imgsimilarity.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the similarity between images.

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
import numpy

from sppas.core.coreutils import IntervalRangeException
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.src.imgdata.coordinates import sppasCoords
from sppas.src.imgdata.image import sppasImage
from sppas.src.imgdata.imgsimilarity import ImagesFIFO
from sppas.src.imgdata.imgsimilarity import sppasImagesSimilarity

# ---------------------------------------------------------------------------


def create_image(seed, w=60, h=50):
    """Return an image with random colors, always the same ones for a seed."""
    values = numpy.random.RandomState(seed).randint(0, 256, (h, w, 3))
    return sppasImage(input_array=values.astype(numpy.uint8))

# ---------------------------------------------------------------------------


class TestImagesFIFO(unittest.TestCase):

    def test_queue(self):
        fifo = ImagesFIFO(2)
        self.assertEqual(0, len(fifo))
        self.assertIsNone(fifo.get_ref_image())
        images = [create_image(i) for i in range(3)]
        for img in images:
            fifo.add(img)
        # only the last ones; the first one is the reference
        self.assertEqual(2, len(fifo))
        self.assertFalse(images[0] in fifo)
        self.assertTrue(images[1] in fifo)
        self.assertTrue(images[2].copy() in fifo)
        self.assertTrue(images[0] == fifo.get_ref_image())
        fifo.add(images[1], reference=True)
        self.assertTrue(images[1] == fifo.get_ref_image())
        with self.assertRaises(sppasTypeError):
            fifo.add("image")

    # -----------------------------------------------------------------------

    def test_size(self):
        """The default size is used if the given one is not valid."""
        img = create_image(1)
        for size, expected in ((-1, 20), (51, 20), (50, 30), (0, 0)):
            fifo = ImagesFIFO(size)
            for i in range(30):
                fifo.add(img)
            self.assertEqual(expected, len(fifo))

    # -----------------------------------------------------------------------

    def test_coords(self):
        fifo = ImagesFIFO()
        c = sppasCoords(1, 2, 3, 4)
        for setter, getter in ((fifo.set_cur_coords, fifo.get_cur_coords), (fifo.set_ref_coords, fifo.get_ref_coords)):
            self.assertIsNone(getter())
            setter(c)
            self.assertEqual(c, getter())
            with self.assertRaises(sppasTypeError):
                setter((1, 2, 3, 4))
            setter(None)
            self.assertIsNone(getter())

# ---------------------------------------------------------------------------


class SimilarityTestCase(unittest.TestCase):
    """Base of the tests of the similarity: create the identifiers."""

    def setUp(self):
        self.similarity = sppasImagesSimilarity()

    # -----------------------------------------------------------------------

    def add_kids(self, *images):
        """Add a new identifier for each of the images."""
        return [self.add_kid(img) for img in images]

    # -----------------------------------------------------------------------

    def add_kid(self, *images):
        kid = self.similarity.create_identifier()
        for img in images:
            self.similarity.add_image(kid, img)
        return kid

# ---------------------------------------------------------------------------


class TestImagesSimilarity(SimilarityTestCase):

    def test_identifiers(self):
        self.assertEqual(["id001", "id002"], self.add_kids(create_image(1), create_image(2)))
        self.assertEqual(["id001", "id002"], self.similarity.get_known_identifiers())
        self.assertEqual(["id001", "id002"], list(self.similarity))
        self.similarity.remove_identifier("id001")
        self.similarity.remove_identifier("unknown")
        self.assertEqual(1, len(self.similarity))
        self.assertTrue("id002" in self.similarity)
        self.assertFalse("id001" in self.similarity)
        # an identifier is never used twice
        self.assertEqual("id003", self.add_kid())
        self.assertEqual(1, self.similarity.get_nb_images("id002"))
        self.assertEqual(0, self.similarity.get_nb_images("id003"))
        self.assertIsNone(self.similarity.get_ref_image("id003"))

    # -----------------------------------------------------------------------

    def test_unknown_identifier(self):
        s = self.similarity
        kid = self.add_kid()
        for method, args in ((s.add_image, [create_image(1)]), (s.get_nb_images, []), (s.get_ref_image, []),
                             (s.get_cur_coords, []), (s.set_cur_coords, [None]), (s.get_ref_coords, []),
                             (s.set_ref_coords, [None]), (s.compare_kids_coords, [kid]),
                             (s.compare_kids_images, [kid])):
            with self.assertRaises(sppasKeyError):
                method("unknown", *args)
        with self.assertRaises(sppasKeyError):
            s.compare_kids_coords(kid, "unknown")
        with self.assertRaises(sppasKeyError):
            s.compare_kids_images(kid, "unknown")

    # -----------------------------------------------------------------------

    def test_compare_kids(self):
        k1, k2, k3 = self.add_kids(create_image(1), create_image(1), create_image(2))
        k4 = self.add_kid()
        s = self.similarity
        self.assertGreater(s.compare_kids_images(k1, k2), 0.7)
        self.assertLess(s.compare_kids_images(k1, k3), s.compare_kids_images(k1, k2))
        self.assertEqual(0., s.compare_kids_images(k1, k4))
        self.assertEqual(0., s.compare_kids_coords(k1, k2))
        for kid in (k1, k2):
            s.set_ref_coords(kid, sppasCoords(10, 10, 50, 50))
        self.assertEqual(0.5, s.compare_kids_coords(k1, k2))
        for kid in (k1, k2):
            s.set_cur_coords(kid, sppasCoords(20, 10, 50, 50))
        self.assertEqual(1., s.compare_kids_coords(k1, k2))

    # -----------------------------------------------------------------------

    def test_predict_nothing(self):
        """There is no known identifier, or nothing to compare with."""
        img = create_image(1)
        c = sppasCoords(1, 1, 5, 5)
        for i in range(2):
            self.assertEqual((None, 0.), self.similarity.predict_compare_images(img))
            self.assertEqual((None, 0.), self.similarity.predict_compare_coords(c))
            self.assertEqual((None, 0.), self.similarity.predict_recognizer(img))
            self.assertEqual((None, 0.), self.similarity.identify(img, c))
            self.add_kid()

    # -----------------------------------------------------------------------

    def test_predict_images(self):
        images = [create_image(1), create_image(2, 90, 20), create_image(3, 10, 80)]
        kids = self.add_kids(*images)
        for img, kid in zip(images, kids):
            predicted, score = self.similarity.predict_compare_images(img)
            self.assertEqual(kid, predicted)
            self.assertGreater(score, 0.7)

    # -----------------------------------------------------------------------

    def test_predict_images_score(self):
        """The score of an identifier doesn't depend on the other ones."""
        img = create_image(1)
        self.similarity.set_score_level(0.)
        self.add_kid(create_image(2))
        _, expected = self.similarity.predict_compare_images(img)
        # no reference image, and its score is 0
        self.similarity.remove_identifier("id001")
        self.add_kid()
        self.add_kid(create_image(2))
        self.assertEqual(("id003", expected), self.similarity.predict_compare_images(img))

    # -----------------------------------------------------------------------

    def test_predict_coords(self):
        k1, k2 = self.add_kid(), self.add_kid()
        s = self.similarity
        s.set_ref_coords(k1, sppasCoords(10, 10, 50, 50))
        s.set_cur_coords(k2, sppasCoords(200, 10, 50, 50))
        self.assertEqual((k1, 1.), s.predict_compare_coords(sppasCoords(10, 10, 50, 50)))
        self.assertEqual((k2, 1.), s.predict_compare_coords(sppasCoords(200, 10, 50, 50)))
        s.set_cur_coords(k1, sppasCoords(400, 10, 50, 50))
        self.assertEqual((k1, 0.6), s.predict_compare_coords(sppasCoords(400, 10, 50, 50)))
        # the score is too low
        self.assertEqual((None, 0.), s.predict_compare_coords(sppasCoords(10, 10, 50, 50)))
        s.set_score_level(0.3)
        self.assertEqual((k1, 0.4), s.predict_compare_coords(sppasCoords(10, 10, 50, 50)))
        for value in (-0.1, 1.1):
            with self.assertRaises(IntervalRangeException):
                s.set_score_level(value)

    # -----------------------------------------------------------------------

    def test_identify(self):
        images = [create_image(1), create_image(2, 90, 20)]
        k1, k2 = self.add_kids(*images)
        s = self.similarity
        s.set_ref_coords(k1, sppasCoords(10, 10, 50, 50))
        s.set_ref_coords(k2, sppasCoords(200, 10, 50, 50))
        self.assertEqual((k1, 1.), s.identify(images[0], sppasCoords(10, 10, 50, 50)))
        self.assertEqual((k2, 1.), s.identify(coords=sppasCoords(200, 10, 50, 50)))
        # image and coords are predicting 2 different kids
        self.assertEqual((k2, 0.5), s.identify(images[0], sppasCoords(200, 10, 50, 50)))
        # only the image is recognized
        kid, score = s.identify(images[0], sppasCoords(500, 500, 5, 5))
        self.assertEqual(k1, kid)
        self.assertGreater(score, 0.7)

# ---------------------------------------------------------------------------


class TestRecognizer(SimilarityTestCase):
    """Tests of the recognizer of OpenCV."""

    def test_train_nothing(self):
        """No identifier or no image: there is no recognizer."""
        self.similarity.train_recognizer()
        self.assertEqual((None, 0.), self.similarity.identify(create_image(1)))
        self.add_kid()
        self.similarity.train_recognizer()
        self.assertEqual((None, 0.), self.similarity.predict_recognizer(create_image(1)))

    # -----------------------------------------------------------------------

    def test_recognizer(self):
        images = [create_image(i) for i in range(3)]
        k1 = self.add_kid(images[0])
        self.add_kid()
        k3 = self.add_kid(images[1], images[2])
        self.similarity.train_recognizer()
        for img, kid in zip(images, (k1, k3, k3)):
            self.assertEqual((kid, 1.), self.similarity.predict_recognizer(img))
            self.assertEqual((kid, 1.), self.similarity.identify(img))
        self.assertEqual((None, 0), self.similarity.predict_recognizer(sppasImage(0)))

    # -----------------------------------------------------------------------

    def test_recognizer_reference(self):
        """The reference image belongs to its identifier, even if it is not in the queue."""
        reference = create_image(1)
        kid = self.similarity.create_identifier(1)
        self.similarity.add_image(kid, reference)
        self.similarity.add_image(kid, create_image(2))
        other = self.add_kid(create_image(3))
        self.similarity.train_recognizer()
        self.assertEqual((kid, 1.), self.similarity.predict_recognizer(reference))
        self.assertEqual((other, 1.), self.similarity.predict_recognizer(create_image(3)))

# ---------------------------------------------------------------------------


class TestWriteImages(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.mkdtemp()

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def test_write(self):
        similarity = sppasImagesSimilarity()
        kid = similarity.create_identifier()
        similarity.add_image(kid, create_image(1))
        similarity.add_image(kid, create_image(2))
        # no image
        similarity.create_identifier()
        folder = os.path.join(self.temp, "kids")
        similarity.write(folder)
        self.assertEqual(["id001_00.png", "id001_01.png", "id001_ref.png"], sorted(os.listdir(folder)))
        self.assertTrue(create_image(1) == sppasImage(filename=os.path.join(folder, "id001_ref.png")))
