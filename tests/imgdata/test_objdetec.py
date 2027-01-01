"""
:filename: sppas.src.imgdata.tests.test_objdetec.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the detection of objects in an image.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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
from sppas.core.coreutils import IOExtensionError
from sppas.core.coreutils import sppasError
from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasTypeError
from sppas.src.imgdata.coordinates import sppasCoords
from sppas.src.imgdata.image import sppasImage
from sppas.src.imgdata.objdetec import BaseObjectsDetector
from sppas.src.imgdata.objdetec import HaarCascadeDetector
from sppas.src.imgdata.objdetec import NeuralNetCaffeDetector
from sppas.src.imgdata.objdetec import NeuralNetONNXDetector
from sppas.src.imgdata.objdetec import NeuralNetTensorFlowDetector
from sppas.src.imgdata.objdetec import sppasImageObjectDetection

# ---------------------------------------------------------------------------


def create_image(w=100, h=100):
    return sppasImage(0).blank_image(w, h)

# ---------------------------------------------------------------------------


class CoordsDetector(BaseObjectsDetector):
    """A detector which always detects the given coordinates."""

    def __init__(self, *coords):
        super(CoordsDetector, self).__init__()
        self._extension = ".coords"
        self.expected = coords
        self.channels = 0

    def _set_detector(self, model):
        self._detector = model

    def _detection(self, image):
        self.channels = image.channel
        self._coords = [c.copy() for c in self.expected]

# ---------------------------------------------------------------------------


class ResultsDetector(NeuralNetCaffeDetector):
    """A detector with the given results of the network."""

    def __init__(self, *results):
        super(ResultsDetector, self).__init__()
        self._detector = "a network"
        self.results = numpy.array([[results]], dtype=float)

    def _net_detections(self, image):
        return self.results

# ---------------------------------------------------------------------------


class SeveralDetectors(sppasImageObjectDetection):
    """Use several detectors which don't need a model."""

    def __init__(self, *detectors):
        super(SeveralDetectors, self).__init__()
        self._detector = dict()
        for i, detector in enumerate(detectors):
            detector.load_model(__file__)
            self._detector[detector] = ("d{:d}".format(i), True)

# ---------------------------------------------------------------------------


