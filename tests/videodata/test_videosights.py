"""
:filename: tests.videodata.test_videosights.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the buffer of images with sights.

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

from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import NegativeValueError
from sppas.src.imgdata import sppasSights
from sppas.src.videodata import sppasSightsVideoBuffer

from tests.videodata.test_video import create_video

# ---------------------------------------------------------------------------


class TestSightsBuffer(unittest.TestCase):
    """The sights are the ones of an image of the buffer."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        video = os.path.join(self.temp, "video.mp4")
        create_video(video, nb=25)
        self.buffer = sppasSightsVideoBuffer(video, size=10)
        self.sights = sppasSights(3)

    # -----------------------------------------------------------------------

    def tearDown(self):
        self.buffer.close()
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def test_append(self):
        self.buffer.next()
        self.buffer.append_sight(3, self.sights)
        self.assertEqual([3], [i for i in range(10) if len(self.buffer.get_sights(i)) > 0])
        self.assertIs(self.sights, self.buffer.get_sight(3, 0))
        # the next buffer, then a reset
        self.buffer.next()
        self.assertEqual([[]] * 10, self.buffer.get_sights())
        self.buffer.append_sight(3, self.sights)
        self.buffer.reset()
        self.assertEqual(list(), self.buffer.get_sights(3))

    # -----------------------------------------------------------------------

    def test_set(self):
        self.buffer.next()
        self.buffer.set_sights(2, (self.sights, None))
        self.assertIs(self.sights, self.buffer.get_sight(2, 0))
        # None is replaced by the default sights
        self.assertIsInstance(self.buffer.get_sight(2, 1), sppasSights)
        self.buffer.append_sight(2, self.sights)
        self.assertEqual(3, len(self.buffer.get_sights(2)))
        # the previous sights are replaced
        self.buffer.set_sights(2, [])
        self.assertEqual(0, len(self.buffer.get_sights(2)))

    # -----------------------------------------------------------------------

    def test_get_all(self):
        for nb_images in (10, 10, 5):
            self.buffer.next()
            self.buffer.append_sight(4, self.sights)
            sights = self.buffer.get_sights()
            self.assertEqual(nb_images, len(sights))
            self.assertEqual([4], [i for i in range(nb_images) if len(sights[i]) > 0])
        # there is no image at this index
        self.buffer.append_sight(7, self.sights)
        with self.assertRaises(ValueError):
            self.buffer.get_sights()

    # -----------------------------------------------------------------------

    def test_errors(self):
        self.buffer.next()
        self.buffer.append_sight(0, self.sights)
        for index, error in ((-1, NegativeValueError), (10, IndexRangeException)):
            with self.assertRaises(error):
                self.buffer.get_sights(index)
            with self.assertRaises(error):
                self.buffer.get_sight(index, 0)
            with self.assertRaises(error):
                self.buffer.set_sights(index, [self.sights])
            with self.assertRaises(error):
                self.buffer.append_sight(index, self.sights)
        for index in (-1, 1):
            with self.assertRaises(ValueError):
                self.buffer.get_sight(0, index)
        for method, args in ((self.buffer.set_sights, [0, self.sights]), (self.buffer.set_sights, [0, ["sights"]]),
                             (self.buffer.append_sight, [0, "sights"]), (self.buffer.append_sight, [0, None])):
            with self.assertRaises(TypeError):
                method(*args)
        self.assertEqual(1, len(self.buffer.get_sights(0)))
