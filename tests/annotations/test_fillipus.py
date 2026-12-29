# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_fillipus.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of FillIPUs automatic annotation.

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
import os
import shutil

from sppas.core.config import sg
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.FillIPUs import sppasFillIPUs
from sppas.src.utils.fileutils import sppasFileUtils

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
TEMP = sppasFileUtils().set_random()

# ---------------------------------------------------------------------------


class TestFillIPUs(unittest.TestCase):
    """Test of the alignment of a transcription with the IPUs.

    """

    def setUp(self):
        os.mkdir(TEMP)
        self.audio = os.path.join(TEMP, "oriana1.wav")
        shutil.copy(os.path.join(DATA, "oriana1.wav"), self.audio)
        self.text = os.path.join(TEMP, "oriana1.txt")
        with open(self.text, "w", encoding=sg.__encoding__) as fp:
            fp.write("the flight\n")
        self.expected = os.path.join(TEMP, "oriana1.xra")

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def test_batch_processing(self):
        """The file with the IPUs is created if there is none."""
        ann = sppasFillIPUs()
        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio, self.text]))
        self.assertTrue(os.path.exists(self.expected))

    # -----------------------------------------------------------------------

    def test_batch_processing_existing_file(self):
        """An existing file is not annotated again: it can be manually checked."""
        ann = sppasFillIPUs()
        ann.run_for_batch_processing([self.audio, self.text])
        trs = sppasTrsRW(self.expected).read()
        trs[0].set_meta("checked", "yes")
        sppasTrsRW(self.expected).write(trs)

        self.assertEqual([], ann.run_for_batch_processing([self.audio, self.text]))
        self.assertEqual("yes", sppasTrsRW(self.expected).read()[0].get_meta("checked"))

    # -----------------------------------------------------------------------

    def test_batch_processing_existing_other_format(self):
        """An existing file in another format is converted."""
        ann = sppasFillIPUs()
        ann.run_for_batch_processing([self.audio, self.text])
        trs = sppasTrsRW(self.expected).read()
        trs[0].set_name("Checked")
        os.remove(self.expected)
        other = os.path.join(TEMP, "oriana1.TextGrid")
        sppasTrsRW(other).write(trs)

        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio, self.text]))
        self.assertTrue(os.path.exists(other))
        self.assertIsNotNone(sppasTrsRW(self.expected).read().find("Checked"))
