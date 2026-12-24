"""
:filename: tests.videodata.test_videobuffer.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the buffer of images of a video and of its writer.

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

import numpy as np

from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import NegativeValueError
from sppas.core.coreutils import sppasExtensionWriteError
from sppas.src.imgdata import sppasImage
from sppas.src.videodata import sppasVideoReader
from sppas.src.videodata.videobuffer import sppasVideoReaderBuffer
from sppas.src.videodata.videobuffer import sppasBufferVideoWriter
from sppas.src.videodata.videodataexc import VideoWriteError

from tests.videodata.test_video import create_frame
from tests.videodata.test_video import create_video
from tests.videodata.test_video import frame_index
from tests.videodata.test_video import use_trash

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestVideoReaderBuffer(unittest.TestCase):

    VIDEO = os.path.join(DATA, "video_sample.mp4")

    # -----------------------------------------------------------------------

    def test_init_no_video(self):
        """Test several ways to instantiate a video buffer without video."""
        bv = sppasVideoReaderBuffer()
        self.assertEqual(bv.get_buffer_size(), 172)
        self.assertEqual(bv.get_buffer_overlap(), sppasVideoReaderBuffer.DEFAULT_BUFFER_OVERLAP)
        self.assertFalse(bv.is_opened())
        self.assertEqual(0., bv.get_framerate())
        self.assertEqual(0, bv.tell())

        bv = sppasVideoReaderBuffer(size=12)
        self.assertEqual(bv.get_buffer_size(), 12)
        self.assertEqual(bv.get_buffer_overlap(), sppasVideoReaderBuffer.DEFAULT_BUFFER_OVERLAP)
        self.assertFalse(bv.is_opened())

        bv = sppasVideoReaderBuffer(overlap=2)
        self.assertEqual(bv.get_buffer_overlap(), 2)
        self.assertFalse(bv.is_opened())

        bv = sppasVideoReaderBuffer(size=10, overlap=2)
        self.assertEqual(bv.get_buffer_size(), 10)
        self.assertEqual(bv.get_buffer_overlap(), 2)
        self.assertFalse(bv.is_opened())
        self.assertEqual((-1, -1), bv.get_buffer_range())

        with self.assertRaises(ValueError):
            sppasVideoReaderBuffer(size=10, overlap=10)

        with self.assertRaises(ValueError):
            sppasVideoReaderBuffer(overlap=-1)

        with self.assertRaises(ValueError):
            sppasVideoReaderBuffer(overlap="xx")

        with self.assertRaises(ValueError):
            sppasVideoReaderBuffer(size="xx")

    # -----------------------------------------------------------------------

    def test_init_video(self):
        """Test several ways to instantiate a video buffer with a video."""
        self.assertTrue(os.path.exists(TestVideoReaderBuffer.VIDEO))
        bv = sppasVideoReaderBuffer(TestVideoReaderBuffer.VIDEO)
        self.assertTrue(bv.is_opened())
        self.assertEqual(0, len(bv))
        self.assertEqual(25., bv.get_framerate())
        self.assertEqual(0, bv.tell())
        self.assertEqual(1181, bv.get_nframes())
        self.assertEqual((-1, -1), bv.get_buffer_range())
        self.assertEqual(960, bv.get_width())
        self.assertEqual(540, bv.get_height())

    # -----------------------------------------------------------------------

    def test_constant(self):
        self.assertEqual(100, sppasVideoReaderBuffer.DEFAULT_BUFFER_SIZE)
        self.assertEqual(0, sppasVideoReaderBuffer.DEFAULT_BUFFER_OVERLAP)

    # -----------------------------------------------------------------------

    def test_subclassing(self):

        class subclassVideoBuffer(sppasVideoReaderBuffer):
            def __init__(self, video=None,
                         size=sppasVideoReaderBuffer.DEFAULT_BUFFER_SIZE):
                super(subclassVideoBuffer, self).__init__(video, size, overlap=0)

        bv = subclassVideoBuffer()
        self.assertEqual(bv.get_buffer_size(), sppasVideoReaderBuffer.DEFAULT_BUFFER_SIZE)
        self.assertEqual(bv.get_buffer_overlap(), sppasVideoReaderBuffer.DEFAULT_BUFFER_OVERLAP)
        self.assertFalse(bv.is_opened())
        self.assertEqual(0., bv.get_framerate())
        self.assertEqual(0, bv.tell())
        bv.close()

    # -----------------------------------------------------------------------

    def test_buffer_size(self):
        bv = sppasVideoReaderBuffer(TestVideoReaderBuffer.VIDEO, size=sppasVideoReaderBuffer.DEFAULT_BUFFER_SIZE)
        self.assertEqual(bv.get_buffer_size(), sppasVideoReaderBuffer.DEFAULT_BUFFER_SIZE)

        bv = sppasVideoReaderBuffer(TestVideoReaderBuffer.VIDEO, size=-1)
        self.assertEqual(bv.get_buffer_size(), 690)

        bv.set_buffer_size(1000)
        self.assertEqual(1000, bv.get_buffer_size())

        # I don't check a max size anymore.
        # with self.assertRaises(ValueError):
        #    bv.set_buffer_size(100000)

        with self.assertRaises(ValueError):
            bv.set_buffer_size("a")

        bv.set_buffer_overlap(100)
        with self.assertRaises(ValueError):
            bv.set_buffer_size(99)

        bv.close()

    # -----------------------------------------------------------------------

    def test_buffer_overlap(self):
        bv = sppasVideoReaderBuffer(TestVideoReaderBuffer.VIDEO)
        self.assertEqual(bv.get_buffer_overlap(), sppasVideoReaderBuffer.DEFAULT_BUFFER_OVERLAP)

        bv.set_buffer_overlap(100)
        self.assertEqual(100, bv.get_buffer_overlap())

        with self.assertRaises(ValueError):
            bv.set_buffer_overlap("a")

        with self.assertRaises(ValueError):
            bv.set_buffer_overlap(bv.get_buffer_size())

        bv.close()

    # -----------------------------------------------------------------------

    def test_next(self):
        bv = sppasVideoReaderBuffer()

        # no video. so no next buffer to fill in.
        bv.next()
        self.assertEqual(0, len(bv))
        self.assertEqual((-1, -1), bv.get_buffer_range())

        # with a video file
        bv = sppasVideoReaderBuffer(TestVideoReaderBuffer.VIDEO, size=50, overlap=5)

        # Fill in the first buffer of images
        res = bv.next()
        self.assertEqual(50, bv.tell())
        self.assertEqual(50, len(bv))
        self.assertEqual((0, 49), bv.get_buffer_range())
        self.assertTrue(res)  # we did not reached the end of the video
        copied = list()
        for image in bv:
            self.assertIsInstance(image, np.ndarray)
            copied.append(image.copy())

        # Fill in the second buffer of images. Test the overlapped images.
        bv.next()
        self.assertEqual(95, bv.tell())
        self.assertEqual((45, 94), bv.get_buffer_range())
        self.assertEqual(50, len(bv))
        for i in range(5):
            self.assertTrue(np.array_equal(copied[45+i], bv[i]))

        # Last buffer is not full
        self.assertEqual(1181, bv.get_nframes())
        bv.seek_buffer(bv.get_nframes()-15)
        self.assertEqual(95, bv.tell())
        self.assertEqual(bv.get_nframes()-15, bv.tell_buffer())
        res = bv.next()
        # we reached the end of the video
        self.assertFalse(res)  # no next buffer can be read
        self.assertEqual(1181, bv.tell())
        self.assertEqual(15, len(bv))
        self.assertEqual((bv.get_nframes()-15, bv.get_nframes()-1), bv.get_buffer_range())

        bv.close()

    # -----------------------------------------------------------------------

    def test_next_loop(self):
        # Loop through all the buffers
        bv = sppasVideoReaderBuffer(TestVideoReaderBuffer.VIDEO, size=50, overlap=0)

        read_next = 1
        while bv.next() is True:
            self.assertEqual(50*read_next, bv.tell())
            self.assertEqual(50*read_next, bv.tell_buffer())
            read_next += 1

        self.assertEqual(24, read_next)
        self.assertEqual(1181, bv.tell())
        bv.close()

    # -----------------------------------------------------------------------

    def test_eval_max_buffer_size(self):
        bv = sppasVideoReaderBuffer(None, size=-1, overlap=0)
        self.assertEqual(172, bv.get_buffer_size())
        bv.close()

        bv = sppasVideoReaderBuffer(TestVideoReaderBuffer.VIDEO, size=-1, overlap=0)
        self.assertEqual(690, bv.get_buffer_size())
        bv.close()


# ---------------------------------------------------------------------------


class TestVideoWriterBuffer(unittest.TestCase):

    VIDEO = os.path.join(DATA, "video_sample.mp4")

    def setUp(self):
        if os.path.exists("test.mp4"):
            os.remove("test.mp4")
        if os.path.exists("test-pattern.mp4"):
            os.remove("test-pattern.mp4")

    # -----------------------------------------------------------------------

    def tearDown(self):
        if os.path.exists("test.mp4"):
            os.remove("test.mp4")
        if os.path.exists("test-pattern.mp4"):
            os.remove("test-pattern.mp4")

    # -----------------------------------------------------------------------

    def test_init_and_set(self):
        bvw = sppasBufferVideoWriter()
        self.assertFalse(bvw.get_video_output())
        self.assertFalse(bvw.get_folder_output())

        bvw.set_video_output(True)
        self.assertTrue(bvw.get_video_output())
        bvw.set_video_output(0)
        self.assertFalse(bvw.get_video_output())

        bvw.set_folder_output(True)
        self.assertTrue(bvw.get_folder_output())
        bvw.set_folder_output(0)
        self.assertFalse(bvw.get_folder_output())

        self.assertEqual(".mp4", bvw.get_video_extension())
        self.assertEqual(".jpg", bvw.get_image_extension())

    def test_write_nothing(self):
        bv = sppasVideoReaderBuffer(TestVideoWriterBuffer.VIDEO)
        bvw = sppasBufferVideoWriter()

        while bv.next() is True:
            bvw.write(bv, "test")
        self.assertFalse(os.path.exists("test.mp4"))
        bv.close()
        bvw.close()

    def test_write_video(self):
        bv = sppasVideoReaderBuffer(TestVideoWriterBuffer.VIDEO)
        bvw = sppasBufferVideoWriter()

        bvw.set_video_output(True)
        self.assertTrue(bvw.get_video_output())
        read_next = True
        while read_next is True:
            read_next = bv.next()
            bvw.write(bv, "test")
        self.assertTrue(os.path.exists("test.mp4"))
        self.assertGreater(os.path.getsize("test.mp4"), 0)
        bv.close()
        bvw.close()

    def test_write_images(self):
        bv = sppasVideoReaderBuffer(TestVideoWriterBuffer.VIDEO)
        bvw = sppasBufferVideoWriter()

        bvw.set_folder_output(True)
        self.assertTrue(bvw.get_folder_output())
        n = 0
        read_next = True
        while read_next is True:
            read_next = bv.next()
            bvw.write(bv, "test")
            n += 1
        self.assertTrue(os.path.exists("test"))
        self.assertTrue(os.path.isdir("test"))

        # Expected: 1181 images in test folder
        nb_buf = os.listdir("test")
        self.assertEqual(n, len(nb_buf))
        img = 0
        for folder in nb_buf:
            filenames = os.listdir(os.path.join("test", folder))
            img += len(filenames)
        self.assertEqual(1181, img)

        shutil.rmtree("test")
        bv.close()
        bvw.close()

# ---------------------------------------------------------------------------


class TestBufferImages(unittest.TestCase):
    """The buffer contains the expected images of the video."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.video = os.path.join(self.temp, "video.mp4")
        create_video(self.video, nb=50)

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def browse(self, bv):
        """Return the range and the indexes of the images of each buffer."""
        results = list()
        read_next = True
        while read_next is True:
            read_next = bv.next()
            results.append((bv.get_buffer_range(), [frame_index(img) for img in bv]))
        return results

    # -----------------------------------------------------------------------

    def test_next(self):
        bv = sppasVideoReaderBuffer(self.video, size=20)
        self.assertEqual([((0, 19), list(range(0, 20))),
                          ((20, 39), list(range(20, 40))),
                          ((40, 49), list(range(40, 50)))], self.browse(bv))
        # no more image
        self.assertFalse(bv.next())
        self.assertEqual(0, len(bv))
        self.assertEqual((40, 49), bv.get_buffer_range())
        # restart from another image
        bv.seek_buffer(35)
        self.assertEqual(35, bv.tell_buffer())
        self.assertEqual((-1, -1), bv.get_buffer_range())
        self.assertEqual(0, len(bv))
        self.assertEqual([((35, 49), list(range(35, 50)))], self.browse(bv))
        bv.close()
        self.assertEqual(0, len(bv))
        self.assertFalse(bv.next())
        self.assertEqual((-1, -1), bv.get_buffer_range())

    # -----------------------------------------------------------------------

    def test_next_overlap(self):
        bv = sppasVideoReaderBuffer(self.video, size=20, overlap=5)
        self.assertEqual([((0, 19), list(range(0, 20))),
                          ((15, 34), list(range(15, 35))),
                          ((30, 49), list(range(30, 50)))], self.browse(bv))
        # nothing to keep after a seek
        bv.seek_buffer(10)
        bv.next()
        self.assertEqual((10, 24), bv.get_buffer_range())
        self.assertEqual(list(range(10, 25)), [frame_index(img) for img in bv])
        bv.close()

    # -----------------------------------------------------------------------

    def test_overlap_value(self):
        bv = sppasVideoReaderBuffer(size=10)
        bv.set_buffer_overlap("2")
        self.assertEqual(2, bv.get_buffer_overlap())
        for value in (-1, 10, 11):
            with self.assertRaises(ValueError):
                bv.set_buffer_overlap(value)
        with self.assertRaises(ValueError) as context:
            bv.set_buffer_size(2)
        self.assertIn("overlap value 2", str(context.exception))
        self.assertEqual(10, bv.get_buffer_size())

    # -----------------------------------------------------------------------

    def test_buffer_size(self):
        # not larger than the video
        bv = sppasVideoReaderBuffer(self.video)
        self.assertEqual(50, bv.get_buffer_size())
        bv.set_buffer_size(1000)
        self.assertEqual(50, bv.get_buffer_size())
        bv.set_buffer_size(1)
        self.assertEqual(1, bv.get_buffer_size())
        for value in (0, -2):
            with self.assertRaises(ValueError):
                bv.set_buffer_size(value)
        bv.close()

    # -----------------------------------------------------------------------

    def test_images(self):
        bv = sppasVideoReaderBuffer(self.video, size=30)
        bv.next()
        bv.next()
        self.assertEqual(20, len(bv))
        self.assertEqual(30, frame_index(bv[0]))
        # pop and replace an image. The buffer is not full.
        bv.pop(0)
        self.assertEqual(31, frame_index(bv[0]))
        bv.set_at(create_frame(7), 18)
        self.assertEqual(7, frame_index(bv[18]))
        for index in (-1, 19, 25, 30):
            with self.assertRaises(IndexRangeException):
                bv.pop(index)
            with self.assertRaises(IndexRangeException):
                bv.set_at(create_frame(), index)
        self.assertEqual(19, len(bv))
        # append images. The first one is removed if the buffer is full.
        for i in range(12):
            bv.append(create_frame(i))
        self.assertEqual(30, len(bv))
        self.assertEqual(32, frame_index(bv[0]))
        self.assertEqual(11, frame_index(bv[29]))
        with self.assertRaises(TypeError):
            bv.append("image")
        bv.close()

    # -----------------------------------------------------------------------

    def test_indexes(self):
        bv = sppasVideoReaderBuffer(size=10)
        self.assertEqual(9, bv.check_buffer_index("9"))
        with self.assertRaises(NegativeValueError):
            bv.check_buffer_index(-1)
        with self.assertRaises(IndexRangeException):
            bv.check_buffer_index(10)
        bv.reset_with_start_idx(25)
        self.assertEqual((25, 25), bv.get_buffer_range())
        bv.reset()
        self.assertEqual((-1, -1), bv.get_buffer_range())

    # -----------------------------------------------------------------------

    def test_str(self):
        bv = sppasVideoReaderBuffer(self.video, size=3)
        self.assertEqual("", str(bv))
        bv.next()
        self.assertEqual("\n".join([str(img) for img in bv]), str(bv))
        self.assertEqual(str(bv), "{}".format(bv))
        self.assertEqual("sppasVideoReaderBuffer", repr(bv))
        bv.close()

