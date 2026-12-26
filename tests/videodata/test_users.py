"""
:filename: tests.videodata.test_users.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of what uses the package videodata.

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
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from sppas.core.config import paths
from sppas.src.annotations.Anonym.anonymvideo import sppasVideoAnonymizer
from sppas.src.annotations.FaceDetection import ImageFaceDetection
from sppas.src.annotations.FaceDetection.videofacedetect import VideoFaceDetection
from sppas.src.annotations.FaceIdentity import sppasKidsVideoReader
from sppas.src.annotations.FaceIdentity import sppasKidsVideoWriter
from sppas.src.annotations.FaceIdentity.kidsbuffer import sppasKidsVideoBuffer
from sppas.src.annotations.FaceSights.imgfacemark import ImageFaceLandmark
from sppas.src.annotations.FaceSights.kidsightswriter import sppasKidsSightsVideoWriter
from sppas.src.annotations.FaceSights.sightsbuffer import sppasKidsSightsVideoBuffer
from sppas.src.annotations.FaceSights.videofacemark import VideoFaceLandmark
from sppas.src.annotations.HandPose.videosightswriter import sppasSightsVideoWriter
from sppas.src.anndata import sppasXRA
from sppas.src.imgdata import sppasCoords
from sppas.src.imgdata import sppasImage
from sppas.src.imgdata import sppasSights
from sppas.src.videodata import sppasCoordsVideoReader
from sppas.src.videodata import sppasCoordsVideoWriter
from sppas.src.videodata import sppasSightsVideoBuffer
from sppas.src.videodata import sppasVideoReader

from tests.videodata.test_video import create_frame
from tests.videodata.test_video import create_video
from tests.videodata.test_video import frame_index
from tests.videodata.test_video import set_orientation
from tests.videodata.test_video import use_trash

# ---------------------------------------------------------------------------


class FixedFaceDetection(ImageFaceDetection):
    """Detect the same face in all images, without any model."""

    def get_nb_recognizers(self):
        """Override. The detector is ready."""
        return 1

    def detect(self, image):
        """Override. A face is detected if the image is not too small."""
        self.invalidate()
        if image.width > 50:
            self._coords.append(sppasCoords(40, 35, 20, 20, 0.9))

# ---------------------------------------------------------------------------


class FixedFaceLandmark(ImageFaceLandmark):
    """Detect the sights in the middle of a face, without any model."""

    def __init__(self, undetected=()):
        """Create a new instance.

        :param undetected: (tuple) Numbers, from 0, of the detections which fail

        """
        super(FixedFaceLandmark, self).__init__()
        self.__undetected = undetected
        self.__nb = 0

    def get_nb_recognizers(self):
        """Override. The detector is ready."""
        return 1

    def _detect(self, image, coords=None):
        """Override. The sights are detected in all faces, except the un-detected ones."""
        self.__nb += 1
        if self.__nb - 1 in self.__undetected:
            return False
        for i in range(len(self._sights)):
            self._sights.set_sight(i, coords.x + coords.w // 2, coords.y + coords.h // 2)
        return True

# ---------------------------------------------------------------------------


class UsersTestCase(unittest.TestCase):
    """Base of the tests: a video in a temporary folder."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.video = self.path("video.mp4")
        create_video(self.video, nb=25)
        use_trash(self, self.path("trash"))

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def path(self, name):
        """Return the full name of a file."""
        return os.path.join(self.temp, name)

    # -----------------------------------------------------------------------

    def read_frames(self, filename):
        """Return the indexes of the images of a video."""
        reader = sppasVideoReader()
        reader.open(filename)
        indexes = [frame_index(img) for img in reader.read(from_pos=0)]
        reader.close()
        return indexes

# ---------------------------------------------------------------------------


