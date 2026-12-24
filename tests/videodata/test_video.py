"""
:filename: tests.videodata.test_video.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the reader and of the writer of videos.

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
import struct
import tempfile
import unittest
from unittest import mock

import numpy as np

from sppas.core.coreutils import IntervalRangeException
from sppas.core.coreutils import NegativeValueError
from sppas.core.coreutils import RangeBoundsException
from sppas.src.imgdata import sppasImage

from sppas.src.videodata import sppasVideoReader
from sppas.src.videodata import sppasVideoWriter
from sppas.src.videodata.videodataexc import VideoLockError
from sppas.src.videodata.videodataexc import VideoOpenError
from sppas.src.videodata.videodataexc import VideoWriteError

# ---------------------------------------------------------------------------

MANUAL_CHECK_OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "manual-check-out")

# ---------------------------------------------------------------------------


def setUpModule():
    if os.path.exists(MANUAL_CHECK_OUT) is False:
        os.mkdir(MANUAL_CHECK_OUT)



# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


def create_frame(idx=0, width=160, height=90):
    """Return an image with a blue band at top and its index at bottom.

    The index is written in binary: black and white rectangles from left to
    right, which are still readable when the video is compressed.

    """
    img = sppasImage(0).blank_image(width, height)
    img[:height // 3, :] = (255, 0, 0)
    for bit in range(8):
        if (idx >> bit) & 1 == 1:
            img[height // 2:, (bit * width) // 8:((bit + 1) * width) // 8] = 255
    return img

# ---------------------------------------------------------------------------


def create_video(filename, nb=50, width=160, height=90, fps=25.):
    """Write a video with the given number of images."""
    writer = sppasVideoWriter()
    writer.set_size(width, height)
    writer.set_fps(fps)
    writer.open(filename)
    for i in range(nb):
        writer.write(create_frame(i, width, height))
    writer.close()

# ---------------------------------------------------------------------------


def frame_index(image):
    """Return the index of an image of a video written by create_video()."""
    h, w = image.shape[:2]
    idx = 0
    for bit in range(8):
        if int(image[(3 * h) // 4, ((2 * bit + 1) * w) // 16, 1]) > 127:
            idx += 1 << bit
    return idx

# ---------------------------------------------------------------------------


def use_trash(test, folder):
    """Replace the trash of SPPAS by a folder during a test."""
    patched = mock.patch("sppas.core.coreutils.trash.paths", mock.Mock(trash=folder))
    patched.start()
    test.addCleanup(patched.stop)

# ---------------------------------------------------------------------------


def set_orientation(filename, matrix):
    """Write the orientation of the images into the metadata of an MP4 file."""
    with open(filename, "rb") as fp:
        content = bytearray(fp.read())
    # the matrix is 40 bytes after the name of the "track header" atom
    pos = content.index(b"tkhd") + 4 + 40
    a, b, c, d = [value * 0x10000 for value in matrix]
    content[pos:pos + 36] = struct.pack(">9i", a, b, 0, c, d, 0, 0, 0, 0x40000000)
    with open(filename, "wb") as fp:
        fp.write(content)

# ---------------------------------------------------------------------------


class TestVideoReader(unittest.TestCase):

    VIDEO = os.path.join(DATA, "video_sample.mp4")

    # -----------------------------------------------------------------------

    def test_init(self):
        bv = sppasVideoReader()
        self.assertFalse(bv.is_opened())
        self.assertEqual(0., bv.get_framerate())
        self.assertEqual(0, bv.tell())

    # -----------------------------------------------------------------------

    def test_open(self):
        bv = sppasVideoReader()

        # invalid file
        with self.assertRaises(Exception):
            bv.open("toto.xxx")
        self.assertFalse(bv.is_opened())

        # correct video file
        self.assertTrue(os.path.exists(TestVideoReader.VIDEO))
        bv.open(TestVideoReader.VIDEO)
        self.assertTrue(bv.is_opened())
        self.assertEqual(25., bv.get_framerate())
        self.assertEqual(0, bv.tell())
        self.assertEqual(960, bv.get_width())
        self.assertEqual(540, bv.get_height())
        self.assertEqual(1181, bv.get_nframes())
        self.assertEqual(47.240, bv.get_duration())

        # can't re-open a file: video stream was not released
        with self.assertRaises(Exception):
            bv.open(TestVideoReader.VIDEO)

        # invalid file
        with self.assertRaises(Exception):
            bv.open("toto.xxx")

        # The correct video is still open
        self.assertTrue(bv.is_opened())

    # -----------------------------------------------------------------------

    def test_seek_tell(self):
        bv = sppasVideoReader()
        bv.open(TestVideoReader.VIDEO)

        # use the cv2 seek solution
        bv.seek(200)
        self.assertEqual(200, bv.tell())

        # grab frames
        bv.seek(215)
        self.assertEqual(215, bv.tell())
        bv.seek(230)
        self.assertEqual(230, bv.tell())
        bv.seek(240)
        self.assertEqual(240, bv.tell())
        bv.read_frame()
        self.assertEqual(241, bv.tell())

        # use the cv2 seek solution
        bv.seek(300)
        self.assertEqual(300, bv.tell())
        bv.read_frame()
        self.assertEqual(301, bv.tell())

    # -----------------------------------------------------------------------

    def test_read(self):
        bv = sppasVideoReader()
        # No video opened. Nothing to be read...
        frame = bv.read()
        self.assertIsNone(frame)

        # Open the video
        bv.open(TestVideoReader.VIDEO)
        self.assertTrue(bv.is_opened())

        # Read one frame from the current position
        frame = bv.read_frame()
        self.assertIsNotNone(frame)
        self.assertEqual(1, bv.tell())
        self.assertTrue(isinstance(frame, np.ndarray))

        # Read 10 frames from the current position
        frames = bv.read(from_pos=-1, to_pos=bv.tell()+10)
        self.assertEqual(11, bv.tell())
        self.assertEqual(10, len(frames))
        for frame in frames:
            self.assertTrue(isinstance(frame, np.ndarray))

        # Read the: 10 last frames of the video
        c = bv.get_nframes()
        frames = bv.read(from_pos=c-10, to_pos=-1)
        self.assertIsNotNone(frames)
        self.assertEqual(10, len(frames))
        self.assertEqual(c, bv.tell())

        # we reached the end. Try to read again...
        frame = bv.read()
        self.assertIsNone(frame)

        # Try to read after seek
        bv.seek(bv.get_nframes()-5)
        x = 0
        while bv.read() is not None:
            x += 1
        self.assertEqual(5, x)

    # -----------------------------------------------------------------------

    def test_read_gray(self):
        # The first frame, as it is in the video
        bv = sppasVideoReader()
        bv.open(TestVideoReader.VIDEO)
        frame = bv.read_frame(process_image=False)
        bv.close()

        # The same frame, with the gray option
        bv = sppasVideoReader()
        bv.open(TestVideoReader.VIDEO)
        bv.set_gray(True)
        gray = bv.read_frame()
        bv.close()

        # The three channels are the luminance of the frame
        luminance = np.average(frame[:, :, 0:3], weights=[0.114, 0.587, 0.2989], axis=2).astype(np.uint8)
        self.assertEqual(frame.shape, gray.shape)
        self.assertTrue(np.array_equal(gray[:, :, 0], luminance))
        self.assertTrue(np.array_equal(gray[:, :, 1], luminance))
        self.assertTrue(np.array_equal(gray[:, :, 2], luminance))

# ---------------------------------------------------------------------------


class TestVideoWriter(unittest.TestCase):

    VIDEO = os.path.join(MANUAL_CHECK_OUT, "video_test.mp4")

    # -----------------------------------------------------------------------

    def test_init(self):
        vw = sppasVideoWriter()

    # -----------------------------------------------------------------------

    def test_open(self):
        if os.path.exists(TestVideoWriter.VIDEO):
            os.remove(TestVideoWriter.VIDEO)
        bv = sppasVideoWriter()

        # invalid file
        with self.assertRaises(Exception):
            bv.open("toto.xxx")
        self.assertFalse(bv.is_opened())

        # correct video file
        self.assertFalse(os.path.exists(TestVideoWriter.VIDEO))
        bv.open(TestVideoWriter.VIDEO)
        self.assertTrue(bv.is_opened())
        self.assertTrue(os.path.exists(TestVideoWriter.VIDEO))

        self.assertEqual(25., bv.get_framerate())
        self.assertEqual(704, bv.get_width())
        self.assertEqual(528, bv.get_height())
        self.assertEqual(0, bv.get_nframes())
        self.assertEqual(0., bv.get_duration())

        # can't re-open a file: video stream was not released
        with self.assertRaises(Exception):
            bv.open(TestVideoWriter.VIDEO)

        # invalid file
        with self.assertRaises(Exception):
            bv.open("toto.xxx")

        # The correct video is still open
        self.assertTrue(bv.is_opened())

        bv.close()
        os.remove(TestVideoWriter.VIDEO)

    # -----------------------------------------------------------------------

    def test_getters(self):
        bv = sppasVideoWriter()
        extensions = bv.get_extensions()
        self.assertTrue(".mp4" in extensions)
        self.assertTrue(".avi" in extensions)

        self.assertEqual("mpv4", bv.get_fourcc(".mp4"))
        self.assertEqual("mpv4", bv.get_fourcc("MP4"))

        self.assertEqual(".mp4", bv.get_ext("mpv4"))

    # -----------------------------------------------------------------------

    def test_resolution(self):
        bv = sppasVideoWriter()
        w, h = bv.get_size()
        self.assertEqual(704, w)
        self.assertEqual(528, h)
        self.assertEqual(25., bv.get_framerate())

        bv.set_resolution("HD")
        w, h = bv.get_size()
        self.assertEqual(1920, w)
        self.assertEqual(1080, h)

        with self.assertRaises(Exception):
            bv.set_resolution("toto")

    # -----------------------------------------------------------------------

    def test_aspect(self):
        bv = sppasVideoWriter()
        self.assertEqual(2, bv.get_aspect())
        self.assertEqual(2, bv.get_aspect(True))
        self.assertEqual("extend", bv.get_aspect(False))

        bv.set_aspect(3)
        self.assertEqual(3, bv.get_aspect())
        self.assertEqual(3, bv.get_aspect(True))
        self.assertEqual("zoom", bv.get_aspect(False))

        bv.set_aspect("center")
        self.assertEqual(0, bv.get_aspect())
        self.assertEqual(0, bv.get_aspect(True))
        self.assertEqual("center", bv.get_aspect(False))

        with self.assertRaises(KeyError):
            bv.set_aspect("toto")
        with self.assertRaises(KeyError):
            bv.set_aspect(-1)

    # -----------------------------------------------------------------------

    def test_write(self):
        if os.path.exists(TestVideoWriter.VIDEO):
            os.remove(TestVideoWriter.VIDEO)
        bv = sppasVideoWriter()
        img = sppasImage().blank_image(1920, 1080)

        with self.assertRaises(Exception):
            bv.write(img)

        bv.open(TestVideoWriter.VIDEO)
        for i in range(10):
            bv.write(img)
        bv.close()

        self.assertTrue(os.path.exists(TestVideoWriter.VIDEO))
        os.remove(TestVideoWriter.VIDEO)

        # How to really test it??? the aspect of images; etc

# ---------------------------------------------------------------------------


class TestReaderOptions(unittest.TestCase):
    """The images are the ones of the video, with the options applied."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.video = os.path.join(self.temp, "video.mp4")
        create_video(self.video)
        self.reader = sppasVideoReader()

    # -----------------------------------------------------------------------

    def tearDown(self):
        self.reader.close()
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def blue_side(self, image):
        """Return the side of the image which is blue."""
        h, w = image.shape[:2]
        sides = {"top": image[4, w // 2], "bottom": image[h - 5, w // 2],
                 "left": image[h // 2, 4], "right": image[h // 2, w - 5]}
        return [side for side in sides if int(sides[side][0]) > 200 and int(sides[side][1]) < 100]

    # -----------------------------------------------------------------------

    def test_no_video(self):
        self.assertEqual((0, 0), self.reader.get_size())
        self.assertEqual(0, self.reader.get_width())
        self.assertEqual(0, self.reader.get_height())
        self.assertEqual(0, self.reader.get_nframes())
        self.assertEqual(0., self.reader.get_duration())
        self.assertEqual(0., self.reader.get_framerate())
        self.assertEqual(0, self.reader.tell())
        self.assertEqual(-1, self.reader.check_frame(12))
        self.assertIsNone(self.reader.read_frame())
        with self.assertRaises(IOError):
            self.reader.seek(3)
        with self.assertRaises(VideoOpenError):
            self.reader.open(os.path.join(self.temp, "missing.mp4"))

    # -----------------------------------------------------------------------

    def test_getters(self):
        self.reader.open(self.video)
        self.assertEqual((160, 90), self.reader.get_size())
        self.assertEqual(160, self.reader.get_width())
        self.assertEqual(90, self.reader.get_height())
        self.assertEqual(0, self.reader.tell())
        self.assertEqual(50, self.reader.get_nframes())
        self.assertEqual(2., self.reader.get_duration())
        with self.assertRaises(VideoLockError):
            self.reader.open(self.video)
        self.reader.close()
        self.assertFalse(self.reader.is_opened())
        self.assertEqual((0, 0), self.reader.get_size())

    # -----------------------------------------------------------------------

    def test_orientation(self):
        """The orientation of the metadata is applied once, whatever process_image."""
        self.reader.open(self.video)
        self.assertEqual(["top"], self.blue_side(self.reader.read_frame()))
        self.reader.close()

        for matrix, side, size in (((0, 1, -1, 0), "right", (90, 160)),
                                   ((-1, 0, 0, -1), "bottom", (160, 90)),
                                   ((0, -1, 1, 0), "left", (90, 160))):
            set_orientation(self.video, matrix)
            self.reader.open(self.video)
            self.assertEqual(size, self.reader.get_size())
            for process_image in (True, False):
                image = self.reader.read_frame(process_image)
                self.assertEqual([side], self.blue_side(image))
                self.assertEqual(size, image.size())
            self.reader.close()

    # -----------------------------------------------------------------------

    def test_rotate(self):
        self.reader.open(self.video)
        self.assertEqual(0., self.reader.get_rotate())
        self.reader.set_rotate(180)
        self.assertEqual(180., self.reader.get_rotate())
        self.assertEqual(["bottom"], self.blue_side(self.reader.read_frame()))
        # the option is not applied
        self.assertEqual(["top"], self.blue_side(self.reader.read_frame(process_image=False)))
        for angle in (360, -360):
            self.reader.set_rotate(angle)
            self.assertEqual(0, self.reader.get_rotate())
        for angle in (361, -361):
            with self.assertRaises(IntervalRangeException):
                self.reader.set_rotate(angle)

    # -----------------------------------------------------------------------

    def test_colors(self):
        self.assertFalse(self.reader.get_rgb())
        self.assertFalse(self.reader.get_gray())
        self.assertFalse(self.reader.get_alpha())
        self.reader.open(self.video)
        bgr = self.reader.read_frame()[4, 80].tolist()
        self.assertGreater(bgr[0], 240)
        self.assertLess(bgr[2], 15)

        self.reader.set_rgb(True)
        self.assertTrue(self.reader.get_rgb())
        self.reader.seek(0)
        self.assertEqual(bgr[::-1], self.reader.read_frame()[4, 80].tolist())

        self.reader.set_alpha(True)
        self.assertTrue(self.reader.get_alpha())
        self.reader.seek(0)
        self.assertEqual(bgr[::-1] + [255], self.reader.read_frame()[4, 80].tolist())

        # gray has priority over rgb
        self.reader.set_gray(True)
        self.assertTrue(self.reader.get_gray())
        self.reader.seek(0)
        gray = self.reader.read_frame()[4, 80].tolist()
        self.assertEqual([gray[0], gray[0], gray[0], 255], gray)

        # the gray value depends on the color
        self.reader.set_alpha(False)
        for color, expected in (((200, 0, 0), 22), ((0, 200, 0), 117), ((0, 0, 200), 59)):
            image = np.zeros((2, 2, 3), dtype=np.uint8)
            image[:, :] = color
            self.assertEqual([expected] * 3, self.reader._preprocess_image_options(image)[0, 0].tolist())

    # -----------------------------------------------------------------------

    def test_colors_with_alpha(self):
        """An image with a transparency channel, like some video formats have."""
        image = np.zeros((2, 2, 4), dtype=np.uint8)
        image[:, :] = (10, 20, 30, 40)
        self.assertEqual([10, 20, 30], self.reader._preprocess_image_options(image)[0, 0].tolist())
        self.reader.set_rgb(True)
        self.assertEqual([30, 20, 10], self.reader._preprocess_image_options(image)[0, 0].tolist())
        self.reader.set_alpha(True)
        self.assertEqual([30, 20, 10, 40], self.reader._preprocess_image_options(image)[0, 0].tolist())

    # -----------------------------------------------------------------------

    def test_read_sequence(self):
        self.reader.open(self.video)
        images = self.reader.read(from_pos=10, to_pos=15)
        self.assertEqual([10, 11, 12, 13, 14], [frame_index(img) for img in images])
        # from the current position
        images = self.reader.read(to_pos=17)
        self.assertEqual([15, 16], [frame_index(img) for img in images])
        # until the end
        images = self.reader.read(from_pos=47)
        self.assertEqual([47, 48, 49], [frame_index(img) for img in images])
        # without the options
        self.reader.set_rgb(True)
        images = self.reader.read(from_pos=0, to_pos=2, process_image=False)
        self.assertGreater(int(images[0][4, 80, 0]), 240)
        self.reader.seek(0)
        self.assertGreater(int(self.reader.read(process_image=False)[4, 80, 0]), 240)
        self.reader.set_rgb(False)
        # one image is not in a list
        self.assertEqual(20, frame_index(self.reader.read(from_pos=20, to_pos=21)))
        self.assertEqual(21, frame_index(self.reader.read()))
        # nothing to read
        for from_pos, to_pos in ((5, 5), (6, 5)):
            with self.assertRaises(RangeBoundsException):
                self.reader.read(from_pos, to_pos)

    # -----------------------------------------------------------------------

    def test_seek(self):
        self.reader.open(self.video)
        for position in (3, 23, 45, 44, 0, 21, 21):
            self.assertTrue(self.reader.seek(position))
            self.assertEqual(position, self.reader.tell())
            self.assertEqual(position, frame_index(self.reader.read_frame()))
            self.assertEqual(position + 1, self.reader.tell())
        # the end of the video
        self.assertTrue(self.reader.seek(50))
        self.assertIsNone(self.reader.read_frame())
        with self.assertRaises(NegativeValueError):
            self.reader.seek(-1)
        with self.assertRaises(IntervalRangeException):
            self.reader.seek(51)

# ---------------------------------------------------------------------------


class TestWriterImages(unittest.TestCase):
    """The video contains the images which are written."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.video = os.path.join(self.temp, "video.mp4")
        self.writer = sppasVideoWriter()

    # -----------------------------------------------------------------------

    def tearDown(self):
        self.writer.close()
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def write_read(self, image, aspect="extend"):
        """Write an image 3 times in a video, and return the 1st one of this video."""
        self.writer.set_size(160, 90)
        self.writer.set_aspect(aspect)
        self.writer.open(self.video)
        for i in range(3):
            self.writer.write(image)
        self.writer.close()
        reader = sppasVideoReader()
        reader.open(self.video)
        self.assertEqual(3, reader.get_nframes())
        self.assertEqual((160, 90), reader.get_size())
        frame = reader.read_frame()
        reader.close()
        return frame

    # -----------------------------------------------------------------------

    def assertColor(self, expected, pixel):
        """Compare colors: the compression of a video changes them a little."""
        self.assertTrue(np.allclose(expected, pixel, atol=12), "{} {}".format(expected, pixel))

    # -----------------------------------------------------------------------

    def test_default(self):
        """By default, the resolution is SD."""
        self.assertEqual((704, 528), self.writer.get_size())
        self.assertEqual(25., self.writer.get_fps())
        self.assertEqual("extend", self.writer.get_aspect(as_int=False))
        self.assertFalse(self.writer.is_opened())
        self.assertEqual(0, self.writer.get_nframes())
        self.assertEqual(0., self.writer.get_duration())

    # -----------------------------------------------------------------------

    def test_nframes_duration(self):
        self.writer.set_fps(10)
        self.writer.open(self.video)
        for i in range(5):
            self.assertEqual(i, self.writer.get_nframes())
            self.writer.write(create_frame(i))
        self.writer.write(None)
        self.assertEqual(6, self.writer.get_nframes())
        self.assertAlmostEqual(0.6, self.writer.get_duration())
        self.writer.close()
        self.assertEqual(0, self.writer.get_nframes())
        self.assertEqual(0., self.writer.get_duration())

    # -----------------------------------------------------------------------

    def test_extensions(self):
        for ext in sppasVideoWriter.get_extensions():
            filename = os.path.join(self.temp, "test" + ext)
            create_video(filename, nb=12, fps=10.)
            reader = sppasVideoReader()
            reader.open(filename)
            self.assertEqual(12, reader.get_nframes())
            self.assertEqual(10., reader.get_framerate())
            self.assertEqual((160, 90), reader.get_size())
            reader.close()
            self.assertEqual(sppasVideoWriter.FOURCC[ext], sppasVideoWriter.get_fourcc(ext.upper()))
            self.assertEqual(sppasVideoWriter.FOURCC[ext], sppasVideoWriter.get_fourcc(ext[1:].upper()))
        self.assertEqual("", sppasVideoWriter.get_fourcc(".wav"))
        self.assertEqual("", sppasVideoWriter.get_ext("toto"))
        self.assertEqual(".avi", sppasVideoWriter.get_ext(["M", "J", "P", "G"]))
        self.assertEqual(".avi", sppasVideoWriter.get_ext("M J P G"))

    # -----------------------------------------------------------------------

    def test_colors(self):
        image = sppasImage(0).blank_image(160, 90)
        image[:, :] = (200, 100, 50)
        self.assertColor([200, 100, 50], self.write_read(image)[45, 80])
        # with a transparency channel
        self.assertColor([200, 100, 50], self.write_read(image.ialpha(255))[45, 80])
        self.assertColor([200, 100, 50], self.write_read(image.ialpha(10))[45, 80])
        # no image: a black one
        self.assertColor([0, 0, 0], self.write_read(None)[45, 80])

    # -----------------------------------------------------------------------

    def test_aspects(self):
        # a square image in a video which is not
        image = sppasImage(0).blank_image(60, 60)
        image[:, :] = (200, 100, 50)
        # center: black all around
        frame = self.write_read(image, "center")
        self.assertColor([200, 100, 50], frame[45, 80])
        self.assertColor([0, 0, 0], frame[5, 80])
        self.assertColor([0, 0, 0], frame[45, 30])
        # extend: black at left and at right
        frame = self.write_read(image, "extend")
        self.assertColor([200, 100, 50], frame[5, 80])
        self.assertColor([0, 0, 0], frame[45, 10])
        # stretch, zoom: no black
        for aspect in ("stretch", "zoom"):
            frame = self.write_read(image, aspect)
            for x, y in ((5, 5), (155, 5), (5, 85), (155, 85)):
                self.assertColor([200, 100, 50], frame[y, x])

    # -----------------------------------------------------------------------

    def test_unknown_aspect(self):
        for index, name in enumerate(("center", "stretch", "extend", "zoom")):
            for aspect in (index, name):
                self.writer.set_aspect(aspect)
                self.assertEqual(index, self.writer.get_aspect())
                self.assertEqual(name, self.writer.get_aspect(as_int=False))
        with self.assertRaises(KeyError) as context:
            self.writer.set_aspect("toto")
        self.assertIn("toto", str(context.exception))

    # -----------------------------------------------------------------------

    def test_sizes(self):
        for name in sppasVideoWriter.RESOLUTIONS:
            w, h, fps = sppasVideoWriter.RESOLUTIONS[name]
            self.writer.set_resolution(name.lower())
            self.assertEqual((w, h), self.writer.get_size())
            self.assertEqual(fps, self.writer.get_fps())
            # all the resolutions are accepted sizes
            self.writer.set_size(w, h)
        for w, h in ((0, 0), (12000, 5000)):
            self.writer.set_size(w, h)
            self.assertEqual(w, self.writer.get_width())
            self.assertEqual(h, self.writer.get_height())
        for w, h in ((-1, 10), (10, -1), (12001, 10), (10, 5001)):
            with self.assertRaises(IntervalRangeException):
                self.writer.set_size(w, h)

    # -----------------------------------------------------------------------

    def test_fps(self):
        self.writer.set_fps("12.5")
        self.assertEqual(12.5, self.writer.get_fps())
        for value in (0, 0.5, 1000):
            self.writer.set_fps(value)
            self.assertEqual(value, self.writer.get_fps())
        with self.assertRaises(NegativeValueError):
            self.writer.set_fps(-1)
        with self.assertRaises(IntervalRangeException):
            self.writer.set_fps(1001)

    # -----------------------------------------------------------------------

    def test_locked(self):
        self.writer.open(self.video)
        for method, args in ((self.writer.open, [self.video]), (self.writer.set_fps, [10]),
                             (self.writer.set_size, [10, 10]), (self.writer.set_resolution, ["HD"])):
            with self.assertRaises(VideoLockError):
                method(*args)

    # -----------------------------------------------------------------------

    def test_not_written(self):
        with self.assertRaises(VideoWriteError):
            self.writer.open(os.path.join(self.temp, "missing", "video.mp4"))
        self.assertFalse(self.writer.is_opened())