# ---------------------------------------------------------------------------


class TestBufferWriter(unittest.TestCase):
    """The files contain the images of the buffer."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.video = os.path.join(self.temp, "video.mp4")
        create_video(self.video, nb=25)
        self.output = os.path.join(self.temp, "output")
        use_trash(self, os.path.join(self.temp, "trash"))
        self.buffer = sppasVideoReaderBuffer(self.video, size=10)
        self.writer = sppasBufferVideoWriter()

    # -----------------------------------------------------------------------

    def tearDown(self):
        self.buffer.close()
        self.writer.close()
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def write_all(self, pattern=""):
        """Write all the buffers and return the names of the created files."""
        created = list()
        read_next = True
        while read_next is True:
            read_next = self.buffer.next()
            created.extend(self.writer.write(self.buffer, self.output + ".xyz", pattern))
        self.writer.close()
        return created

    # -----------------------------------------------------------------------

    def read_all(self, filename):
        """Return the indexes of the images of a video."""
        reader = sppasVideoReader()
        reader.open(filename)
        indexes = [frame_index(img) for img in reader.read(from_pos=0)]
        self.assertEqual((160, 90), reader.get_size())
        reader.close()
        return indexes

    # -----------------------------------------------------------------------

    def test_extensions(self):
        self.writer.set_video_extension("avi")
        self.assertEqual(".avi", self.writer.get_video_extension())
        self.writer.set_image_extension("png")
        self.assertEqual(".png", self.writer.get_image_extension())
        with self.assertRaises(sppasExtensionWriteError):
            self.writer.set_video_extension(".wav")
        with self.assertRaises(sppasExtensionWriteError):
            self.writer.set_image_extension(".mp4")

    # -----------------------------------------------------------------------

    def test_fps(self):
        self.assertEqual(25., self.writer.get_fps())
        self.writer.set_fps("12")
        self.assertEqual(12., self.writer.get_fps())
        with self.assertRaises(NegativeValueError):
            self.writer.set_fps(-1)

    # -----------------------------------------------------------------------

    def test_write_video(self):
        self.writer.set_video_output(True)
        self.assertFalse(self.writer.is_opened())
        created = self.write_all("-test")
        self.assertEqual([self.output + "-test.mp4"], created)
        self.assertEqual(list(range(25)), self.read_all(created[0]))
        # the existing file is moved into the trash
        self.buffer.seek_buffer(20)
        created = self.write_all("-test")
        self.assertEqual(list(range(20, 25)), self.read_all(created[0]))
        trashed = os.listdir(os.path.join(self.temp, "trash"))
        self.assertEqual(1, len(trashed))
        self.assertEqual(list(range(25)), self.read_all(os.path.join(self.temp, "trash", trashed[0])))

    # -----------------------------------------------------------------------

    def test_write_video_with_missing_images(self):
        """A missing image is a black one, even if it is the first one."""
        self.writer.set_video_output(True)
        self.buffer.next()
        self.buffer.set_at(None, 0)
        self.buffer.set_at(None, 4)
        created = self.writer.write(self.buffer, self.output)
        self.writer.close()
        self.assertEqual([0, 1, 2, 3, 0, 5, 6, 7, 8, 9], self.read_all(created[0]))
        # no image at all
        for i in range(10):
            self.buffer.set_at(None, i)
        created = self.writer.write(self.buffer, os.path.join(self.temp, "black"))
        self.writer.close()
        self.assertEqual([0] * 10, self.read_all(created[0]))

    # -----------------------------------------------------------------------

    def test_not_written(self):
        self.writer.set_video_output(True)
        self.buffer.next()
        with self.assertRaises(VideoWriteError):
            self.writer.write(self.buffer, os.path.join(self.temp, "missing", "output"))

    # -----------------------------------------------------------------------

    def test_write_folder(self):
        self.writer.set_folder_output(True)
        self.writer.set_image_extension(".png")
        self.buffer.next()
        self.buffer.next()
        self.buffer.set_at(None, 4)
        folder = os.path.join(self.output + "-test", "000010")
        expected = [i for i in range(10, 20) if i != 14]
        # the names of the images are not in the created files
        self.assertEqual(list(), self.writer.write(self.buffer, self.output, "-test"))
        # the previous images are removed
        create_frame().write(os.path.join(folder, "old.png"))
        self.assertEqual([os.path.join(folder, "img_{:06d}.png".format(i)) for i in expected],
                         self.writer.write_folder(self.buffer, self.output, "-test"))
        self.assertEqual(["img_{:06d}.png".format(i) for i in expected], sorted(os.listdir(folder)))
        for i in expected:
            image = sppasImage(filename=os.path.join(folder, "img_{:06d}.png".format(i)))
            self.assertEqual(i, frame_index(image))