class ModelTestCase(unittest.TestCase):
    """Base of the tests which need the file of a model."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def create_model(self, name, content="a"):
        filename = os.path.join(self.temp, name)
        with open(filename, "w") as f:
            f.write(content)
        return filename

# ---------------------------------------------------------------------------


class TestBaseObjectsDetector(ModelTestCase):

    def create_detector(self, *coords):
        detector = CoordsDetector(*coords)
        detector.load_model(self.create_model("m.coords"))
        return detector

    # -----------------------------------------------------------------------

    def test_init(self):
        detector = BaseObjectsDetector()
        self.assertEqual("", detector.get_extension())
        self.assertEqual(0.05, detector.get_min_ratio())
        self.assertEqual(0.28, detector.get_min_score())
        self.assertEqual(0, len(detector))
        self.assertIsNone(detector.get_best())
        self.assertIsNone(detector.get_confidence())
        self.assertIsNone(detector.filter_confidence())
        with self.assertRaises(sppasError):
            detector.detect(create_image())

    # -----------------------------------------------------------------------

    def test_filters_values(self):
        detector = BaseObjectsDetector()
        for setter, getter in ((detector.set_min_ratio, detector.get_min_ratio),
                               (detector.set_min_score, detector.get_min_score)):
            for value in (0, 1, 0.5):
                setter(value)
                self.assertEqual(value, getter())
            for value in (-0.1, 1.1):
                with self.assertRaises(IntervalRangeException):
                    setter(value)
            for value in ("a", None, [1]):
                with self.assertRaises(sppasTypeError):
                    setter(value)
            self.assertEqual(0.5, getter())

    # -----------------------------------------------------------------------

    def test_load_model(self):
        detector = CoordsDetector()
        for name in ("m.coords", "M.COORDS"):
            detector.load_model(self.create_model(name))
        with self.assertRaises(IOExtensionError):
            detector.load_model(self.create_model("m.txt"))
        with self.assertRaises(sppasIOError):
            detector.load_model(os.path.join(self.temp, "unknown.coords"))

    # -----------------------------------------------------------------------

    def test_detect(self):
        detector = self.create_detector(
            sppasCoords(1, 1, 5, 5, 0.5), sppasCoords(2, 2, 5, 5, 0.9),
            sppasCoords(3, 3, 5, 5, 0.1), sppasCoords(4, 4, 5, 5, 0.28))
        detector.detect(create_image())
        # sorted and filtered
        self.assertEqual([0.9, 0.5], [c.get_confidence() for c in detector])
        self.assertTrue(sppasCoords(1, 1, 5, 5) in detector)
        self.assertFalse(sppasCoords(3, 3, 5, 5) in detector)
        self.assertEqual("(2,2) (5,5): 0.900000\n(1,1) (5,5): 0.500000", str(detector))
        # the results are not added to the previous ones
        detector.detect(numpy.asarray(create_image()))
        self.assertEqual(2, len(detector))
        detector.invalidate()
        self.assertEqual(0, len(detector))
        with self.assertRaises(sppasTypeError):
            detector.detect("image")

    # -----------------------------------------------------------------------

    def test_detect_alpha(self):
        detector = self.create_detector()
        detector.detect(create_image().ialpha(100))
        self.assertEqual(3, detector.channels)

    # -----------------------------------------------------------------------

    def test_get_best(self):
        detector = self.create_detector(sppasCoords(1, 1, 5, 5, 0.5), sppasCoords(2, 2, 5, 5, 0.9))
        detector.detect(create_image())
        self.assertEqual((2, 2, 5, 5), detector.get_best())
        self.assertEqual([(2, 2, 5, 5), (1, 1, 5, 5), None], detector.get_best(3))
        # they are copies
        detector.get_best().x = 50
        detector.get_best(2)[0].x = 50
        detector.get_confidence(0.6)[0].x = 50
        self.assertEqual(2, detector[0].x)
        self.assertEqual([(2, 2, 5, 5)], detector.get_confidence(0.5))

    # -----------------------------------------------------------------------

    def test_filter_best(self):
        detector = self.create_detector(sppasCoords(1, 1, 5, 5, 0.5), sppasCoords(2, 2, 5, 5, 0.9))
        detector.detect(create_image())
        for nb in (3, 2):
            detector.filter_best(nb)
            self.assertEqual(2, len(detector))
        detector.filter_best()
        self.assertEqual([(2, 2, 5, 5)], list(detector))

# ---------------------------------------------------------------------------


class TestHaarCascadeDetector(ModelTestCase):

    def test_wrong_model(self):
        for content in ("this is not xml", "<a/>"):
            with self.assertRaises(sppasError):
                HaarCascadeDetector().load_model(self.create_model("m.xml", content))

    # -----------------------------------------------------------------------

    def test_normalize_weights(self):
        detector = HaarCascadeDetector()
        scores = detector.normalize_weights([1., 2., 3.])
        self.assertEqual([0.2807, 0.6341, 0.9874], [round(s, 4) for s in scores])
        self.assertEqual(scores, detector.normalize_weights((1., 2., 3.)))
        self.assertEqual([], detector.normalize_weights([]))
        # a null weight is the lowest one
        self.assertEqual([0.28, 0.9909], [round(s, 4) for s in detector.normalize_weights([0., 1.])])
        # the same weights have the same scores
        for weights in ([5.], [0.], [5., 5.], [0., 0.]):
            for score in detector.normalize_weights(weights):
                self.assertAlmostEqual(0.39966, score, 4)

# ---------------------------------------------------------------------------


class TestNeuralNetDetector(ModelTestCase):

    def test_wrong_model(self):
        for detector, name, proto in ((NeuralNetCaffeDetector(), "m.caffemodel", "m.prototxt"),
                                      (NeuralNetTensorFlowDetector(), "m.pb", "m.pbtxt")):
            model = self.create_model(name)
            with self.assertRaises(sppasIOError):
                detector.load_model(model)
            self.create_model(proto)
            with self.assertRaises(sppasError):
                detector.load_model(model)
        with self.assertRaises(sppasError):
            NeuralNetONNXDetector().load_model(self.create_model("m.onnx"))

    # -----------------------------------------------------------------------

    def test_coords(self):
        """Each result has the score, then the left, top, right and bottom."""
        detector = ResultsDetector([0, 1, 0.5, 0.1, 0.2, 0.3, 0.6], [0, 1, 0.9, 0.5, 0.5, 0.9, 0.7])
        detector.detect(create_image(200, 100))
        self.assertEqual([(100, 50, 80, 20), (20, 20, 40, 40)], list(detector))
        self.assertEqual([0.9, 0.5], [c.get_confidence() for c in detector])

    # -----------------------------------------------------------------------

    def test_coords_before_the_image(self):
        """Only the part which is in the image."""
        detector = ResultsDetector([0, 1, 0.9, -0.1, -0.2, 0.5, 0.6])
        detector.detect(create_image())
        self.assertEqual([(0, 0, 50, 60)], list(detector))

    # -----------------------------------------------------------------------

    def test_wrong_results(self):
        # right is before left; too small; rounding error of the score
        detector = ResultsDetector([0, 1, 0.9, 0.5, 0.5, 0.1, 0.9], [0, 1, 0.9, 0.5, 0.5, 0.9, 0.1],
                                   [0, 1, 0.9, 0.1, 0.1, 0.12, 0.9], [0, 1, 1.0001, 0.1, 0.1, 0.5, 0.5])
        detector.detect(create_image())
        self.assertEqual([(10, 10, 40, 40)], list(detector))
        self.assertEqual(1., detector[0].get_confidence())

    # -----------------------------------------------------------------------

    def test_overlapped(self):
        """The smallest one is ignored."""
        detector = ResultsDetector([0, 1, 0.9, 0.12, 0.12, 0.4, 0.4], [0, 1, 0.8, 0.1, 0.1, 0.5, 0.5],
                                   [0, 1, 0.7, 0.6, 0.6, 0.9, 0.9])
        detector.detect(create_image())
        self.assertEqual([0.8, 0.7], [c.get_confidence() for c in detector])

# ---------------------------------------------------------------------------


class TestImageObjectDetection(ModelTestCase):

    def test_no_model(self):
        detector = sppasImageObjectDetection()
        self.assertEqual(0, detector.get_nb_recognizers())
        self.assertEqual(0, detector.get_nb_enabled_recognizers())
        self.assertEqual([], detector.get_recognizer_names())
        self.assertEqual([], detector.get_enabled_recognizer_names())
        self.assertIsNone(detector.get_recognizer("a"))
        self.assertFalse(detector.enable_recognizer("a"))
        with self.assertRaises(sppasError):
            detector.detect(create_image())

    # -----------------------------------------------------------------------

    def test_extensions(self):
        self.assertEqual([".xml", ".caffemodel", ".pb", ".onnx"], sppasImageObjectDetection.extensions())
        for name, expected in (("m.xml", HaarCascadeDetector), ("M.CaffeModel", NeuralNetCaffeDetector),
                               ("m.pb", NeuralNetTensorFlowDetector), ("m.onnx", NeuralNetONNXDetector)):
            detector = sppasImageObjectDetection.create_recognizer_from_extension(name)
            self.assertIs(expected, type(detector))
        with self.assertRaises(IOExtensionError):
            sppasImageObjectDetection.create_recognizer_from_extension("m.txt")

    # -----------------------------------------------------------------------

    def test_enable(self):
        detector = TestSeveralDetectors.create(sppasCoords(1, 1, 50, 50, 0.5), sppasCoords(60, 60, 30, 30, 0.6))
        self.assertEqual(["d0", "d1"], detector.get_recognizer_names())
        self.assertTrue(detector.enable_recognizer("d1"))
        self.assertFalse(detector.enable_recognizer("d1", False))
        self.assertEqual(2, detector.get_nb_recognizers())
        self.assertEqual(1, detector.get_nb_enabled_recognizers())
        self.assertEqual(["d0"], detector.get_enabled_recognizer_names())
        self.assertEqual((60, 60, 30, 30), detector.get_recognizer("d1").expected[0])
        self.assertEqual((1, 1, 50, 50), detector.get_recognizer("d0").expected[0])
        detector.detect(create_image())
        self.assertEqual([(1, 1, 50, 50)], list(detector))

# ---------------------------------------------------------------------------


class TestSeveralDetectors(unittest.TestCase):
    """The results of the detectors are combined."""

    @staticmethod
    def create(*coords):
        """Return an object detection with a detector for each of the coords."""
        detectors = list()
        for c in coords:
            detector = CoordsDetector(c)
            detector._extension = ".py"
            detectors.append(detector)
        return SeveralDetectors(*detectors)

    # -----------------------------------------------------------------------

    def test_distinct(self):
        detector = self.create(sppasCoords(1, 1, 50, 50, 0.5), sppasCoords(60, 60, 30, 30, 0.6))
        detector.detect(create_image())
        self.assertEqual([0.6, 0.5], [c.get_confidence() for c in detector])

    # -----------------------------------------------------------------------

    def test_overlapped(self):
        """Only one object is kept, with the scores of all of them."""
        detector = self.create(sppasCoords(1, 1, 50, 50, 0.3), sppasCoords(2, 2, 50, 50, 0.4))
        detector.detect(create_image())
        self.assertEqual(1, len(detector))
        self.assertAlmostEqual(0.7, detector[0].get_confidence())

    # -----------------------------------------------------------------------

    def test_overlapped_best(self):
        """The coordinates are the ones of the best object."""
        best, second, third = (sppasCoords(10, 10, 40, 40, 0.5), sppasCoords(14, 12, 40, 40, 0.4),
                               sppasCoords(18, 14, 40, 40, 0.3))
        large = sppasCoords(5, 5, 70, 70, 0.4)
        for coords in ((best, second), (second, best), (best, large), (large, best),
                       (best, second, third), (third, second, best), (second, best, third)):
            with self.subTest(coords=[str(c) for c in coords]):
                detector = self.create(*coords)
                detector.detect(create_image())
                self.assertEqual([(10, 10, 40, 40)], list(detector))
                expected = sum(c.get_confidence() for c in coords) / (len(coords) - 1)
                self.assertAlmostEqual(expected, detector[0].get_confidence())

    # -----------------------------------------------------------------------

    def test_overlapped_by_an_ignored_one(self):
        """An object which is ignored has no effect on the other ones."""
        detector = self.create(sppasCoords(10, 10, 40, 40, 0.9), sppasCoords(25, 10, 40, 40, 0.8),
                               sppasCoords(40, 10, 40, 40, 0.7))
        detector.detect(create_image())
        self.assertEqual([(10, 10, 40, 40), (40, 10, 40, 40)], list(detector))

    # -----------------------------------------------------------------------

    def test_min_score(self):
        """The minimum score is the one of all the detectors."""
        detector = self.create(sppasCoords(1, 1, 40, 40, 0.5), sppasCoords(50, 50, 40, 40, 0.25))
        detector.detect(create_image())
        self.assertEqual(1, len(detector))
        detector.set_min_score(0.2)
        detector.detect(create_image())
        self.assertEqual([0.5, 0.25], [c.get_confidence() for c in detector])
        with self.assertRaises(IntervalRangeException):
            detector.set_min_score(-0.1)

    # -----------------------------------------------------------------------

    def test_normalized_scores(self):
        """The score is divided by the number of detectors - 1."""
        coords = [sppasCoords(1, 1, 30, 30, 0.9), sppasCoords(2, 2, 30, 30, 0.9), sppasCoords(60, 60, 30, 30, 0.5)]
        detector = self.create(*coords)
        detector.detect(create_image())
        self.assertEqual(1, len(detector))
        self.assertAlmostEqual(0.9, detector[0].get_confidence())
        for value in (-1, 101):
            with self.assertRaises(IntervalRangeException):
                detector.filter_overlapped(value)
