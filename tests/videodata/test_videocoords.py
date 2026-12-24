"""
:filename: tests.videodata.test_videocoords.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  test video coordinates buffer.

.. _This file is part of SPPAS: <https://sppas.org/>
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

from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import NegativeValueError
from sppas.src.anndata import sppasXRA
from sppas.src.imgdata import sppasCoords
from sppas.src.imgdata import sppasCoordsImageWriter
from sppas.src.imgdata import sppasImage
from sppas.src.videodata import sppasCoordsVideoBuffer
from sppas.src.videodata import sppasVideoReaderBuffer
from sppas.src.videodata import sppasBufferVideoWriter
from sppas.src.videodata import sppasCoordsVideoWriter
from sppas.src.videodata import sppasCoordsVideoReader
from sppas.src.videodata import sppasVideoReader

from tests.videodata.test_video import create_video
from tests.videodata.test_video import frame_index
from tests.videodata.test_video import use_trash

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestVideoCoords(unittest.TestCase):

    VIDEO = os.path.join(DATA, "video_sample.mp4")

    def tearDown(self):
        if os.path.exists("test.csv"):
            os.remove("test.csv")
        if os.path.exists("test.xra"):
            os.remove("test.xra")

    # -----------------------------------------------------------------------

    def test_init(self):
        bv = sppasCoordsVideoBuffer()
        self.assertFalse(bv.is_opened())
        self.assertEqual(bv.get_buffer_overlap(), sppasVideoReaderBuffer.DEFAULT_BUFFER_OVERLAP)
        self.assertFalse(bv.is_opened())
        self.assertEqual(0., bv.get_framerate())
        self.assertEqual(0, bv.tell())

    # -----------------------------------------------------------------------

    def test_coords(self):
        bv = sppasCoordsVideoBuffer(TestVideoCoords.VIDEO, size=50)

        # Add coords but buffer is empty
        # with self.assertRaises(ValueError):
        #    bv.append_coordinate(10, sppasCoords(10, 10))

        # Fill in the first buffer of images
        res = bv.next()
        self.assertEqual(50, bv.tell())
        self.assertEqual(50, len(bv))
        self.assertEqual((0, 49), bv.get_buffer_range())
        self.assertTrue(res)  # we did not reached the end of the video

        # Add/Get coord
        c = sppasCoords(10, 10, 100, 100)
        bv.append_coordinate(10, c)
        c_ret = bv.get_coordinate(10, 0)
        self.assertTrue(c is c_ret)

        # Pop coord
        bv.pop_coordinate(10, 0)
        coords = bv.get_coordinates(10)
        self.assertEqual(0, len(coords))

        # Remove coord
        bv.append_coordinate(10, c)
        coords = bv.get_coordinates(10)
        self.assertEqual(1, len(coords))
        bv.remove_coordinate(10, c)
        coords = bv.get_coordinates(10)
        self.assertEqual(0, len(coords))

    # -----------------------------------------------------------------------

    def test_xra(self):
        bv = sppasCoordsVideoBuffer(TestVideoCoords.VIDEO, size=50)
        bv.next()
        # Add coordinates in some of the images
        for i in range(1, 51):
            c = sppasCoords(10+i, 10+i, 100+i, 100+i)
            if (i % 8) == 0:
                c1 = sppasCoords(10+i, 10+i, 100+i, 100+i, 0.8)
                c2 = sppasCoords(20+i, 20+i, 120+i, 120+i, 0.4)
                bv.set_coordinates(i-1, [c1, c2])
            elif (i % 7) != 0:
                bv.set_coordinates(i-1, [c])

        w = sppasCoordsVideoWriter()
        self.assertIsInstance(w, sppasBufferVideoWriter)
        w.set_options(csv=False, xra=True, tag=False, crop=False, width=None, height=None, folder=False)
        w.write(bv, "test.mp4")
        bv.close()
        # really write the XRA file when 'w' is closed
        w.close()
        self.assertTrue(os.path.exists("test.xra"))

        # Read content and check it
        xra = sppasXRA("test")
        xra.read("test.xra")
        self.assertEqual(len(xra), 1)      # one tier
        self.assertEqual(len(xra[0]), 50)  # 50 annotations in the tier

        # more tests here

    # -----------------------------------------------------------------------

    def test_rw_csv_xra(self):
        bv = sppasCoordsVideoBuffer(TestVideoCoords.VIDEO, size=50)
        bv.next()
        # Add coordinates in some of the images
        for i in range(1, 51):
            c = sppasCoords(10 + i, 10 + i, 100 + i, 100 + i)
            if (i % 8) == 0:
                c1 = sppasCoords(10 + i, 10 + i, 100 + i, 100 + i, 0.8)
                c2 = sppasCoords(20 + i, 20 + i, 120 + i, 120 + i, 0.4)
                bv.set_coordinates(i - 1, [c1, c2])
            elif (i % 7) != 0:
                bv.set_coordinates(i - 1, [c])

        # WRITE both CSV and XRA
        w = sppasCoordsVideoWriter()
        w.set_options(csv=True, xra=True, tag=False, crop=False, width=None, height=None, folder=False)
        w.write(bv, "test.mp4")
        bv.close()
        # really write the XRA file when 'w' is closed
        w.close()
        self.assertTrue(os.path.exists("test.xra"))
        self.assertTrue(os.path.exists("test.csv"))

        # READ both CSV and XRA. Expected equal coords.
        csv_reader = sppasCoordsVideoReader("test.csv")
        xra_reader = sppasCoordsVideoReader("test.xra")
        self.assertEqual(50, len(csv_reader.coords))
        self.assertEqual(50, len(xra_reader.coords))
        for i in range(50):
            self.assertEqual(csv_reader.coords[i], xra_reader.coords[i])

# ---------------------------------------------------------------------------


class TestCoordsBuffer(unittest.TestCase):
    """The coordinates are the ones of an image of the buffer."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.video = os.path.join(self.temp, "video.mp4")
        create_video(self.video, nb=25)
        self.buffer = sppasCoordsVideoBuffer(self.video, size=10)
        self.coord = sppasCoords(1, 2, 30, 40, 0.5)

    # -----------------------------------------------------------------------

    def tearDown(self):
        self.buffer.close()
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def nb_coords(self, bv):
        """Return the number of coordinates of each image."""
        return [len(bv.get_coordinates(i)) for i in range(bv.get_buffer_size())]

    # -----------------------------------------------------------------------

    def test_append_to_one_image(self):
        """The coordinates of an image are not the ones of the others."""
        expected = [0, 0, 0, 1, 0, 0, 0, 0, 0, 0]
        # before the first buffer, for each buffer, after a reset
        self.buffer.append_coordinate(3, self.coord)
        self.assertEqual(expected, self.nb_coords(self.buffer))
        for i in range(2):
            self.buffer.next()
            self.assertEqual([0] * 10, self.nb_coords(self.buffer))
            self.buffer.append_coordinate(3, self.coord)
            self.assertEqual(expected, self.nb_coords(self.buffer))
        self.buffer.seek_buffer(0)
        self.assertEqual([0] * 10, self.nb_coords(self.buffer))
        self.buffer.append_coordinate(3, self.coord)
        self.assertEqual(expected, self.nb_coords(self.buffer))

    # -----------------------------------------------------------------------

    def test_automatic_size(self):
        bv = sppasCoordsVideoBuffer()
        bv.append_coordinate(bv.get_buffer_size() - 1, self.coord)
        self.assertEqual(1, sum(self.nb_coords(bv)))

    # -----------------------------------------------------------------------

    def test_get_all(self):
        self.assertEqual(list(), self.buffer.get_coordinates())
        for nb_images in (10, 10, 5):
            self.buffer.next()
            self.buffer.set_coordinates(4, [self.coord])
            coords = self.buffer.get_coordinates()
            self.assertEqual(nb_images, len(coords))
            self.assertEqual([4], [i for i in range(nb_images) if len(coords[i]) > 0])
        # there is no image at this index
        self.buffer.set_coordinates(7, [self.coord])
        with self.assertRaises(ValueError):
            self.buffer.get_coordinates()

    # -----------------------------------------------------------------------

    def test_set(self):
        other = sppasCoords(5, 6, 7, 8)
        self.buffer.next()
        # a tuple can be changed like a list
        self.buffer.set_coordinates(0, (self.coord,))
        self.buffer.append_coordinate(0, other)
        self.assertEqual([self.coord, other], self.buffer.get_coordinates(0))
        self.assertEqual(1, self.buffer.index_coordinate(0, other))
        self.buffer.set_coordinate(0, 0, other)
        self.assertIs(other, self.buffer.get_coordinate(0, 0))
        # not in the list: nothing to remove
        self.buffer.remove_coordinate(0, self.coord)
        self.assertEqual(2, len(self.buffer.get_coordinates(0)))
        self.buffer.pop_coordinate(0, 1)
        self.assertEqual([other], self.buffer.get_coordinates(0))

    # -----------------------------------------------------------------------

    def test_errors(self):
        self.buffer.next()
        self.buffer.set_coordinates(0, [self.coord])
        for method, args in ((self.buffer.set_coordinates, [0, self.coord]),
                             (self.buffer.set_coordinates, [0, [(1, 2, 3, 4)]]),
                             (self.buffer.set_coordinate, [0, 0, (1, 2, 3, 4)]),
                             (self.buffer.append_coordinate, [0, "coord"])):
            with self.assertRaises(TypeError) as context:
                method(*args)
            self.assertIn("is not of the expected type", str(context.exception))
        for index, error in ((-1, NegativeValueError), (10, IndexRangeException)):
            with self.assertRaises(error):
                self.buffer.get_coordinates(index)
            with self.assertRaises(error):
                self.buffer.get_coordinate(index, 0)
            with self.assertRaises(error):
                self.buffer.set_coordinates(index, [])
        with self.assertRaises(ValueError):
            self.buffer.get_coordinate(1, 0)
        for index in (-1, 1):
            with self.assertRaises(IndexError):
                self.buffer.get_coordinate(0, index)
            with self.assertRaises(ValueError):
                self.buffer.set_coordinate(0, index, self.coord)

