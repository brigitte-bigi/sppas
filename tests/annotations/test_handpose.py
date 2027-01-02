"""
:filename: tests.annotations.test_handpose.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Hand & Pose automatic annotation.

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

import contextlib
import io
import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy

from sppas.bin.handpose import handpose
from sppas.core.config import annots
from sppas.core.config import paths
from sppas.core.coreutils import info
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations import sppasParam
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.imgdata import sppasImage
from sppas.src.videodata import sppasSightsVideoBuffer
from sppas.src.videodata import sppasVideoReaderBuffer
from sppas.src.videodata import sppasVideoWriter

from sppas.src.annotations.HandPose import sppasHandPose
from sppas.src.annotations.HandPose.imgsightswriter import sppasHandsSightsImageWriter
from sppas.src.annotations.HandPose.mphanddetect import MediaPipeHandPoseDetector
from tests.resources.folder_case import FolderTestCase
from tests.videodata.test_video import use_trash

# ---------------------------------------------------------------------------

MANUAL_CHECK_OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "manual-check-out")

# ---------------------------------------------------------------------------


def setUpModule():
    if os.path.exists(MANUAL_CHECK_OUT) is False:
        os.mkdir(MANUAL_CHECK_OUT)




# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
HAND_MODEL = os.path.join(paths.resources, "faces", "hand_landmarker.task")
POSE_MODEL = os.path.join(paths.resources, "faces", "pose_landmarker_full.task")

# ---------------------------------------------------------------------------


class TestMediaPipeHandDetection(unittest.TestCase):

    def test_init(self):
        d = MediaPipeHandPoseDetector()
        self.assertIsNone(d._detector)

        with MediaPipeHandPoseDetector() as mhp:
            self.assertIsInstance(mhp, MediaPipeHandPoseDetector)
            self.assertIsNone(mhp._detector)

    def test_set_detector(self):
        md = MediaPipeHandPoseDetector()
        md._set_detector(HAND_MODEL, POSE_MODEL)
        self.assertIsNotNone(md._detector)

    def test_instantiate(self):
        md = MediaPipeHandPoseDetector()
        with self.assertRaises(IOError):
            md.load_model("whatever")

        with MediaPipeHandPoseDetector() as mhp:
            self.assertIsInstance(mhp, MediaPipeHandPoseDetector)
            self.assertIsNone(mhp._detector)
            mhp.load_model(HAND_MODEL, POSE_MODEL)
            self.assertIsNotNone(mhp._detector)

    def test_z(self):
        """The z of a sight can be negative: it is closer to the camera than the origin."""
        z_values = (0., 0.1, -0.1)
        marks = [SimpleNamespace(x=0.5, y=0.25, z=z_values[i % 3], visibility=0.8) for i in range(33)]
        image = sppasImage(input_array=numpy.zeros((100, 200, 3), dtype=numpy.uint8))
        detector = MediaPipeHandPoseDetector()
        detector._detector = SimpleNamespace(
            detect=lambda img: SimpleNamespace(hand_landmarks=[marks[:21]], handedness=[]))
        detector._pose_detector = SimpleNamespace(
            detect=lambda img: SimpleNamespace(pose_landmarks=[marks]))

        # without the mesh mode, there is no z
        self.assertTrue(detector._detect_hands(image))
        self.assertIsNone(detector.get_hand_sights(0).get_z())

        detector.invalidate()
        detector.enable_mesh()
        self.assertTrue(detector._detect_hands(image))
        self.assertEqual([0, 20, -20] * 7, detector.get_hand_sights(0).get_z())
        self.assertTrue(detector._detect_pose(image))
        self.assertEqual([0, 20, -20] * 11, detector.get_pose_sights().get_z())

    def test_hand_detection(self):
        md = MediaPipeHandPoseDetector()
        md.load_model(HAND_MODEL, POSE_MODEL)

        # Only one hand in the image
        fn = os.path.join(DATA, "handcue-5.png")
        img = sppasImage(filename=fn)
        md.detect_hands(img)
        self.assertEqual(1, len(md))
        fn = os.path.join(MANUAL_CHECK_OUT, "handcue-5-md.png")
        w = sppasHandsSightsImageWriter()
        w.set_options(tag=True, xra=False, csv=False)
        w.write(img, [md.get_hand_sights(i) for i in range(len(md))], fn)

        fn = os.path.join(DATA, "BrigitteBigi-Slovenie2016.jpg")
        img = sppasImage(filename=fn)
        md.detect_hands(img)
        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-hand.png")
        w = sppasHandsSightsImageWriter()
        w.set_options(tag=True, xra=False, csv=False)
        img = w.write_tagged_img(img, [md.get_hand_sights(i) for i in range(len(md))], fn)
        w.write_tagged_img(img, [md.get_hand_coordinates(i) for i in range(len(md))], fn)
        self.assertEqual(1, len(md))

    def test_multihands_detection(self):
        md = MediaPipeHandPoseDetector()
        md.load_model(HAND_MODEL, POSE_MODEL)
        fn = os.path.join(DATA, "BrigitteBigi_Aix2020.png")

        # Multi-speaker: many hands! There are 6 in the image.
        img = sppasImage(filename=fn)
        md.detect_hands(img)
        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigi_Aix2020-hand.png")
        w = sppasHandsSightsImageWriter()
        w.set_options(tag=True, xra=True, csv=True)
        # w.write(img, [[md.get_hand_sights(i) for i in range(len(md))], [md.get_hand_coordinates(i) for i in range(len(md))]], fn)
        img = w.write_tagged_img(img, [md.get_hand_sights(i) for i in range(len(md))], fn)
        w.write_tagged_img(img, [md.get_hand_coordinates(i) for i in range(len(md))], fn)
        self.assertEqual(6, len(md))

    def test_pose_detection(self):
        md = MediaPipeHandPoseDetector()
        md.load_model(HAND_MODEL, POSE_MODEL)

        fn = os.path.join(DATA, "BrigitteBigi-Slovenie2016.jpg")
        img = sppasImage(filename=fn)
        md.detect_pose(img)
        self.assertEqual(2, len(md))   # 1 pose == 2 hands!
        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-pose.png")
        w = sppasHandsSightsImageWriter()
        w.set_options(tag=True, xra=False, csv=False)
        w.write(img, [md.get_pose_sights()], fn)

        fn = os.path.join(DATA, "BrigitteBigi_Aix2020.png")
        img = sppasImage(filename=fn)
        md.detect_pose(img)
        self.assertEqual(2, len(md))   # 1 pose == 2 hands!
        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigi_Aix2020-pose.png")
        w = sppasHandsSightsImageWriter()
        w.set_options(tag=True, xra=False, csv=False)
        w.write(img, [md.get_pose_sights()], fn)

    def test_detect(self):
        md = MediaPipeHandPoseDetector()
        md.load_model(HAND_MODEL, POSE_MODEL)
        w = sppasHandsSightsImageWriter()
        w.set_options(tag=True, xra=False, csv=False)

        fn = os.path.join(DATA, "BrigitteBigi_Aix2020.png")
        img = sppasImage(filename=fn)
        success_value = md.detect(img)
        self.assertEqual(success_value, 2)   # 1 pose, 2 hands detected
        self.assertEqual(2, len(md))   # 1 pose == 2 hands!
        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigi_Aix2020-poha.png")
        p = [md.get_pose_sights()]
        s = [md.get_hand_sights(i) for i in range(len(md))]
        c = [md.get_hand_coordinates(i) for i in range(len(md))]
        # p, s and c will have 3 different colors
        w.write(img, [p, s, c], fn)

        fn = os.path.join(DATA, "BrigitteBigi-Slovenie2016.jpg")
        img = sppasImage(filename=fn)
        success_value = md.detect(img)
        self.assertEqual(success_value, 1)   # 1 pose, 1 hand detected
        self.assertEqual(2, len(md))         # 1 pose == 2 hands!
        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-poha.png")
        p = [md.get_pose_sights()]
        s = [md.get_hand_sights(i) for i in range(len(md))]
        c = [md.get_hand_coordinates(i) for i in range(len(md))]
        # p, s and c will have 3 different colors
        w.write(img, p+s+c, fn)

# ---------------------------------------------------------------------------


class ColorHandDetector(object):
    """Detect a right hand on a red square, and a left hand on a green one."""

    def __init__(self, max_width=None, failure=None):
        """Create a new instance.

        :param max_width: (int|None) Nothing is detected in an image with this width or more
        :param failure: (int|None) Number of detections before an error

        """
        self.max_width = max_width
        self.failure = failure
        self.nb = 0

    def detect(self, mp_image):
        self.nb += 1
        if self.failure is not None and self.nb > self.failure:
            raise OSError("The hands can't be detected.")
        image = mp_image.numpy_view()
        height, width = image.shape[:2]
        hands = list()
        handedness = list()
        if self.max_width is None or width < self.max_width:
            for channel, name, score in ((0, "Right", 0.6), (1, "Left", 0.9)):
                others = [i for i in range(3) if i != channel]
                color = (image[:, :, channel] > 200) & (image[:, :, others].max(axis=2) < 80)
                all_y, all_x = numpy.nonzero(color)
                if len(all_x) > 50:
                    hands.append([SimpleNamespace(
                        x=(all_x.min() + i + 0.5) / width, y=(all_y.min() + i + 0.5) / height,
                        z=-0.1, visibility=0.9) for i in range(21)])
                    handedness.append([SimpleNamespace(category_name=name, score=score)])
        return SimpleNamespace(hand_landmarks=hands, handedness=handedness)

# ---------------------------------------------------------------------------


class FixedPoseDetector(object):
    """Detect a human body with its hands at the given places."""

    def __init__(self, right, left):
        self.hands = (right, left)

    def detect(self, mp_image):
        height, width = mp_image.numpy_view().shape[:2]
        pose = [SimpleNamespace(x=0.5, y=0.02 * i, z=-0.1, visibility=0.5) for i in range(33)]
        for h, (x, y) in enumerate(self.hands):
            for i, (shift_x, shift_y) in enumerate(((0, 0), (20, 0), (20, 20), (0, 20))):
                pose[16 - h + (2 * i)] = SimpleNamespace(
                    x=(x + shift_x + 0.5) / width, y=(y + shift_y + 0.5) / height, z=-0.1, visibility=0.5)
        return SimpleNamespace(pose_landmarks=[pose])

# ---------------------------------------------------------------------------


class TestHandPoseRun(FolderTestCase):
    """Test the annotation with hands at known places, without the models."""

    RIGHT = (100, 100)
    LEFT = (400, 100)

    def setUp(self):
        super(TestHandPoseRun, self).setUp()
        use_trash(self, self.path_of("trash"))
        self.output = self.path_of("result-hands")
        self.models = [self.write("", "hand.task"), self.write("", "pose.task")]

    # ------------------------------------------------------------------------

    def set_detectors(self, right=RIGHT, left=LEFT, max_width=None, failure=None):
        """Replace the detectors of the models during the test."""
        hand_detector = ColorHandDetector(max_width, failure)
        pose_detector = FixedPoseDetector([v + 10 for v in right], [v + 10 for v in left])

        def set_detector(detector, hand_model, pose_model):
            detector._detector = hand_detector
            detector._rescue_detector = hand_detector
            detector._pose_detector = pose_detector

        patched = patch.object(MediaPipeHandPoseDetector, "_set_detector", set_detector)
        patched.start()
        self.addCleanup(patched.stop)
        return hand_detector

    # ------------------------------------------------------------------------

    def create_annotation(self, **options):
        """Return the annotation with the given options, and the default ones."""
        parameters = sppasParam(["handpose.json"])
        index = parameters.activate_annotation("handpose")
        for key in options:
            parameters.set_option_value(index, key, options[key])
        ann = sppasHandPose()
        ann.fix_options(parameters.get_options(index))
        ann.load_resources(*self.models)
        return ann

    # ------------------------------------------------------------------------

    @staticmethod
    def create_image(right=RIGHT, left=LEFT, width=640, height=360):
        """Return an image with a red square and a green one, if not None."""
        image = numpy.full((height, width, 3), 90, numpy.uint8)
        for hand, color in ((right, (0, 0, 255)), (left, (0, 255, 0))):
            if hand is not None:
                x, y = hand
                image[y:y + 60, x:x + 60] = color
        return sppasImage(input_array=image)

    # ------------------------------------------------------------------------

    def write_image(self, name="picture.png", **hands):
        self.create_image(**hands).write(self.path_of(name))
        return [self.path_of(name)]

    # ------------------------------------------------------------------------

    def write_video(self, images, name="speaker.mp4"):
        writer = sppasVideoWriter()
        writer.set_size(640, 360)
        writer.set_fps(25.)
        writer.open(self.path_of(name))
        for image in images:
            writer.write(image)
        writer.close()
        return [self.path_of(name)]

    # ------------------------------------------------------------------------

    def read_nb_sights(self, name="result-hands.xra"):
        """Return the number of sights of each image."""
        return [len(ann.get_labels()) for ann in sppasTrsRW(self.path_of(name)).read()[0]]

    # ------------------------------------------------------------------------

    def test_image(self):
        """Both hands are saved with the default options."""
        self.set_detectors()
        result = self.create_annotation().run(self.write_image(), self.output)
        self.assertEqual(["result-hands.xra", "result-hands.jpg"], [os.path.basename(f) for f in result])
        self.assertEqual([42], self.read_nb_sights())
        result = self.create_annotation().run(self.write_image())
        self.assertEqual([self.RIGHT, self.LEFT], [(s.x(0), s.y(0)) for s in result])

    # ------------------------------------------------------------------------

    def test_image_without_detected_hands(self):
        """The sights of the hands are the ones of the pose, like in a video."""
        self.set_detectors()
        result = self.create_annotation().run(self.write_image(right=None, left=None))
        self.assertEqual([4, 4], [len(sights) for sights in result])

    # ------------------------------------------------------------------------

    def test_image_pose_only(self):
        self.set_detectors()
        self.create_annotation(hand=False).run(self.write_image(), self.output)
        self.assertEqual([33], self.read_nb_sights())

    # ------------------------------------------------------------------------

    def test_video_pose_only(self):
        """The sights are the ones of the body, like in an image."""
        self.set_detectors()
        ann = self.create_annotation(hand=False)
        inputs = self.write_video([self.create_image()] * 5)
        ann.run(inputs, self.output)
        self.assertEqual([33] * 5, self.read_nb_sights())
        self.assertEqual([[33]] * 5, [[len(sights) for sights in image] for image in ann.run(inputs)])

    # ------------------------------------------------------------------------

    def test_folder_without_tag(self):
        """There's no image to save in the folder: it is not created."""
        self.set_detectors()
        inputs = self.write_video([self.create_image()] * 5)
        for tag in (False, True):
            with self.subTest(tag=tag):
                output = self.path_of("tag{!s:s}-hands".format(tag))
                self.create_annotation(folder=True, tag=tag).run(inputs, output)
                self.assertEqual(tag, os.path.exists(output))

    # ------------------------------------------------------------------------

    def test_image_twice(self):
        """The sights of the previous annotation are in the trash."""
        self.set_detectors()
        for i in range(2):
            self.create_annotation().run(self.write_image(), self.output)
            self.assertEqual([42], self.read_nb_sights())
            self.create_annotation(csv=True).run(self.write_image(), self.output)
            self.assertEqual(2, len(self.read("result-hands.csv").splitlines()))
        self.assertEqual(2, len(os.listdir(self.path_of("trash"))))

    # ------------------------------------------------------------------------

    def test_hand_in_the_cropped_area(self):
        """The hands are not detected in the whole image, but they are in a part of it."""
        for right, left in ((self.RIGHT, self.LEFT), ((300, 100), (20, 290)), ((560, 20), (300, 290))):
            with self.subTest(right=right, left=left):
                self.set_detectors(right, left, max_width=600)
                detector = MediaPipeHandPoseDetector()
                detector.load_model(*self.models)
                self.assertEqual(2, detector.detect(self.create_image(right, left)))
                self.assertEqual([right, left], [(s.x(0), s.y(0)) for s in detector])
                self.assertEqual([right, left], [(c.x, c.y) for c in
                                                 [detector.get_hand_coordinates(i) for i in range(2)]])

    # ------------------------------------------------------------------------

    def test_one_hand_for_both(self):
        """A detected hand is either the right one or the left one, the closest to the one of the pose."""
        near = (105, 105)
        for right, left, image_left, expected in ((self.RIGHT, near, None, [(21, 100), (4, 115)]),
                                                  (near, self.RIGHT, None, [(4, 115), (21, 100)]),
                                                  (self.RIGHT, (102, 100), (130, 100), [(21, 100), (21, 130)])):
            with self.subTest(right=right, left=left, image_left=image_left):
                self.set_detectors(right, left)
                detector = MediaPipeHandPoseDetector()
                detector.load_model(*self.models)
                detector.detect(self.create_image(left=image_left))
                self.assertEqual(expected, [(len(sights), sights.x(0)) for sights in detector])

    # ------------------------------------------------------------------------

    def test_pose_outside_the_image(self):
        """The sights of the pose are at the border of the image."""
        self.set_detectors(right=(700, 100), left=(300, 340))
        detector = MediaPipeHandPoseDetector()
        detector.load_model(*self.models)
        detector.detect(self.create_image(right=None, left=None))
        self.assertEqual([639] * 4, detector[0].get_x())
        self.assertEqual([350, 350, 359, 359], detector[1].get_y())
        self.assertEqual(639, max(detector.get_pose_sights().get_x()))

    # ------------------------------------------------------------------------

    def test_hand_score(self):
        self.set_detectors()
        detector = MediaPipeHandPoseDetector()
        detector.load_model(*self.models)
        detector.detect_hands(self.create_image())
        self.assertEqual([0.6, 0.9], [detector.get_hand_coordinates(i).get_confidence() for i in range(2)])
        self.assertEqual(1, detector.get_best_hand_idx())

    # ------------------------------------------------------------------------

    def test_pose_z(self):
        """The fingers of the pose are moved on the ones of the hands, with their z and score."""
        self.set_detectors()
        detector = MediaPipeHandPoseDetector()
        detector.load_model(*self.models)
        detector.enable_mesh()
        detector.detect(self.create_image())
        pose = detector.get_pose_sights()
        self.assertEqual([-64] * 33, pose.get_z())
        self.assertEqual([0.5] * 33, pose.get_score())
        self.assertEqual(self.RIGHT, (pose.x(16), pose.y(16)))

    # ------------------------------------------------------------------------

    def test_message(self):
        self.set_detectors()
        ann = self.create_annotation()
        with patch.object(ann.logfile, "print_message") as printed:
            ann.run(self.write_image())
        printed.assert_called_once_with("2 hands found", indent=2, status=annots.info)

    # ------------------------------------------------------------------------

    def test_video_after_a_failure(self):
        detector = self.set_detectors(failure=10)
        ann = self.create_annotation(folder=True)
        inputs = self.write_video([self.create_image()] * 20)
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(OSError):
                ann.run(inputs, self.path_of("failed-hands"))
        detector.failure = None
        ann.run(inputs, self.output)
        self.assertEqual([42] * 20, self.read_nb_sights())
        self.assertTrue(os.path.isdir(self.output))
        self.assertFalse(os.path.exists(self.path_of("failed-hands.xra")))

    # ------------------------------------------------------------------------

    def test_extension_in_upper_case(self):
        self.set_detectors()
        ann = self.create_annotation()
        inputs = self.write_video([self.create_image()] * 5)
        for name in ("speaker.MP4", "speaker.Mp4"):
            with self.subTest(name=name):
                os.rename(inputs[0], self.path_of(name))
                inputs[0] = self.path_of(name)
                self.assertEqual(2, len(ann.run(inputs, self.output)))
        with self.subTest(name="picture.JPG"):
            os.rename(self.write_image("picture.jpg")[0], self.path_of("picture.JPG"))
            self.assertEqual(2, len(ann.run([self.path_of("picture.JPG")], self.path_of("upper-hands"))))

    # ------------------------------------------------------------------------

    def test_no_hand(self):
        """No file is created, and the user is informed."""
        self.set_detectors()
        empty = self.create_image(right=None, left=None)
        for inputs in (self.write_image(right=None, left=None), self.write_video([empty] * 5)):
            with self.subTest(inputs=inputs):
                ann = self.create_annotation(pose=False, folder=True)
                before = sorted(os.listdir(self.folder))
                with patch.object(ann.logfile, "print_message") as printed:
                    with self.assertRaises(EmptyOutputError):
                        ann.run(inputs, self.output)
                printed.assert_called_once_with(info(1336, "annotations"), indent=2, status=annots.warning)
                self.assertEqual(before, sorted(os.listdir(self.folder)))

    # ------------------------------------------------------------------------

    def test_first_hands_after_several_buffers(self):
        """The images before the first hands are in the result too."""
        self.set_detectors()
        empty = self.create_image(right=None, left=None)
        inputs = self.write_video([empty] * 25 + [self.create_image()] * 10)
        # The buffer has 10 images
        with patch.object(sppasVideoReaderBuffer, "MAX_MEMORY_SIZE", 1920 * 1080 * 3 * 10):
            result = self.create_annotation(pose=False).run(inputs, self.output)
        self.assertEqual([0] * 25 + [42] * 10, self.read_nb_sights())
        # The same files are written for each buffer
        self.assertEqual(["result-hands.xra", "result-hands.mp4"], [os.path.basename(f) for f in result])

    # ------------------------------------------------------------------------

    def test_missing_image(self):
        """An image of the video can't be read: it is in the result, without hands."""
        self.set_detectors()
        inputs = self.write_video([self.create_image()] * 10)
        iter_images = sppasSightsVideoBuffer.__iter__

        def iter_without_fifth(video_buffer):
            for i, image in enumerate(iter_images(video_buffer)):
                yield None if i == 4 else image

        with patch.object(sppasSightsVideoBuffer, "__iter__", iter_without_fifth):
            result = self.create_annotation().run(inputs)
        self.assertEqual([2] * 4 + [0] + [2] * 5, [len(hands) for hands in result])

    # ------------------------------------------------------------------------

    def test_script(self):
        """The models are given with the option -r."""
        self.set_detectors()
        arguments = ["handpose.py", "-i", self.write_image()[0], "-o", self.output]
        for model in self.models:
            arguments.extend(["-r", model])
        with patch.object(sys, "argv", arguments):
            handpose()
        self.assertEqual([42], self.read_nb_sights())
        # Without output, the sights are printed
        printed = io.StringIO()
        arguments[2:5] = self.write_video([self.create_image()] * 2)
        with patch.object(sys, "argv", arguments), contextlib.redirect_stdout(printed):
            handpose()
        lines = printed.getvalue().splitlines()
        self.assertEqual("Image 0:", lines[0])
        self.assertIn("100", lines[1])
        with patch.object(sys, "argv", arguments[:3]), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                handpose()
