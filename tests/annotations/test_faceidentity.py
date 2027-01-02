# -*- coding: utf8 -*-
"""
:filename: tests.annotations.test_faceidentity.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the identification of the persons of a video.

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
import importlib
import io
import os
import sys
import unittest
from unittest.mock import patch

import numpy

import sppas.src.annotations.FaceIdentity as FaceIdentity
from sppas.bin.faceidentity import faceidentity
from sppas.core.config import cfg
from sppas.core.coreutils import info
from sppas.core.coreutils import IntervalRangeException
from sppas.core.coreutils import NegativeValueError
from sppas.core.coreutils import sppasError
from sppas.src.annotations import sppasParam
from sppas.src.annotations.FaceIdentity import sppasFaceIdentifier
from sppas.src.annotations.FaceIdentity import sppasKidsVideoReader
from sppas.src.annotations.FaceIdentity import VideoCoordsIdentification
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.imgdata import sppasCoords
from sppas.src.imgdata import sppasImage
from sppas.src.videodata import sppasVideoReader
from sppas.src.videodata import sppasVideoReaderBuffer
from sppas.src.videodata import sppasVideoWriter
from tests.resources.folder_case import FolderTestCase
from tests.videodata.test_video import use_trash

# ---------------------------------------------------------------------------


class TestFaceIdentityPackage(unittest.TestCase):

    def test_without_video_feature(self):
        """All the classes of the package are defined if the video feature is not installed."""
        classes = {name: getattr(FaceIdentity, name) for name in FaceIdentity.__all__}
        self.addCleanup(importlib.reload, FaceIdentity)
        for name in classes:
            delattr(FaceIdentity, name)
        with patch.object(type(cfg), "feature_installed", return_value=False):
            importlib.reload(FaceIdentity)
        for name in classes:
            with self.subTest(name=name):
                self.assertTrue(hasattr(FaceIdentity, name))

# ---------------------------------------------------------------------------


class TestFaceIdentityRun(FolderTestCase):
    """Test the identification of persons: each one is a distinct textured square."""

    SIZE = 60
    LEFT = (100, 100, SIZE, SIZE)
    RIGHT = (450, 150, SIZE, SIZE)

    def setUp(self):
        super(TestFaceIdentityRun, self).setUp()
        use_trash(self, self.path_of("trash"))
        self.output = self.path_of("result-ident")
        self.persons = list()
        for seed in (1, 2):
            texture = numpy.random.RandomState(seed).randint(0, 255, (6, 6, 3), numpy.uint8)
            self.persons.append(texture.repeat(10, axis=0).repeat(10, axis=1))

    # -----------------------------------------------------------------------

    def write_inputs(self, nb_images, left=None, right=None, name="speaker"):
        """Write a video with two persons and the file with their coordinates.

        :param nb_images: (int) Number of images of the video
        :param left: (list) Index of the images with the person at left, None for all
        :param right: (list) Index of the images with the person at right, None for all
        :param name: (str) Name of the files without extension
        :return: (list) Name of the video and of the coordinates

        """
        writer = sppasVideoWriter()
        writer.set_size(640, 360)
        writer.set_fps(25.)
        writer.open(self.path_of(name + ".mp4"))
        lines = list()
        for i in range(nb_images):
            image = numpy.full((360, 640, 3), 90, numpy.uint8)
            nb = 0
            for person, images, (x, y, w, h) in zip(self.persons, (left, right), (self.LEFT, self.RIGHT)):
                if images is None or i in images:
                    image[y:y+h, x:x+w] = person
                    nb += 1
                    lines.append("{};{};{:.3f};0.95;1;{};{};{};{};1;0;".format(i + 1, nb, i / 25., x, y, w, h))
            if nb == 0:
                lines.append("{};0;{:.3f};none;0;0;0;0;0;1;0;".format(i + 1, i / 25.))
            writer.write(sppasImage(input_array=image))
        writer.close()
        return [self.path_of(name + ".mp4"), self.write("\n".join(lines) + "\n", name + "-face.csv")]

    # -----------------------------------------------------------------------

    @staticmethod
    def create_annotation(options):
        """Return the annotation with the given options, and the default ones.

        :param options: (dict) Options which don't have their default value

        """
        parameters = sppasParam(["faceidentity.json"])
        index = parameters.activate_annotation("faceident")
        for key in options:
            parameters.set_option_value(index, key, options[key])
        ann = sppasFaceIdentifier()
        ann.fix_options(parameters.get_options(index))
        return ann

    # -----------------------------------------------------------------------

    def read_persons(self, name="result-ident.xra"):
        """Return a dictionary for each image, with the coordinates of each identifier."""
        reader = sppasKidsVideoReader(self.path_of(name))
        persons = list()
        for ids, coords in zip(reader.ids, reader.coords):
            persons.append({i: (c.x, c.y, c.w, c.h) for i, c in zip(ids, coords)})
        return persons

    # -----------------------------------------------------------------------

    def test_two_persons(self):
        """Each created file is once in the result, even if it is written several times."""
        inputs = self.write_inputs(100)
        result = self.create_annotation({}).run(inputs, self.output)
        names = ["result-ident.mp4", "result-ident.xra", "result-identid001.mp4", "result-identid001.xra",
                 "result-identid002.mp4", "result-identid002.xra"]
        self.assertEqual(names, sorted([os.path.basename(f) for f in result]))
        self.assertEqual([{"id001": self.LEFT, "id002": self.RIGHT}] * 100, self.read_persons())

    # -----------------------------------------------------------------------

    def test_without_output(self):
        """The result is the persons of each image."""
        inputs = self.write_inputs(30, right=range(15, 30))
        result = self.create_annotation({}).run(inputs)
        self.assertEqual(30, len(result))
        self.assertEqual([("id001", self.LEFT)], result[0])
        self.assertEqual([("id001", self.LEFT), ("id002", self.RIGHT)], result[29])

        printed = io.StringIO()
        with patch.object(sys, "argv", ["faceidentity.py", "-i", inputs[0], "-c", inputs[1]]):
            with contextlib.redirect_stdout(printed):
                faceidentity()
        lines = printed.getvalue().splitlines()
        self.assertEqual(["Image 0:", "id001: (100,100) (60,60): 0.950000", "Image 1:"], lines[:3])

    # -----------------------------------------------------------------------

    def test_output_pattern(self):
        ann = self.create_annotation({"outputpattern": "-person", "ident": False})
        result = ann.run(self.write_inputs(20), self.path_of("result-person"))
        self.assertEqual(["result-person.mp4", "result-person.xra"], sorted([os.path.basename(f) for f in result]))

        # Without pattern, the name is the given one
        ann = self.create_annotation({"outputpattern": "", "ident": False})
        result = ann.run(self.write_inputs(20), self.path_of("other"))
        self.assertIn(self.path_of("other.xra"), result)

    # -----------------------------------------------------------------------

    def test_nb_images(self):
        """The option is the number of stored images of each person, in addition to the reference."""
        inputs = self.write_inputs(60)
        for value in (1, 5, 20, 40, 50):
            with self.subTest(value=value):
                result = self.create_annotation({"nbfrimg": value}).run(inputs, self.output)
                self.assertEqual(6, len(result))
                self.assertEqual(2 * (value + 1), len(os.listdir(self.path_of("result"))))
        for value in (-1, 51):
            with self.assertRaises(IntervalRangeException):
                sppasFaceIdentifier().set_nb_images_recognizer(value)

    # -----------------------------------------------------------------------

    def test_video_after_a_failure(self):
        """The failure of a video has no effect on the next one."""
        ann = self.create_annotation({"ident": False})
        inputs = self.write_inputs(100, name="failed")
        read_frame = sppasVideoReader.read_frame
        frames = list()

        def failure(reader, *args):
            frames.append(reader)
            if len(frames) > 290:
                raise OSError("The image can't be read.")
            return read_frame(reader, *args)

        with patch.object(sppasVideoReader, "read_frame", failure):
            with self.assertRaises(OSError):
                ann.run(inputs, self.path_of("failed-ident"))
        ann.run(self.write_inputs(20), self.output)
        self.assertEqual(20, len(self.read_persons()))
        self.assertFalse(os.path.exists(self.path_of("failed-ident.xra")))

        # The coordinates are not the ones of this video
        with self.assertRaises(sppasError):
            ann.run([inputs[0], self.path_of("speaker-face.csv")], self.output)
        ann.run(inputs, self.output)
        self.assertEqual(100, len(self.read_persons()))

    # -----------------------------------------------------------------------

    def test_coords_outside_the_image(self):
        """They are ignored, and the other ones are annotated."""
        inputs = self.write_inputs(20)
        lines = self.read("speaker-face.csv").splitlines()
        for i, outside in ((0, "700;100;60;60"), (10, "100;400;60;60"), (20, "100;100;0;60")):
            self.assertIn("100;100;60;60", lines[i])
            lines[i] = lines[i].replace("100;100;60;60", outside)
        self.write("\n".join(lines) + "\n", "speaker-face.csv")
        result = self.create_annotation({}).run(inputs)
        self.assertEqual(20, len(result))
        for persons in result:
            self.assertIn(self.RIGHT, [coords for _, coords in persons])
            for _, coords in persons:
                self.assertIn(coords, (self.LEFT, self.RIGHT))

    # -----------------------------------------------------------------------

    def test_coords_of_the_missing_images(self):
        """A person who is not detected in some images has the last coordinates."""
        inputs = self.write_inputs(50, left=[0, 1] + list(range(5, 50)))
        self.create_annotation({}).run(inputs, self.output)
        self.assertEqual([self.LEFT] * 50, [persons["id001"] for persons in self.read_persons()])
        exported = [persons["id001"] for persons in self.read_persons("result-identid001.xra")]
        self.assertEqual([exported[0]] * 50, exported)

    # -----------------------------------------------------------------------

    def find_person(self, inputs, options, identifier="id001"):
        """Return the index of the images with the person, in both created files."""
        self.create_annotation(options).run(inputs, self.output)
        found = list()
        for name in ("result-ident.xra", "result-ident" + identifier + ".xra"):
            persons = self.read_persons(name)
            found.append([i for i in range(len(persons)) if identifier in persons[i]])
        self.assertEqual(found[0], found[1])
        return found[0]

    # -----------------------------------------------------------------------

    def test_person_who_leaves(self):
        """Nothing is added after the last detection nor before the first one."""
        inputs = self.write_inputs(200, left=range(50), right=range(80, 200))
        self.assertEqual(list(range(50)), self.find_person(inputs, {}))
        self.assertEqual(list(range(80, 200)), self.find_person(inputs, {}, "id002"))

        # The last area of the person is exported, until the end of the 3 seconds.
        # It has a black frame, which is not in the images with the person.
        reader = sppasVideoReader()
        reader.open(self.path_of("result-identid001.mp4"))
        for i in range(200):
            image = reader.read_frame()
            if i in (49, 50, 74, 75, 199):
                with self.subTest(image=i):
                    self.assertEqual(i < 75, int(image.max()) > 20)
                    middle = image.width // 2
                    for y in (5, 35, image.height - 36, image.height - 6):
                        self.assertEqual(i < 50, int(image[y, middle].max()) > 30)
        reader.close()

    # -----------------------------------------------------------------------

    def test_max_missing_images(self):
        """The maximum number of images to fill in is an option, and 4 is its default value."""
        for nb_missing in (1, 4, 5, 10):
            detected = list(range(20)) + list(range(20 + nb_missing, 60))
            inputs = self.write_inputs(60, left=detected)
            for options, maximum in (({}, 4), ({"maxmissing": 0}, 0), ({"maxmissing": 10}, 10)):
                with self.subTest(nb_missing=nb_missing, maximum=maximum):
                    expected = list(range(60)) if nb_missing <= maximum else detected
                    self.assertEqual(expected, self.find_person(inputs, options))
        with self.assertRaises(NegativeValueError):
            sppasFaceIdentifier().set_max_missing_images(-1)

    # -----------------------------------------------------------------------

    def test_missing_images_between_two_buffers(self):
        """The holes are filled in even if they are at the end of a part of the video."""
        inputs = self.write_inputs(60, left=list(range(18)) + list(range(22, 60)))
        with patch.object(sppasVideoReaderBuffer, "MAX_MEMORY_SIZE", 20 * 640 * 360 * 3):
            self.assertEqual(list(range(60)), self.find_person(inputs, {}))

    # -----------------------------------------------------------------------

    def test_person_at_another_place(self):
        """A hole is filled in only between two similar detections."""
        inputs = self.write_inputs(60, left=list(range(20)) + list(range(23, 60)))
        lines = list()
        for line in self.read("speaker-face.csv").splitlines():
            if int(line.split(";")[0]) > 20:
                line = line.replace("100;100;60;60", "300;100;60;60")
            lines.append(line)
        self.write("\n".join(lines) + "\n", "speaker-face.csv")
        for i, persons in enumerate(self.create_annotation({}).run(inputs)):
            if i in (20, 21, 22):
                self.assertEqual([self.RIGHT], [coords for _, coords in persons])

    # -----------------------------------------------------------------------

    def test_detection_after_a_missing_one(self):
        """A missing detection is added, and the next one is not deleted."""
        ann = self.create_annotation({})
        detected = list()
        identification = ann._sppasFaceIdentifier__pfv
        dissociate = identification._dissociate_rare_and_scattered

        def observe():
            video_buffer = identification._video_buffer
            for i in range(len(video_buffer)):
                if "id001" in video_buffer.get_ids(i):
                    detected.append(i)
            dissociate()

        with patch.object(identification, "_dissociate_rare_and_scattered", observe):
            ann.run(self.write_inputs(40, left=list(range(10)) + [11]), self.output)
        self.assertEqual(list(range(12)), detected)

    # -----------------------------------------------------------------------

    def test_colors_in_the_folder(self):
        """The square and the name of a person have the same color."""
        ann = self.create_annotation({"folder": True, "ident": False})
        writer = ann._sppasFaceIdentifier__video_writer
        colors = {"r": [0, 250], "g": [250, 0], "b": [0, 250]}
        with patch.object(writer._img_writer, "_colors", colors):
            ann.run(self.write_inputs(200, left=range(50)), self.output)
        image = sppasImage(filename=self.path_of(os.path.join("result", "000150", "img_000199.jpg")))
        x, y, w, h = self.RIGHT
        for color in (image[y + 5, x + w - 5], image[y + h - 10, x]):
            for value, expected in zip(color.tolist(), (250, 0, 250)):
                self.assertAlmostEqual(expected, value, delta=40)

    # -----------------------------------------------------------------------

    def test_crop(self):
        """The cropped images are saved, with the option folder or not."""
        inputs = self.write_inputs(20)
        for folder in (False, True):
            with self.subTest(folder=folder):
                ann = self.create_annotation({"crop": True, "folder": folder, "tag": False, "ident": False})
                ann.run(inputs, self.output)
                for identifier in ("id001", "id002"):
                    cropped = os.listdir(self.path_of(os.path.join("result", identifier)))
                    self.assertEqual(20, len(cropped))

    # -----------------------------------------------------------------------

    def test_one_image(self):
        with self.assertRaises(EmptyOutputError):
            self.create_annotation({}).run(self.write_inputs(1), self.output)
        # One reference image is enough to identify a person
        self.create_annotation({"nbfrimg": 2}).run(self.write_inputs(1), self.output)
        self.assertEqual([{"id001": self.LEFT, "id002": self.RIGHT}], self.read_persons())

    # -----------------------------------------------------------------------

    def test_person_who_comes_back(self):
        """The coordinates are not smoothed with the ones of the previous place."""
        inputs = self.write_inputs(80, left=list(range(30)) + list(range(40, 80)))
        lines = list()
        for line in self.read("speaker-face.csv").splitlines():
            if int(line.split(";")[0]) > 40:
                line = line.replace("100;100;60;60", "300;100;60;60")
            lines.append(line)
        self.write("\n".join(lines) + "\n", "speaker-face.csv")

        identify = VideoCoordsIdentification._set_identity_by_similarity

        def identify_by_place(identification):
            """The person is the same one at both places."""
            identify(identification)
            video_buffer = identification._video_buffer
            for i in range(len(video_buffer)):
                for j, c in enumerate(video_buffer.get_coordinates(i)):
                    video_buffer.set_id(i, j, "id002" if c.x == self.RIGHT[0] else "id001")

        with patch.object(VideoCoordsIdentification, "_set_identity_by_similarity", identify_by_place):
            self.create_annotation({}).run(inputs, self.output)
        positions = [persons["id001"][0] if "id001" in persons else None for persons in self.read_persons()]
        self.assertEqual([100] * 30 + [None] * 10 + [300] * 40, positions)

    # -----------------------------------------------------------------------

    def test_extension_in_upper_case(self):
        inputs = self.write_inputs(20)
        for name in ("speaker.MP4", "speaker.Mp4"):
            with self.subTest(name=name):
                os.rename(inputs[0], self.path_of(name))
                inputs[0] = self.path_of(name)
                self.assertEqual(6, len(self.create_annotation({}).run(inputs, self.output)))

    # -----------------------------------------------------------------------

    def test_nobody(self):
        """No file is created, and the user is informed."""
        ann = self.create_annotation({"folder": True})
        # There is nobody, or one person but in not enough images
        for nb_images, right in ((30, []), (5, None)):
            with self.subTest(nb_images=nb_images):
                inputs = self.write_inputs(nb_images, left=[], right=right)
                before = sorted(os.listdir(self.path_of("")))
                with patch.object(ann.logfile, "print_message") as printed:
                    with self.assertRaises(EmptyOutputError):
                        ann.run(inputs, self.output)
                self.assertEqual(info(1332, "annotations"), printed.call_args[0][0])
                self.assertEqual(before, sorted(os.listdir(self.path_of(""))))
                self.assertEqual([[]] * nb_images, ann.run(inputs))
        # The next video is annotated
        self.assertEqual(6, len(ann.run(self.write_inputs(20), self.output)))

    # -----------------------------------------------------------------------

    def test_shift(self):
        """The portrait is shifted by a percentage of its width, until the border of the image."""
        ann = self.create_annotation({})
        identification = ann._sppasFaceIdentifier__pfv
        image = sppasImage(input_array=numpy.zeros((360, 640, 3), numpy.uint8))

        def portrait(x, shift):
            """Return the position and the size of the portrait of a face at x."""
            ann.set_ident_export_shift(shift)
            face = sppasCoords(x, 100, self.SIZE, self.SIZE)
            coords = identification._VideoCoordsIdentification__coords_to_portrait([face], image)[0]
            return coords.x, coords.y, coords.w, coords.h

        # The shift does not depend on the position of the face
        for x in (150, 250, 350):
            left, y, w, h = portrait(x, 0)
            self.assertEqual((left + w // 10, y, w, h), portrait(x, 10))
            self.assertEqual((left - w // 10, y, w, h), portrait(x, -10))

        # The portrait is entirely in the image
        left, y, w, h = portrait(500, 0)
        self.assertEqual((640 - w, y, w, h), portrait(500, 50))
        left, y, w, h = portrait(50, 0)
        self.assertEqual((0, y, w, h), portrait(50, -50))

    # -----------------------------------------------------------------------

    def test_shift_of_the_exported_persons(self):
        """The persons at the left and at the right of the image are exported."""
        inputs = self.write_inputs(20)
        for shift in (-90, -20, 20, 90):
            with self.subTest(shift=shift):
                self.create_annotation({"shift": shift}).run(inputs, self.output)
                self.assertEqual([{"id001": self.LEFT, "id002": self.RIGHT}] * 20, self.read_persons())
                for identifier in ("id001", "id002"):
                    self.assertEqual(20, len(self.read_persons("result-ident" + identifier + ".xra")))