class TestAnnotations(UsersTestCase):
    """The automatic annotations of a video."""

    def test_face_detection(self):
        """The same writer is used to annotate several videos."""
        detector = VideoFaceDetection(FixedFaceDetection())
        detector.set_portrait(False)
        writer = sppasCoordsVideoWriter()
        writer.set_options(csv=True, xra=True, tag=True)
        for name in ("one", "two", "one"):
            created = detector.video_face_detect(self.video, writer, self.path(name))
            writer.close()
            self.assertEqual({self.path(name + ext) for ext in (".csv", ".xra", ".mp4")}, set(created))
            for ext in (".csv", ".xra"):
                coords = sppasCoordsVideoReader(self.path(name + ext)).coords
                self.assertEqual([[sppasCoords(40, 35, 20, 20)]] * 25, coords)
            self.assertEqual(25, len(self.read_frames(self.path(name + ".mp4"))))

    # -----------------------------------------------------------------------

    def test_kids(self):
        """Coordinates and identifiers of persons."""
        bv = sppasKidsVideoBuffer(self.video, size=10)
        writer = sppasKidsVideoWriter()
        writer.set_options(csv=True, xra=True, tag=False)
        read_next = True
        while read_next is True:
            read_next = bv.next()
            for i in range(len(bv)):
                bv.append_coordinate(i, sppasCoords(10, 20, 30, 40, 0.5))
                if i == 4:
                    bv.append_coordinate(i, sppasCoords(50, 20, 30, 40, 0.5))
                self.assertEqual(len(bv.get_ids(i)), len(bv.get_coordinates(i)))
            writer.write(bv, self.path("kids"))
        bv.close()
        writer.close()
        nb_faces = [2 if i % 10 == 4 else 1 for i in range(25)]
        for ext in (".csv", ".xra"):
            reader = sppasKidsVideoReader(self.path("kids" + ext))
            self.assertEqual(nb_faces, [len(c) for c in reader.coords])
            self.assertEqual(["1", "2"], reader.ids[14])

    # -----------------------------------------------------------------------

    def write_identity(self, faces, nb=25):
        """Write the files of the identity, CSV and XRA, and the expected data.

        A person is always at the same place: it depends on the last digit of the identifier.

        :param faces: (dict) Index of an image: list of identifiers
        :param nb: (int) Number of images of the video
        :return: (list, list) The coordinates and the identifiers of each image

        """
        all_ids = [faces.get(i, list()) for i in range(nb)]
        all_coords = [[sppasCoords(50 * int(name[-1]) - 40, 20, 30, 40, 0.5) for name in ids] for ids in all_ids]
        bv = sppasKidsVideoBuffer(self.video, size=10)
        writer = sppasKidsVideoWriter()
        writer.set_options(csv=True, xra=True, tag=False)
        read_next = True
        while read_next is True:
            read_next = bv.next()
            begin, end = bv.get_buffer_range()
            for i in range(begin, end + 1):
                bv.set_coordinates(i - begin, all_coords[i])
                bv.set_ids(i - begin, all_ids[i])
            writer.write(bv, self.path("video"), "-ident")
        bv.close()
        writer.close()
        return all_coords, all_ids

    # -----------------------------------------------------------------------

    def test_identity_reader(self):
        """The CSV and the XRA files of the identity give the same data."""
        for faces in (
                # nobody in the first image, nor at the end of the video
                {1: ["id001"], 2: ["id002", "id001"], 3: ["id002"], 9: ["id001"], 10: ["id001", "id002", "id003"]},
                # an image starts with a person who is not the first one
                {i: ["id002", "id001"] for i in range(25)},
                # nobody in the video
                dict(),
                # the identifiers are numbers
                {i: ["1", "2"] for i in range(3, 20)}):
            all_coords, all_ids = self.write_identity(faces)
            for ext in (".csv", ".xra"):
                reader = sppasKidsVideoReader(self.path("video-ident" + ext))
                self.assertEqual(all_ids, reader.ids, ext)
                self.assertEqual(all_coords, reader.coords, ext)
                if len(reader.coords[10]) > 0:
                    self.assertEqual(0.5, reader.coords[10][0].get_confidence())
            os.remove(self.path("video-ident.csv"))
            os.remove(self.path("video-ident.xra"))

    # -----------------------------------------------------------------------

    def test_face_detection_reader(self):
        """The files of the face detection: a face has no identifier, but a number."""
        detector = VideoFaceDetection(FixedFaceDetection())
        detector.set_portrait(False)
        writer = sppasCoordsVideoWriter()
        writer.set_options(csv=True, xra=True, tag=False)
        detector.video_face_detect(self.video, writer, self.path("faces"))
        writer.close()
        reader = sppasKidsVideoReader(self.path("faces.csv"))
        self.assertEqual([["1"]] * 25, reader.ids)
        self.assertEqual([[sppasCoords(40, 35, 20, 20)]] * 25, reader.coords)

    # -----------------------------------------------------------------------

    def test_face_sights_of_identity(self):
        """The sights are the same with the CSV and the XRA files of the identity."""
        faces = {i: ["id001"] for i in range(1, 25) if i != 12}
        self.write_identity(faces)
        results = list()
        for ext in (".csv", ".xra"):
            writer = sppasKidsSightsVideoWriter()
            writer.set_options(csv=True, xra=False, tag=True)
            landmark = VideoFaceLandmark(FixedFaceLandmark())
            created = landmark.video_face_sights(self.video, self.path("video-ident" + ext), writer, self.path("out"))
            writer.close()
            self.assertEqual({self.path("out.csv"), self.path("out.mp4")}, set(created))
            self.assertEqual(25, len(self.read_frames(self.path("out.mp4"))))
            with open(self.path("out.csv"), encoding="utf-8") as fp:
                results.append(fp.readlines())
            os.remove(self.path("out.csv"))
            os.remove(self.path("out.mp4"))
        self.assertEqual(results[0], results[1])
        names = [line.split(";")[1] for line in results[0]]
        self.assertEqual(["id001" if i in faces else "none" for i in range(25)], names)

    # -----------------------------------------------------------------------

    def test_face_sights_of_persons(self):
        """The sights of a person are the right ones, even if not in all images."""
        create_video(self.video, nb=60)
        # one buffer has 25 images, and its last 6 ones are used to smooth the next one
        persons = (["id001"], ["id002"], list(), ["id002", "id001"], ["id003", "id001"], ["id003"],
                   ["id001", "id002", "id003"])
        faces = {i: persons[(i // 4) % 7] for i in range(60)}
        self.write_identity(faces, nb=60)
        results = self.face_sights(FixedFaceLandmark(), nb=60)
        for i in range(60):
            expected = [(name, {str(50 * int(name[-1]) - 25)}, {"40"}) for name in faces[i]]
            self.assertEqual(expected, results[i], i)

    # -----------------------------------------------------------------------

    def test_undetected_face_sights(self):
        """The sights which are not detected do not change the ones of the other images."""
        create_video(self.video, nb=60)
        self.write_identity({i: ["id001", "id002"] for i in range(60)}, nb=60)
        # the sights of the 1st person are not detected in the following images
        for images in ((23,), (7, 24, 25), (19, 20, 21, 22, 23, 24), tuple(range(25)), tuple(range(60))):
            results = self.face_sights(FixedFaceLandmark([2 * i for i in images]), nb=60)
            for i in range(60):
                expected = [("id001", {"25"}, {"40"}), ("id002", {"75"}, {"40"})]
                if i in images:
                    expected[0] = ("id001", {"\n"}, set())
                self.assertEqual(expected, results[i], (images, i))

    # -----------------------------------------------------------------------

    def face_sights(self, detector, nb):
        """Return the sights of the persons of the identity file, for each image.

        :param detector: (FixedFaceLandmark) The detector of the sights
        :param nb: (int) Number of images of the video
        :return: (list of list) Identifier, set of x values and set of y values of each person

        """
        writer = sppasKidsSightsVideoWriter()
        writer.set_options(csv=True, xra=True, tag=True)
        landmark = VideoFaceLandmark(detector)
        landmark.video_face_sights(self.video, self.path("video-ident.csv"), writer, self.path("out"))
        writer.close()
        self.assertEqual(nb, len(self.read_frames(self.path("out.mp4"))))
        results = [list() for i in range(nb)]
        with open(self.path("out.csv"), encoding="utf-8") as fp:
            for line in fp:
                columns = line.split(";")
                if columns[1] != "none":
                    x, y = set(columns[8:76]), set(columns[76:144])
                    results[int(columns[0]) - 1].append((columns[1], x, y))
        for ext in (".csv", ".xra", ".mp4"):
            os.remove(self.path("out" + ext))
        return results

    # -----------------------------------------------------------------------

    def test_face_sights(self):
        bv = sppasKidsSightsVideoBuffer(self.video, size=10)
        writer = sppasKidsSightsVideoWriter()
        writer.set_options(csv=True, xra=True, tag=True)
        sights = sppasSights(68)
        for i in range(68):
            sights.set_sight(i, 40 + (i % 10), 40 + (i // 10))
        read_next = True
        while read_next is True:
            read_next = bv.next()
            for i in range(len(bv)):
                bv.set_coordinates(i, [sppasCoords(30, 30, 40, 40, 0.5)])
                bv.set_sight(i, 0, sights)
            writer.write(bv, self.path("sights"))
        bv.close()
        writer.close()
        xra = sppasXRA()
        xra.read(self.path("sights.xra"))
        self.assertEqual([68] * 25, [len(ann.get_labels()) for ann in xra[0]])
        self.assertEqual(25, len(self.read_frames(self.path("sights.mp4"))))
        with open(self.path("sights.csv"), encoding="utf-8") as fp:
            self.assertEqual(25, len(fp.readlines()))

    # -----------------------------------------------------------------------

    def test_hands(self):
        bv = sppasSightsVideoBuffer(self.video, size=10)
        writer = sppasSightsVideoWriter()
        writer.set_options(csv=True, xra=True, tag=True, folder=True)
        sights = sppasSights(21)
        for i in range(21):
            sights.set_sight(i, 40 + i, 40 + i, i - 3, 0.5 + (i / 100.))
        sights.set_sight_z(20, None)
        read_next = True
        while read_next is True:
            read_next = bv.next()
            bv.append_sight(3, sights)
            writer.write(bv, self.path("hands"))
        bv.close()
        writer.close()
        xra = sppasXRA()
        xra.read(self.path("hands.xra"))
        self.assertEqual([21 if i % 10 == 3 else 0 for i in range(25)], [len(ann.get_labels()) for ann in xra[0]])
        for i, label in enumerate(xra[0][3].get_labels()):
            tag = label.get_best()
            self.assertEqual("00_sight{:02d}".format(i), label.get_key())
            expected = "({0:d},{0:d},{1:d},0)".format(40 + i, i - 3)
            if i == 20:
                expected = "(60,60)"
            self.assertEqual(expected, tag.get_content())
            self.assertEqual(0.5 + (i / 100.), label.get_score(tag))
        with open(self.path("hands.csv"), "r", encoding="utf-8") as fd:
            columns = fd.readlines()[3].strip().split(";")
        self.assertEqual([str(i - 3) for i in range(20)] + ["none"], columns[49:70])
        self.assertEqual(25, len(self.read_frames(self.path("hands.mp4"))))
        # the images are in a folder for each buffer, with the sights
        for begin, end in ((0, 10), (10, 20), (20, 25)):
            folder = os.path.join(self.path("hands"), "{:06d}".format(begin))
            self.assertEqual(["img_{:06d}.jpg".format(i) for i in range(begin, end)], sorted(os.listdir(folder)))
            for i in (begin, begin + 3):
                image = sppasImage(filename=os.path.join(folder, "img_{:06d}.jpg".format(i)))
                self.assertEqual(i == begin + 3, int(image[42, 42].max()) > 60)

    # -----------------------------------------------------------------------

    def test_unreadable_images(self):
        """An image which can't be read is in the video, even if it is the first one."""
        for buffer_class, writer_class, pattern in (
                (sppasKidsVideoBuffer, sppasKidsVideoWriter, "tag"),
                (sppasKidsSightsVideoBuffer, sppasKidsSightsVideoWriter, ""),
                (sppasSightsVideoBuffer, sppasSightsVideoWriter, "")):
            for unreadable in ((0,), (4,), (10,), tuple(range(10))):
                name = "{:s}{:d}{:d}".format(writer_class.__name__, unreadable[0], len(unreadable))
                bv = buffer_class(self.video, size=10)
                writer = writer_class()
                writer.set_options(csv=True, xra=True, tag=True)
                writer.set_video_output(writer_class is sppasKidsVideoWriter)
                read_next = True
                while read_next is True:
                    read_next = bv.next()
                    begin, end = bv.get_buffer_range()
                    for i in unreadable:
                        if begin <= i <= end:
                            bv.set_at(None, i - begin)
                    writer.write(bv, self.path(name), pattern)
                bv.close()
                writer.close()

                # it is a blank image, or the previous one of the buffer for the sights of the faces
                indexes = [0 if i in unreadable else i for i in range(25)]
                if writer_class is sppasKidsSightsVideoWriter and unreadable == (4,):
                    indexes[4] = 3
                self.assertEqual(indexes, self.read_frames(self.path(name + pattern + ".mp4")), name)
                if writer_class is sppasKidsVideoWriter:
                    self.assertEqual(indexes, self.read_frames(self.path(name + ".mp4")), name)
                reader = sppasVideoReader()
                reader.open(self.path(name + pattern + ".mp4"))
                self.assertEqual((160, 90), reader.get_size())
                reader.close()
                xra = sppasXRA()
                xra.read(self.path(name + pattern + ".xra"))
                self.assertEqual(25, len(xra[0]))

    # -----------------------------------------------------------------------

    def test_anonymization(self):
        """The orientation of the video is the one of the anonymized video."""

        class Detector:
            """Return the coordinates of a face."""

            def image_face_detect(self, image):
                """Detect the same face in all images."""
                return [sppasCoords(5, 5, 30, 20)]

        set_orientation(self.video, (-1, 0, 0, -1))
        anonymizer = sppasVideoAnonymizer(self.video, Detector())
        anonymizer.ianonymize([(0.2, 0.4)], self.path("anonym.mp4"))
        source, result = sppasVideoReader(), sppasVideoReader()
        source.open(self.video)
        result.open(self.path("anonym.mp4"))
        self.assertEqual(source.get_size(), result.get_size())
        self.assertEqual(25, result.get_nframes())
        for i in range(25):
            img1, img2 = source.read_frame(), result.read_frame()
            # the blue band is at the bottom of both videos
            self.assertGreater(int(img1[85, 80, 0]), 200)
            self.assertGreater(int(img2[85, 80, 0]), 200)
            self.assertLess(int(img2[85, 80, 1]), 60)
        source.close()
        result.close()

# ---------------------------------------------------------------------------


class TestScripts(UsersTestCase):
    """The scripts with a video."""

    def run_script(self, name, *args):
        """Run a script and check it does not fail."""
        script = os.path.join(paths.sppas, "scripts", name)
        result = subprocess.run([sys.executable, script] + list(args),
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        self.assertEqual(0, result.returncode, result.stderr)

    # -----------------------------------------------------------------------

    def test_vid_to_img(self):
        self.run_script("vid_to_img.py", "-i", self.video, "-o", self.path("images"))
        self.assertEqual(["img_{:02d}.png".format(i) for i in range(25)], sorted(os.listdir(self.path("images"))))
        self.assertEqual(24, frame_index(sppasImage(filename=os.path.join(self.path("images"), "img_24.png"))))

    # -----------------------------------------------------------------------

    def test_img_to_cartoon(self):
        """A video of an image, with or without transparency, and of a video."""
        create_frame(5).write(self.path("bgr.png"))
        create_frame(5).ialpha(255).write(self.path("bgra.png"))
        create_video(self.path("fps.mp4"), nb=12, width=200, height=100, fps=10.)
        for name, options, nb, size, fps in (("bgr.png", [], 173, (160, 90), 25.),
                                             ("bgra.png", ["--color"], 173, (160, 90), 25.),
                                             ("video.mp4", [], 25, (160, 90), 25.),
                                             ("fps.mp4", ["--color"], 12, (200, 100), 10.)):
            output = self.path("cartoon.mp4")
            self.run_script("img_to_cartoon.py", "-i", self.path(name), "-o", output, "--quiet", *options)
            reader = sppasVideoReader()
            reader.open(output)
            self.assertEqual(nb, reader.get_nframes())
            self.assertEqual(size, reader.get_size())
            self.assertEqual(fps, reader.get_framerate())
            reader.close()
            os.remove(output)

    # -----------------------------------------------------------------------

    def test_img_to_cartoon_transparency(self):
        """The transparency is the one of the image, the colors do not depend on it."""
        image = create_frame(5).ialpha(255)
        image[:, :80, 3] = 10
        image.write(self.path("bgra.png"))
        create_frame(5).write(self.path("bgr.png"))
        for options in ([], ["--color"]):
            results = list()
            for name in ("bgr.png", "bgra.png"):
                self.run_script("img_to_cartoon.py", "-i", self.path(name), "-o", self.path("out.png"),
                                "--quiet", *options)
                results.append(np.asarray(sppasImage(filename=self.path("out.png"))))
            self.assertEqual((90, 160, 4), results[1].shape)
            self.assertTrue(np.array_equal(np.asarray(image)[:, :, 3], results[1][:, :, 3]))
            self.assertTrue(np.array_equal(results[0][:, :, :3], results[1][:, :, :3]))

    # -----------------------------------------------------------------------

    def test_img_to_vid(self):
        """The options are the ones of the created video."""
        os.mkdir(self.path("images"))
        for i in (1, 2):
            create_frame(i).write(os.path.join(self.path("images"), "{:d}.png".format(i)))
        self.run_script("img_to_vid.py", "-i", self.path("images"), "-o", self.path("out.mp4"),
                        "-m", "2", "-r", "2", "-f", "12.5")
        self.assertEqual([1, 1, 2, 2, 1, 1, 2, 2], self.read_frames(self.path("out.mp4")))
        reader = sppasVideoReader()
        reader.open(self.path("out.mp4"))
        self.assertEqual(12.5, reader.get_framerate())
        self.assertEqual((1920, 1080), reader.get_size())
        reader.close()
        # by default, the video is in the folder of the images, at 25 fps
        self.run_script("img_to_vid.py", "-i", self.path("images"), "--quiet")
        self.assertEqual([1, 2], self.read_frames(os.path.join(self.path("images"), "video.mp4")))
