"""
:filename: tests.videodata.test_videoutils.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the conversions between a video and images.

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

from sppas.src.imgdata import sppasImage
from sppas.src.videodata import sppasImageVideoWriter
from sppas.src.videodata import sppasVideoReader
from sppas.src.videodata.videoutils import video_to_images

from tests.videodata.test_video import create_frame
from tests.videodata.test_video import create_video
from tests.videodata.test_video import frame_index

# ---------------------------------------------------------------------------


class TestVideoImages(unittest.TestCase):
    """The images of a video, and a video of images."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.video = os.path.join(self.temp, "video.mp4")
        self.folder = os.path.join(self.temp, "images")
        os.mkdir(self.folder)

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def export(self, source, mul=1, repeat=1):
        """Write the video of images and return the indexes of its images."""
        writer = sppasImageVideoWriter(source)
        writer.set_size(160, 90)
        writer.img_mul(mul)
        writer.repeat(repeat)
        writer.export(self.video)
        self.assertFalse(writer.is_opened())
        reader = sppasVideoReader()
        reader.open(self.video)
        indexes = [frame_index(img) for img in reader.read(from_pos=0)]
        reader.close()
        return indexes

    # -----------------------------------------------------------------------

    def test_video_to_images(self):
        create_video(self.video, nb=12)
        video_to_images(self.video, self.folder)
        self.assertEqual(["img_{:02d}.png".format(i) for i in range(12)], sorted(os.listdir(self.folder)))
        for i in range(12):
            image = sppasImage(filename=os.path.join(self.folder, "img_{:02d}.png".format(i)))
            self.assertEqual(i, frame_index(image))

    # -----------------------------------------------------------------------

    def test_pattern(self):
        create_video(self.video, nb=2)
        video_to_images(self.video, self.folder, pattern="frame-", process_image=False)
        self.assertEqual(["frame-0.png", "frame-1.png"], sorted(os.listdir(self.folder)))

    # -----------------------------------------------------------------------

    def test_images_to_video(self):
        """The images are sorted by name, each one is written once."""
        os.mkdir(os.path.join(self.folder, "sub"))
        for name, idx in (("a.png", 1), ("b.jpg", 2), ("c.PNG", 3), ("d.webp", 4), ("sub/e.png", 5)):
            create_frame(idx).write(os.path.join(self.folder, name))
        with open(os.path.join(self.folder, "readme.txt"), "w") as fp:
            fp.write("not an image")
        self.assertEqual([1, 2, 3, 4, 5], self.export(self.folder))
        self.assertEqual([1, 1, 2, 2, 3, 3, 4, 4, 5, 5], self.export(self.folder, mul=2))
        self.assertEqual([1, 2, 3, 4, 5, 1, 2, 3, 4, 5], self.export(self.folder, repeat=2))
        # at least once
        self.assertEqual([1, 2, 3, 4, 5], self.export(self.folder, mul=0, repeat=-1))

    # -----------------------------------------------------------------------

    def test_image_to_video(self):
        filename = os.path.join(self.folder, "a.png")
        create_frame(9).write(filename)
        self.assertEqual([9, 9, 9], self.export(filename, mul=3))
        # with a transparency channel
        create_frame(9).ialpha(255).write(filename)
        self.assertEqual([9, 9, 9], self.export(filename, mul=3))
        with self.assertRaises(ValueError):
            sppasImageVideoWriter(os.path.join(self.folder, "missing"))
