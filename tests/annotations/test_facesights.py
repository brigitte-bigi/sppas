"""
:filename: tests.annotations.test_facesights.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Face lanmarks automatic annotation.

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
from unittest.mock import Mock
from unittest.mock import patch

from sppas.bin.facesights import facesights
from sppas.core.config import cfg
from sppas.core.config import paths
from sppas.core.coreutils import info
from sppas.core.coreutils import sppasError
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations import sppasParam
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.imgdata import sppasImage
from sppas.src.imgdata import sppasCoords

from sppas.src.annotations.FaceDetection import ImageFaceDetection
from sppas.src.annotations.FaceSights.imgsightswriter import sppasFaceSightsImageWriter
from sppas.src.annotations.FaceSights.imgfacemark import ImageFaceLandmark
from sppas.src.annotations.FaceSights.videofacemark import VideoFaceLandmark
from sppas.src.annotations.FaceSights.opencvmark import OpenCVFaceMark
from sppas.src.annotations.FaceSights.basemark import BasicFaceMark
from sppas.src.annotations.FaceSights.mpmark import MediaPipeFaceMesh
from sppas.src.annotations.FaceSights import sppasFaceSights
from sppas.src.annotations.FaceSights import sppasSightsVideoReader
from tests.resources.folder_case import FolderTestCase
from tests.videodata.test_video import create_video
from tests.videodata.test_video import use_trash

# ---------------------------------------------------------------------------

MANUAL_CHECK_OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "manual-check-out")

# ---------------------------------------------------------------------------


def setUpModule():
    if os.path.exists(MANUAL_CHECK_OUT) is False:
        os.mkdir(MANUAL_CHECK_OUT)




# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
MODEL_LBF68 = os.path.join(paths.resources, "faces", "lbfmodel68.yaml")
MODEL_DAT = os.path.join(paths.resources, "faces", "kazemi_landmark.dat")
MODEL_TASK = os.path.join(paths.resources, "faces", "face_landmarker.task")
# --> not efficient: os.path.join(paths.resources, "faces", "aam.xml")

NET = os.path.join(paths.resources, "faces", "res10_300x300_ssd_iter_140000_fp16.caffemodel")
HAAR1 = os.path.join(paths.resources, "faces", "haarcascade_profileface.xml")
HAAR2 = os.path.join(paths.resources, "faces", "haarcascade_frontalface_alt.xml")

# ---------------------------------------------------------------------------


class TestBasicFaceMark(unittest.TestCase):

    def test_init(self):
        d = BasicFaceMark()
        self.assertIsNone(d._detector)
        with self.assertRaises(TypeError):
            d.detect_sights("a filename", sppasCoords(0, 0, 0, 0))

    def test_detection(self):
        # The image we'll work on
        fn = os.path.join(DATA, "BrigitteBigiSlovenie2016-portrait.jpg")
        img = sppasImage(filename=fn)

        # Face detection
        fd = ImageFaceDetection()
        fd.load_model(HAAR2)
        fd.detect(img)
        coords = fd.get_best()

        # Basic Face Mark
        fl = BasicFaceMark()
        success = fl.detect_sights(img, coords)
        self.assertTrue(success)

        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-basicmark.jpg")
        w = sppasFaceSightsImageWriter()
        w.set_options(tag=True)
        w.write(img, [c for c in fl.get_sights()], fn)

    # ------------------------------------------------------------------------

    def test_detection_without_coords(self):
        # The face is the whole image
        img = sppasImage(filename=os.path.join(DATA, "BrigitteBigiSlovenie2016-portrait.jpg"))
        w, h = img.size()
        expected = BasicFaceMark()
        self.assertTrue(expected.detect_sights(img, sppasCoords(0, 0, w, h)))

        fl = BasicFaceMark()
        self.assertTrue(fl.detect_sights(img))
        self.assertEqual(expected.get_sights().get_x(), fl.get_sights().get_x())
        self.assertEqual(expected.get_sights().get_y(), fl.get_sights().get_y())

# ---------------------------------------------------------------------------


class TestMediaPipeFaceMark(unittest.TestCase):

    def test_init(self):
        d = MediaPipeFaceMesh(MODEL_TASK)
        self.assertIsNotNone(d._detector)
        with self.assertRaises(IOError):
            MediaPipeFaceMesh("toto.task")

    def test_detection_nothing(self):
        md = MediaPipeFaceMesh(MODEL_TASK)
        fn = os.path.join(DATA, "Slovenia2016Sea.jpg")
        with self.assertRaises(TypeError):
            md.detect_sights(fn)
        img = sppasImage(filename=fn)
        success = md.detect_sights(img)
        self.assertFalse(success)

    def test_detection(self):
        fl = MediaPipeFaceMesh(MODEL_TASK)

        # The image we'll work on
        fn = os.path.join(DATA, "BrigitteBigiSlovenie2016-portrait.jpg")
        img = sppasImage(filename=fn)

        success = fl.detect_sights(img)
        self.assertTrue(success)
        self.assertIsNone(fl.get_mesh())

        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-mpmark.jpg")
        w = sppasFaceSightsImageWriter()
        w.set_options(tag=True)
        w.write(img, [c for c in fl.get_sights()], fn)

# ---------------------------------------------------------------------------


class TestMediaPipeFaceMesh(unittest.TestCase):

    def test_detection(self):
        fl = MediaPipeFaceMesh(MODEL_TASK)
        self.assertIsNotNone(fl._detector)
        fl.enable_mesh()

        # The image we'll work on
        fn = os.path.join(DATA, "BrigitteBigiSlovenie2016-portrait.jpg")
        img = sppasImage(filename=fn)

        success = fl.detect_sights(img)
        self.assertTrue(success)
        self.assertIsNotNone(fl.get_mesh())

        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-mpmesh.jpg")
        w = sppasFaceSightsImageWriter()
        w.set_options(tag=True)
        w.write(img, [c for c in fl.get_mesh()], fn)

# ---------------------------------------------------------------------------


class TestOpenCVFaceMark(unittest.TestCase):

    def setUp(self):
        # The image we'll work on
        fn = os.path.join(DATA, "BrigitteBigiSlovenie2016-portrait.jpg")
        self.img = sppasImage(filename=fn)

        # Face detection
        fd = ImageFaceDetection()
        fd.load_model(HAAR2)
        fd.detect(self.img)
        self.coords = fd.get_best()

    def test_detection_yaml(self):
        fl = OpenCVFaceMark(MODEL_LBF68)
        success = fl.detect_sights(self.img, self.coords)
        self.assertTrue(success)

        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-yamlmark.jpg")
        w = sppasFaceSightsImageWriter()
        w.set_options(tag=True)
        w.write(self.img, [c for c in fl.get_sights()], fn)

    def test_detection_without_coords(self):
        # The face is the whole image
        w, h = self.img.size()
        expected = OpenCVFaceMark(MODEL_LBF68)
        self.assertTrue(expected.detect_sights(self.img, sppasCoords(0, 0, w, h)))

        fl = OpenCVFaceMark(MODEL_LBF68)
        self.assertTrue(fl.detect_sights(self.img))
        self.assertEqual(expected.get_sights().get_x(), fl.get_sights().get_x())
        self.assertEqual(expected.get_sights().get_y(), fl.get_sights().get_y())

    def test_detection_dat(self):
        fl = OpenCVFaceMark(MODEL_DAT)
        success = fl.detect_sights(self.img, self.coords)
        self.assertTrue(success)

        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-datmark.jpg")
        w = sppasFaceSightsImageWriter()
        w.set_options(tag=True)
        w.write(self.img, [c for c in fl.get_sights()], fn)

# ---------------------------------------------------------------------------


class TestImageFaceLandmark(unittest.TestCase):

    def test_load_resources(self):
        fl = ImageFaceLandmark()
        self.assertEqual(68, len(fl))
        with self.assertRaises(IOError):
            fl.add_model("toto.txt")

        fl.add_model(MODEL_LBF68)
        fl.add_model(MODEL_DAT)
        self.assertEqual(fl.get_nb_recognizers(), 2)

        fl.add_model(MODEL_TASK)
        self.assertEqual(fl.get_nb_recognizers(), 3)

    # ------------------------------------------------------------------------

    def test_contains(self):
        fd = ImageFaceLandmark()
        # access to the private list of landmarks and set a point
        fd._sights.set_sight(0, 124, 235)
        self.assertTrue((124, 235, None) in fd)
        self.assertFalse((24, 35, None) in fd)
        self.assertTrue((124, 235) in fd)
        self.assertTrue([124, 235, None, 0] in fd)
        self.assertFalse((24, 35, 0, 0) in fd)

    # ------------------------------------------------------------------------

    def test_mark_nothing(self):
        # Nothing should be marked. No face in the image
        fl = ImageFaceLandmark()
        fn = os.path.join(DATA, "Slovenia2016Sea.jpg")
        img = sppasImage(filename=fn)

        # MediaPipe only
        fl.add_model(MODEL_TASK)
        success = fl.detect_sights(img, sppasCoords(0, 0, 100, 100))
        self.assertFalse(success)

        # OpenCV
        fl.add_model(MODEL_LBF68)
        fl.add_model(MODEL_DAT)
        success = fl.detect_sights(img, sppasCoords(0, 0, 100, 100))
        # this should be false but OpenCV always returns sights -- because
        # it doesn't do the face detection!
        self.assertTrue(success)

    # ------------------------------------------------------------------------

    def test_mark_normal(self):
        fd = ImageFaceDetection()
        fd.load_model(HAAR2)
        fl = ImageFaceLandmark()
        fl.add_model(MODEL_LBF68)
        fl.add_model(MODEL_DAT)
        fl.add_model(MODEL_TASK)

        # The image we'll work on
        fn = os.path.join(DATA, "BrigitteBigiSlovenie2016-portrait.jpg")
        img = sppasImage(filename=fn)
        fd.detect(img)
        coords = fd.get_best()
        fl.detect_sights(img, coords)

        fn = os.path.join(MANUAL_CHECK_OUT, "BrigitteBigiSlovenie2016-sights.jpg")
        w = sppasFaceSightsImageWriter()
        w.set_options(tag=True)
        w.write(img, [c for c in fl], fn)

    # ------------------------------------------------------------------------

    def test_mark_without_coords(self):
        # The face is searched in the whole image
        img = sppasImage(filename=os.path.join(DATA, "BrigitteBigiSlovenie2016-portrait.jpg"))
        expected = MediaPipeFaceMesh(MODEL_TASK)
        self.assertTrue(expected.detect_sights(img))

        fl = ImageFaceLandmark()
        fl.add_model(MODEL_TASK)
        self.assertTrue(fl.detect_sights(img))
        self.assertEqual(expected.get_sights().get_x(), fl.get_sights().get_x())
        self.assertEqual(expected.get_sights().get_y(), fl.get_sights().get_y())

        # No face in the image
        img = sppasImage(filename=os.path.join(DATA, "Slovenia2016Sea.jpg"))
        self.assertFalse(fl.detect_sights(img))

    # ------------------------------------------------------------------------

    def test_mark_without_coords_several_detectors(self):
        img = sppasImage(filename=os.path.join(DATA, "BrigitteBigiSlovenie2016-portrait.jpg"))
        w, h = img.size()
        fl = ImageFaceLandmark()
        fl.add_model(MODEL_LBF68)
        fl.enable_empirical_predictor(True)
        self.assertTrue(fl.detect_sights(img, sppasCoords(0, 0, w, h)))
        expected = fl.get_sights()
        self.assertTrue(fl.detect_sights(img))
        self.assertEqual(expected.get_x(), fl.get_sights().get_x())
        self.assertEqual(expected.get_y(), fl.get_sights().get_y())

        # All the detectors
        fl.add_model(MODEL_TASK)
        self.assertEqual(3, fl.get_nb_recognizers())
        self.assertTrue(fl.detect_sights(img))
        self.assertNotIn(None, fl.get_sights().get_x())

    # ------------------------------------------------------------------------

    def test_mark_montage(self):
        fl = ImageFaceLandmark()
        fl.add_model(MODEL_LBF68)

        # The image we'll work on, with 3 faces to be detected
        fn = os.path.join(DATA, "montage.png")
        img = sppasImage(filename=fn)

        fd = ImageFaceDetection()
        fd.load_model(HAAR1, HAAR2, NET)
        fd.detect(img)
        self.assertEqual(len(fd), 4)

        w = sppasFaceSightsImageWriter()
        w.set_options(tag=True)
        for i, coord in enumerate(fd):
            try:
                fn = os.path.join(MANUAL_CHECK_OUT, "montage_{:d}-sights.jpg".format(i))
                fl.detect_sights(img, coord)
                w.write(img, [c for c in fl], fn)
            except Exception as e:
                print("Error for coords {}: {}".format(i, str(e)))

# ---------------------------------------------------------------------------


class TestVideoFaceLandmark(unittest.TestCase):

    VIDEO = os.path.join(paths.samples, "faces", "video_sample.mp4")

    # -----------------------------------------------------------------------

    def test_detect(self):
        fld = ImageFaceDetection()
        fld.load_model(NET)
        fli = ImageFaceLandmark()
        fli.add_model(MODEL_LBF68)
        fli.add_model(MODEL_DAT)

        # no valid faces
        flv = VideoFaceLandmark(fli)
        with self.assertRaises(Exception):
            flv.video_face_sights(TestVideoFaceLandmark.VIDEO)
        with self.assertRaises(Exception):
            flv.video_face_sights(TestVideoFaceLandmark.VIDEO, csv_faces="toto.csv")

        flv = VideoFaceLandmark(fli, fld)
        results = flv.video_face_sights(TestVideoFaceLandmark.VIDEO)

# ---------------------------------------------------------------------------


class FixedFaceMark(BasicFaceMark):
    """Empirical sights, except for the faces at the given x-axis values."""

    def __init__(self, missing=()):
        super(FixedFaceMark, self).__init__()
        self.missing = missing

    def _detect(self, img, coords):
        if coords.x in self.missing:
            return False
        return super(FixedFaceMark, self)._detect(img, coords)

# ---------------------------------------------------------------------------


class TestFaceMarkWithoutModel(unittest.TestCase):

    def test_eyes(self):
        fl = BasicFaceMark()
        fl.detect_sights(sppasImage(0).blank_image(100, 100))
        sights = [s for s in fl]
        self.assertEqual(sights[36:42], [s for s in fl.get_left_eye()])
        self.assertEqual(sights[42:48], [s for s in fl.get_right_eye()])

    # ------------------------------------------------------------------------

    def test_opencv_without_result(self):
        """The face-marker of OpenCV does not find any landmark."""
        fl = OpenCVFaceMark.__new__(OpenCVFaceMark)
        super(OpenCVFaceMark, fl).__init__()
        for landmarks in ((), None):
            fl._detector = Mock(fit=Mock(return_value=(False, landmarks)))
            self.assertFalse(fl.detect_sights(sppasImage(0).blank_image(100, 100)))

# ---------------------------------------------------------------------------


class TestFaceSightsRun(FolderTestCase):
    """Test the annotation with faces at known places and fixed sights."""

    SIZE = 60
    LEFT = 100
    RIGHT = 450
    # x-axis distance between the face and the sight at the top of the nose
    NOSE = 30

    def setUp(self):
        super(TestFaceSightsRun, self).setUp()
        use_trash(self, self.path_of("trash"))
        for feature in ("facedetect", "facemark"):
            enabled = cfg.feature_installed(feature)
            cfg.set_feature(feature, True)
            self.addCleanup(cfg.set_feature, feature, enabled)
        self.output = self.path_of("result-sights")

    # ------------------------------------------------------------------------

    def create_annotation(self, options, missing=()):
        """Return the annotation with the given options, and the default ones.

        :param options: (dict) Options which don't have their default value
        :param missing: (list) x-axis values of the faces without sights

        """
        parameters = sppasParam(["facesights.json"])
        index = parameters.activate_annotation("facesights")
        for key in options:
            parameters.set_option_value(index, key, options[key])
        ann = sppasFaceSights()
        ann.fix_options(parameters.get_options(index))
        with patch("sppas.src.annotations.FaceSights.imgfacemark.OpenCVFaceMark",
                   return_value=FixedFaceMark(missing)):
            ann.load_resources("fixed.yaml")
        return ann

    # ------------------------------------------------------------------------

    def write_video(self, faces, fps=25., name="speaker.mp4"):
        """Write a video and the file with the coordinates of its faces.

        :param faces: (list of list of int) x-axis values of the faces of each image
        :param fps: (float) Number of images per second
        :param name: (str) Name of the video file
        :return: (list) Name of the video and of the coordinates

        """
        create_video(self.path_of(name), len(faces), 640, 360, fps)
        lines = list()
        for i, all_x in enumerate(faces):
            for x in all_x:
                lines.append("{};id{:03d};{:.3f};0.95;1;{};100;{};{};1;0;".format(
                    i + 1, x, i / fps, x, self.SIZE, self.SIZE))
            if len(all_x) == 0:
                lines.append("{};none;{:.3f};none;0;0;0;0;0;1;0;".format(i + 1, i / fps))
        return [self.path_of(name), self.write("\n".join(lines) + "\n", "speaker-ident.csv")]

    # ------------------------------------------------------------------------

    def write_image(self, faces):
        """Write an image and the file with the coordinates of its faces."""
        sppasImage(0).blank_image(640, 360).write(self.path_of("picture.png"))
        lines = ["0.95;1;{};100;{};{};picture.png;".format(x, self.SIZE, self.SIZE) for x in faces]
        return [self.path_of("picture.png"), self.write("\n".join(lines) + "\n", "picture-ident.csv")]

    # ------------------------------------------------------------------------

    def read_noses(self, name="result-sights.xra"):
        """Return a dictionary for each image, with the x-axis value of the nose of each face."""
        reader = sppasSightsVideoReader(self.path_of(name))
        return [{i: s.x(27) for i, s in zip(ids, sights)} for ids, sights in zip(reader.ids, reader.sights)]

    # ------------------------------------------------------------------------

    def test_image_crop(self):
        """The cropped image is the one of the face, with the option width."""
        ann = self.create_annotation({"crop": True, "width": 30})
        result = ann.run(self.write_image([self.LEFT]), self.output)
        self.assertEqual(["result-sights.xra", "result-sights.jpg", "result_1-sights.jpg"],
                         [os.path.basename(f) for f in result])
        self.assertEqual((640, 360), sppasImage(filename=result[1]).size())
        self.assertEqual(30, sppasImage(filename=result[2]).width)
        result = ann.run(self.write_image([self.LEFT, self.RIGHT]), self.output)
        self.assertEqual(6, len(set(result)))

    # ------------------------------------------------------------------------

    def test_image_twice(self):
        """The sights of the previous annotation are in the trash."""
        for i in range(2):
            result = self.create_annotation({}).run(self.write_image([self.LEFT]), self.output)
            self.assertEqual(1, len(sppasTrsRW(result[0]).read()[0]))
            self.create_annotation({"csv": True}).run(self.write_image([self.LEFT]), self.output)
            self.assertEqual(1, len(self.read("result-sights.csv").splitlines()))
        self.assertEqual(2, len(os.listdir(self.path_of("trash"))))

    # ------------------------------------------------------------------------

    def test_video(self):
        """Each created file is once in the result, and each face has its sights."""
        inputs = self.write_video([[self.LEFT, self.RIGHT]] * 60)
        expected = [{"id100": self.LEFT + self.NOSE, "id450": self.RIGHT + self.NOSE}] * 60
        for extension, csv in ((".xra", False), (".csv", True)):
            with self.subTest(extension=extension):
                result = self.create_annotation({"csv": csv}).run(inputs, self.output)
                self.assertEqual(["result-sights" + extension, "result-sights.mp4"],
                                 [os.path.basename(f) for f in result])
                self.assertEqual(expected, self.read_noses("result-sights" + extension))

    # ------------------------------------------------------------------------

    def test_video_without_output(self):
        """The result is the sights of the faces of each image."""
        inputs = self.write_video([[self.LEFT], [], [self.LEFT, self.RIGHT]])
        result = self.create_annotation({}, missing=[self.RIGHT]).run(inputs)
        self.assertEqual([["id100"], [], ["id100"]], [[i for i, _ in sights] for sights in result])
        self.assertEqual(self.LEFT + self.NOSE, result[0][0][1].x(27))

        printed = io.StringIO()
        arguments = ["facesights.py", "-i", inputs[0], "-c", inputs[1], "-r", "fixed.yaml"]
        with patch("sppas.src.annotations.FaceSights.imgfacemark.OpenCVFaceMark", return_value=FixedFaceMark()):
            with patch.object(sys, "argv", arguments), contextlib.redirect_stdout(printed):
                facesights()
        lines = printed.getvalue().splitlines()
        self.assertEqual("Image 0:", lines[0])
        self.assertTrue(lines[1].startswith("id100: "))

    # ------------------------------------------------------------------------

    def test_short_video(self):
        for nb_images in (1, 2, 3, 4):
            for fps in (3., 25.):
                with self.subTest(nb_images=nb_images, fps=fps):
                    inputs = self.write_video([[self.LEFT]] * nb_images, fps)
                    self.create_annotation({}).run(inputs, self.output)
                    self.assertEqual([{"id100": self.LEFT + self.NOSE}] * nb_images, self.read_noses())

    # ------------------------------------------------------------------------

    def test_extension_in_upper_case(self):
        for name in ("speaker.MP4", "speaker.Mp4"):
            with self.subTest(name=name):
                inputs = self.write_video([[self.LEFT]] * 5)
                os.rename(inputs[0], self.path_of(name))
                result = self.create_annotation({}).run([self.path_of(name), inputs[1]], self.output)
                self.assertEqual(2, len(result))

    # ------------------------------------------------------------------------

    def test_video_after_a_failure(self):
        ann = self.create_annotation({"folder": True})
        inputs = self.write_video([[self.LEFT]] * 60)
        detect = FixedFaceMark._detect
        faces = list()

        def failure(marker, img, coords):
            faces.append(coords)
            if len(faces) > 40:
                raise OSError("The sights can't be detected.")
            return detect(marker, img, coords)

        with patch.object(FixedFaceMark, "_detect", failure), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(OSError):
                ann.run(inputs, self.path_of("failed-sights"))
        ann.run(inputs, self.output)
        self.assertEqual(60, len(self.read_noses()))
        self.assertTrue(os.path.isdir(self.output))
        self.assertFalse(os.path.exists(self.path_of("failed-sights.xra")))

    # ------------------------------------------------------------------------

    def test_face_without_sights(self):
        """A face without sights has no success, and it is not an error in the folder."""
        inputs = self.write_video([[self.LEFT, self.RIGHT]] * 5)
        ann = self.create_annotation({"csv": True, "folder": True}, missing=[self.RIGHT])
        ann.run(inputs, self.output)
        success = [line.split(";")[1:4:2] for line in self.read("result-sights.csv").splitlines()]
        self.assertEqual([["id100", "1"], ["id450", "0"]] * 5, success)
        self.assertEqual([{"id100": self.LEFT + self.NOSE}] * 5, self.read_noses("result-sights.csv"))
        self.assertEqual(5, len(os.listdir(self.path_of(os.path.join("result-sights", "000000")))))

    # ------------------------------------------------------------------------

    def test_images_of_the_folder(self):
        """Each person has its color, in the folder like in the video."""
        ann = self.create_annotation({"folder": True})
        colors = {"r": [250, 0], "g": [0, 250], "b": [250, 0]}
        with patch.object(sppasFaceSightsImageWriter, "get_colors", return_value=colors):
            ann.run(self.write_video([[self.LEFT, self.RIGHT]] * 5), self.output)
        image = sppasImage(filename=self.path_of(os.path.join("result-sights", "000000", "img_000000.jpg")))
        for x, expected in ((self.LEFT, (250, 0, 250)), (self.RIGHT, (0, 250, 0))):
            # The background of the name, at the top of the face
            for value, expected_value in zip(image[104, x + self.SIZE - 4].tolist(), expected):
                self.assertAlmostEqual(expected_value, value, delta=40)

    # ------------------------------------------------------------------------

    def test_folder_without_tag(self):
        """There's no image to save in the folder: it is not created."""
        inputs = self.write_video([[self.LEFT]] * 5)
        for tag in (False, True):
            with self.subTest(tag=tag):
                output = self.path_of("tag{!s:s}-sights".format(tag))
                self.create_annotation({"folder": True, "tag": tag}).run(inputs, output)
                self.assertEqual(tag, os.path.exists(output))

    # ------------------------------------------------------------------------

    def test_video_crop(self):
        """The cropped images are saved, with the option folder or not."""
        inputs = self.write_video([[self.LEFT, self.RIGHT]] * 5)
        for folder in (False, True):
            with self.subTest(folder=folder):
                ann = self.create_annotation({"crop": True, "folder": folder, "tag": False})
                ann.run(inputs, self.path_of("crop{!s:s}-sights".format(folder)))
                images = os.listdir(self.path_of(os.path.join("crop{!s:s}-sights".format(folder), "000000")))
                self.assertEqual(10, len(images))

    # ------------------------------------------------------------------------

    def test_face_at_another_place(self):
        """The sights are not smoothed with the ones of the previous place."""
        for nb in (10, 24, 27):
            with self.subTest(nb=nb):
                faces = [[self.LEFT]] * nb + [[]] * 5 + [[self.RIGHT]] * 20
                # The identifier is the same at both places
                inputs = self.write_video(faces)
                self.write(self.read("speaker-ident.csv").replace("id450", "id100"), "speaker-ident.csv")
                self.create_annotation({}).run(inputs, self.output)
                noses = [image.get("id100") for image in self.read_noses()]
                self.assertEqual([self.LEFT + self.NOSE] * nb + [None] * 5 + [self.RIGHT + self.NOSE] * 20, noses)

    # ------------------------------------------------------------------------

    def test_image_without_coordinates(self):
        """The error is raised if the coordinates of the faces can't be read."""
        ann = self.create_annotation({})
        for faces in ("", "these;are;not;coordinates\n"):
            with self.subTest(faces=faces):
                image, _ = self.write_image([self.LEFT])
                inputs = [image, self.write(faces, "picture-ident.csv")]
                with self.assertRaises(sppasError) as context:
                    ann.run(inputs, self.output)
                self.assertIn("No face detected", str(context.exception))

    # ------------------------------------------------------------------------

    def test_image_with_a_face_outside(self):
        """A face outside the image is ignored."""
        ann = self.create_annotation({"crop": True})
        result = ann.run(self.write_image([700, self.LEFT]), self.output)
        self.assertEqual(["result-sights.xra", "result-sights.jpg", "result_1-sights.jpg"],
                         [os.path.basename(f) for f in result])
        with self.assertRaises(EmptyOutputError):
            ann.run(self.write_image([700]), self.path_of("outside-sights"))

    # ------------------------------------------------------------------------

    def test_video_with_a_face_outside(self):
        """A face outside the images is ignored, the other one has its sights."""
        inputs = self.write_video([[700, self.LEFT]] * 30)
        ann = self.create_annotation({"crop": True, "folder": True})
        ann.run(inputs, self.output)
        self.assertEqual([{"id100": self.LEFT + self.NOSE}] * 30, self.read_noses())
        with self.assertRaises(EmptyOutputError):
            ann.run(self.write_video([[700]] * 30), self.path_of("outside-sights"))

    # ------------------------------------------------------------------------

    def test_no_sights(self):
        """No file is created, and the user is informed."""
        for inputs in (self.write_video([[]] * 30), self.write_video([[self.LEFT]] * 30),
                       self.write_image([self.LEFT])):
            with self.subTest(inputs=inputs):
                ann = self.create_annotation({"folder": True}, missing=[self.LEFT])
                before = sorted(os.listdir(self.path_of("")))
                with patch.object(ann.logfile, "print_message") as printed:
                    with self.assertRaises(EmptyOutputError):
                        ann.run(inputs, self.output)
                self.assertEqual(info(1334, "annotations"), printed.call_args[0][0])
                self.assertEqual(before, sorted(os.listdir(self.path_of(""))))

    # ------------------------------------------------------------------------

    def test_first_sights_after_several_buffers(self):
        """The images before the first sights are in the result too."""
        faces = [[]] * 60 + [[self.LEFT]] * 10
        self.create_annotation({}).run(self.write_video(faces), self.output)
        self.assertEqual([{}] * 60 + [{"id100": self.LEFT + self.NOSE}] * 10, self.read_noses())

    # ------------------------------------------------------------------------

    def test_read_scores(self):
        """A score can be missing in a CSV file, for one sight or for all of them."""
        values = ";".join(str(i) for i in range(68))
        line = "1;id100;0.020;1;1;0;none;68;" + values + ";" + values + ";"
        scores = ["0.5"] * 67 + ["none"]
        for content, expected in ((line, [None] * 68), (line + ";".join(scores) + ";", [0.5] * 67 + [None])):
            reader = sppasSightsVideoReader(self.write(content + "\n", "scores.csv"))
            self.assertEqual(1, len(reader.sights))
            self.assertEqual(expected, [s[3] for s in reader.sights[0][0]])

    # ------------------------------------------------------------------------

    def test_read_missing_images(self):
        """Each missing image of an XRA file has its own time value."""
        self.create_annotation({}).run(self.write_video([[self.LEFT]] * 10), self.output)
        trs = sppasTrsRW(self.path_of("result-sights.xra")).read()
        for i in (6, 5, 4):
            trs[0].pop(i)
        sppasTrsRW(self.path_of("holes.xra")).write(trs)
        reader = sppasSightsVideoReader(self.path_of("holes.xra"))
        self.assertEqual([[]] * 3, reader.ids[4:7])
        for i, midpoint in enumerate(reader.midpoints):
            self.assertAlmostEqual(0.02 + (0.04 * i), midpoint, places=3)