# ---------------------------------------------------------------------------


class TestCoordsWriter(unittest.TestCase):
    """The files contain the images and the coordinates of the buffers."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.video = os.path.join(self.temp, "video.mp4")
        create_video(self.video, nb=25)
        self.writer = sppasCoordsVideoWriter()
        use_trash(self, os.path.join(self.temp, "trash"))

    # -----------------------------------------------------------------------

    def tearDown(self):
        self.writer.close()
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def path(self, name):
        """Return the full name of a file."""
        return os.path.join(self.temp, name)

    # -----------------------------------------------------------------------

    def write_all(self, name, nb=25, start=0, pattern=""):
        """Write the coordinates of the frames which are not a multiple of 3."""
        bv = sppasCoordsVideoBuffer(self.video, size=10)
        bv.seek_buffer(start)
        coords = list()
        created = list()
        read_next = True
        while read_next is True:
            read_next = bv.next()
            for i in range(len(bv)):
                coords_i = list()
                for j in range(len(coords) % 3):
                    coords_i.append(sppasCoords(10 + len(coords), 5 * j, 20, 30, 0.5))
                bv.set_coordinates(i, coords_i)
                coords.append(coords_i)
            created.extend(self.writer.write(bv, self.path(name), pattern))
        bv.close()
        self.writer.close()
        return coords, created

    # -----------------------------------------------------------------------

    def read_frames(self, filename):
        """Return the indexes of the images of a video."""
        reader = sppasVideoReader()
        reader.open(filename)
        indexes = [frame_index(img) for img in reader.read(from_pos=0)]
        reader.close()
        return indexes

    # -----------------------------------------------------------------------

    def test_options(self):
        self.writer.set_options(csv=True, xra=False, tag=True, crop=True, width=100, height=200, folder=True)
        self.assertTrue(self.writer.get_csv_output())
        self.assertFalse(self.writer.get_xra_output())
        self.assertTrue(self.writer.get_tag_output())
        self.assertTrue(self.writer.get_crop_output())
        self.assertTrue(self.writer.get_folder_output())
        self.assertEqual(100, self.writer.get_output_width())
        self.assertEqual(200, self.writer.get_output_height())
        # the other options are not changed
        self.writer.set_options(xra=True)
        self.assertTrue(self.writer.get_csv_output())
        self.assertTrue(self.writer.get_folder_output())
        self.writer.set_options(width=80, height=0)
        self.assertEqual((80, 40), self.writer.get_image_size(sppasImage(0).blank_image(160, 80)))

    # -----------------------------------------------------------------------

    def test_read_write(self):
        """The coordinates of all the frames, on several buffers, are read."""
        self.writer.set_options(csv=True, xra=True, tag=False)
        coords, _ = self.write_all("result.mp4", pattern="-face")
        for ext in (".csv", ".xra"):
            read = sppasCoordsVideoReader(self.path("result-face" + ext)).coords
            self.assertEqual(25, len(read))
            self.assertEqual(coords, read)
            self.assertEqual([[c.get_confidence() for c in frame] for frame in coords],
                             [[c.get_confidence() for c in frame] for frame in read])

    # -----------------------------------------------------------------------

    def test_csv_content(self):
        """The times are the ones of the middle of the frames."""
        self.writer.set_options(csv=True, xra=False, tag=False)
        self.write_all("result")
        with open(self.path("result.csv"), encoding="utf-8") as fp:
            lines = fp.read().split("\n")
        self.assertEqual(["1;0;0.020;none;0;0;0;0;0;1;0;",
                          "2;1;0.060;0.500000;1;11;0;20;30;1;1;",
                          "3;1;0.100;0.500000;1;12;0;20;30;1;2;",
                          "3;2;0.100;0.500000;1;12;5;20;30;1;2;",
                          "4;0;0.140;none;0;0;0;0;0;1;3;"], lines[:5])
        # the first image of the last buffer
        self.assertIn("21;1;0.820;0.500000;1;30;0;20;30;3;0;", lines)

    # -----------------------------------------------------------------------

    def test_start_in_video(self):
        """The frames are the ones of the buffer, wherever it starts."""
        self.writer.set_options(csv=True, xra=True, tag=False)
        coords, _ = self.write_all("result", start=5)
        self.assertEqual(20, len(coords))
        with open(self.path("result.csv"), encoding="utf-8") as fp:
            self.assertEqual("6;0;0.220;none", ";".join(fp.readline().split(";")[:4]))
        xra = sppasXRA()
        xra.read(self.path("result.xra"))
        self.assertEqual([str(i) for i in range(5, 25)], [ann.get_meta("frame_index") for ann in xra[0]])
        # the first frames have no coordinates
        read = sppasCoordsVideoReader(self.path("result.xra")).coords
        self.assertEqual([[]] * 5 + coords, read)

    # -----------------------------------------------------------------------

    def test_several_videos(self):
        """The same writer is used for several videos, then for the first one again."""
        self.writer.set_options(csv=True, xra=True, tag=True)
        self.writer.set_video_output(True)
        for name in ("one", "two", "one"):
            _, created = self.write_all(name)
            self.assertEqual({self.path(name + end) for end in (".csv", ".xra", ".mp4", "-tag.mp4")}, set(created))
            for ext in (".csv", ".xra"):
                self.assertEqual(25, len(sppasCoordsVideoReader(self.path(name + ext)).coords))
            self.assertEqual(list(range(25)), self.read_frames(self.path(name + ".mp4")))
            self.assertEqual(25, len(self.read_frames(self.path(name + "-tag.mp4"))))
        # the first files are in the trash. The XRA one is replaced.
        self.assertEqual(3, len(os.listdir(self.path("trash"))))
        # a file is written once
        os.remove(self.path("one.xra"))
        self.write_all("two")
        self.assertFalse(os.path.exists(self.path("one.xra")))

    # -----------------------------------------------------------------------

    def test_image_writer(self):
        """The options are the ones of the given writer of images."""
        image_writer = sppasCoordsImageWriter()
        image_writer.set_options(csv=True, xra=False, tag=False, width=50)
        writer = sppasCoordsVideoWriter(image_writer)
        self.assertTrue(writer.get_csv_output())
        self.assertFalse(writer.get_tag_output())
        self.assertEqual(50, writer.get_output_width())
        # not a writer of images
        self.assertFalse(sppasCoordsVideoWriter("writer").get_csv_output())

    # -----------------------------------------------------------------------

    def test_tag(self):
        """The tags are drawn in the video with tags, not in the other one."""
        self.writer.set_options(csv=False, xra=False, tag=True, folder=True)
        self.writer.set_video_output(True)
        bv = sppasCoordsVideoBuffer(self.video, size=10)
        bv.next()
        bv.set_coordinates(0, [sppasCoords(100, 35, 40, 40, 0.9)])
        self.writer.write(bv, self.path("tag"))
        bv.close()
        self.writer.close()
        images = list()
        for name in ("tag.mp4", "tag-tag.mp4"):
            reader = sppasVideoReader()
            reader.open(self.path(name))
            images.append(reader.read(from_pos=0, to_pos=2))
            reader.close()
        images.append([sppasImage(filename=self.path(os.path.join("tag", "000000", "img_00000{:d}.jpg".format(i))))
                       for i in range(2)])
        # this area of the images is black, except if it is tagged
        light = [[int(img[36:80, 98:142].max()) > 80 for img in imgs] for imgs in images]
        self.assertEqual([[False, False], [True, False], [True, False]], light)

    # -----------------------------------------------------------------------

    def test_folder_files(self):
        """The previous images of the folder are removed."""
        self.writer.set_options(csv=False, xra=False, tag=True, crop=True)
        bv = sppasCoordsVideoBuffer(self.video, size=2)
        bv.next()
        bv.set_coordinates(1, [sppasCoords(10, 10, 20, 20)])
        folder = self.path(os.path.join("result", "000000"))
        os.makedirs(os.path.join(folder, "old"))
        created = self.writer.write_folder(bv, self.path("result"))
        bv.close()
        self.assertEqual([os.path.join(folder, name) for name in
                          ("img_000000.jpg", "img_000001.jpg", "img_000001_0.jpg")], created)
        self.assertEqual({os.path.basename(name) for name in created}, set(os.listdir(folder)))

    # -----------------------------------------------------------------------

    def test_missing_images(self):
        self.writer.set_options(csv=False, xra=False, tag=True, crop=True, folder=True)
        self.writer.set_video_output(True)
        bv = sppasCoordsVideoBuffer(self.video, size=10)
        bv.next()
        for i in range(10):
            bv.set_coordinates(i, [sppasCoords(10, 10, 20, 20)])
        bv.set_at(None, 0)
        bv.set_at(None, 5)
        self.writer.write(bv, self.path("result"), "-face")
        bv.close()
        self.writer.close()
        self.assertEqual([0, 1, 2, 3, 4, 0, 6, 7, 8, 9], self.read_frames(self.path("result.mp4")))
        self.assertEqual(10, len(self.read_frames(self.path("result-face.mp4"))))
        # an image and a cropped one for each of the 8 images
        expected = list()
        for i in (1, 2, 3, 4, 6, 7, 8, 9):
            expected.extend(["img_{:06d}.jpg".format(i), "img_{:06d}_0-face.jpg".format(i)])
        self.assertEqual(sorted(expected), sorted(os.listdir(self.path(os.path.join("result", "000000")))))
        cropped = sppasImage(filename=self.path(os.path.join("result", "000000", "img_000001_0-face.jpg")))
        self.assertEqual((20, 20), cropped.size())

    # -----------------------------------------------------------------------

    def test_read_csv_with_empty_lines(self):
        with open(self.path("test.csv"), "w", encoding="utf-8") as fp:
            fp.write("1;1;0.020;0.5;1;10;20;30;40;1;0;\n\n2;0;0.060;none;0;0;0;0;0;1;1;\n\n")
        self.assertEqual([[sppasCoords(10, 20, 30, 40)], []], sppasCoordsVideoReader(self.path("test.csv")).coords)
        # only one line, and an empty file
        with open(self.path("test.csv"), "w", encoding="utf-8") as fp:
            fp.write("1;1;0.020;0.5;1;10;20;30;40;1;0;")
        self.assertEqual([[sppasCoords(10, 20, 30, 40)]], sppasCoordsVideoReader(self.path("test.csv")).coords)
        with open(self.path("test.csv"), "w", encoding="utf-8"):
            pass
        self.assertEqual(list(), sppasCoordsVideoReader(self.path("test.csv")).coords)

    # -----------------------------------------------------------------------

    def test_read_xra(self):
        """The tier is found by its name, and the frames by their times."""
        self.writer.set_options(csv=False, xra=True, tag=False)
        self.writer.set_fps(10)
        coords, _ = self.write_all("result")
        xra = sppasXRA()
        xra.read(self.path("result.xra"))
        self.assertEqual("VideoCoords", xra[0].get_name())
        self.assertEqual("10.0", xra[0].get_media().get_meta("fps"))
        self.assertEqual("0", xra[0].get_media().get_meta("width"))
        self.assertEqual("0", xra[0].get_media().get_meta("height"))
        for ann in xra[0]:
            ann.pop_meta("frame_index")
        xra.create_tier("Other")
        xra.write(self.path("tiers.xra"))
        self.assertEqual(coords, sppasCoordsVideoReader(self.path("tiers.xra")).coords)

    # -----------------------------------------------------------------------

    def test_read_errors(self):
        with self.assertRaises(Exception):
            sppasCoordsVideoReader(self.path("test.txt"))
        # no tier, no media, no fps
        xra = sppasXRA()
        xra.write(self.path("test.xra"))
        with self.assertRaises(Exception):
            sppasCoordsVideoReader(self.path("test.xra"))
        xra.create_tier("VideoCoords")
        xra.write(self.path("test.xra"))
        with self.assertRaises(Exception):
            sppasCoordsVideoReader(self.path("test.xra"))
