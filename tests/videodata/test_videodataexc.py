"""
:filename: tests.videodata.test_videodataexc.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the exceptions of the package videodata.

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

import unittest

from sppas.src.videodata.videodataexc import VideoBrowseError
from sppas.src.videodata.videodataexc import VideoLockError
from sppas.src.videodata.videodataexc import VideoOpenError
from sppas.src.videodata.videodataexc import VideoWriteError

# ---------------------------------------------------------------------------


class TestVideoExceptions(unittest.TestCase):

    def test_with_filename(self):
        for error, number in ((VideoOpenError, "3610"), (VideoWriteError, "3620"), (VideoBrowseError, "3630")):
            with self.assertRaises(IOError) as context:
                raise error("video.mp4")
            self.assertIn(number, str(context.exception))
            self.assertIn("video.mp4", str(context.exception))
            self.assertEqual(int(number), context.exception.status)

    # -----------------------------------------------------------------------

    def test_lock(self):
        with self.assertRaises(IOError) as context:
            raise VideoLockError
        self.assertIn("3640", str(context.exception))
        self.assertEqual(3640, context.exception.status)
