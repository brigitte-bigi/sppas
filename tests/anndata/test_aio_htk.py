# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.anndata.test_aio_htk.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test for reading and writing HTK files.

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
import os.path
import shutil

from sppas.src.anndata.aio.htk import sppasBaseHTK
from sppas.src.anndata.aio.htk import sppasLab
from sppas.src.anndata.aio.readwrite import sppasTrsRW
from sppas.src.anndata.aio.aioutils import serialize_labels

from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annotation import sppasAnnotation
from sppas.src.anndata.ann.annlocation import sppasLocation
from sppas.src.anndata.transcription import sppasTranscription
from sppas.src.utils.fileutils import sppasFileUtils

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
TEMP = sppasFileUtils().set_random()

# ---------------------------------------------------------------------------


class TestBaseHTK(unittest.TestCase):
    """
    Base text is mainly made of utility methods.

    """
    def test_members(self):
        txt = sppasBaseHTK()
        self.assertFalse(txt.multi_tiers_support())
        self.assertTrue(txt.no_tiers_support())
        self.assertFalse(txt.empty_tier_support())
        self.assertFalse(txt.metadata_support())
        self.assertFalse(txt.comments_support())
        self.assertFalse(txt.ctrl_vocab_support())
        self.assertFalse(txt.media_support())
        self.assertFalse(txt.hierarchy_support())
        self.assertFalse(txt.point_support())
        self.assertTrue(txt.interval_support())
        self.assertFalse(txt.disjoint_support())
        self.assertFalse(txt.alternative_localization_support())
        self.assertFalse(txt.alternative_tag_support())
        self.assertFalse(txt.radius_support())
        self.assertTrue(txt.gaps_support())
        self.assertFalse(txt.overlaps_support())

    # -----------------------------------------------------------------

    def test_make_point(self):
        """Convert data into the appropriate digit type, or not."""

        self.assertEqual(sppasPoint(3., 0.005), sppasBaseHTK.make_point("30000000"))
        with self.assertRaises(ValueError):
            sppasBaseHTK.make_point("3a")

    # -----------------------------------------------------------------

    def test_serialize_annotation(self):
        """Test annotation -> lines in lab file."""

        # No label
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))))
        self.assertEqual(sppasBaseHTK._serialize_annotation(a1), "")

        # Empty tag
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))),
                             sppasLabel(sppasTag("")))
        self.assertEqual(sppasBaseHTK._serialize_annotation(a1), "")

        # Localization is points
        a1 = sppasAnnotation(sppasLocation(sppasPoint(1.)), sppasLabel(sppasTag('a')))
        with self.assertRaises(TypeError):
            sppasBaseHTK._serialize_annotation(a1)

        # Normal situations
        a = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))),
                            sppasLabel(sppasTag('a')))
        self.assertEqual(sppasBaseHTK._serialize_annotation(a), "10000000 35000000 a\n")
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))),
                             sppasLabel(sppasTag('a b c')))
        self.assertEqual(sppasBaseHTK._serialize_annotation(a1), "10000000 a\nb\nc\n")

# ---------------------------------------------------------------------


class TestLab(unittest.TestCase):
    """
    Represents a lab file reader/writer.

    """
    def test_read(self):
        """Test of reading a LAB sample file."""

        txt = sppasLab()
        txt.read(os.path.join(DATA, "sample.lab"))
        self.assertEqual(len(txt), 1)
        self.assertEqual(len(txt[0]), 6)
        # location
        self.assertEqual(sppasPoint(0.), txt[0].get_first_point())
        self.assertEqual(sppasPoint(0.82, 0.005), txt[0].get_last_point())
        # labels
        self.assertEqual(sppasTag("ay"), txt[0][0].get_best_tag())
        self.assertEqual(sppasTag("s"), txt[0][1].get_best_tag())
        self.assertEqual(sppasTag("k"), txt[0][2].get_best_tag())
        self.assertEqual(sppasTag("r"), txt[0][3].get_best_tag())
        self.assertEqual(sppasTag("iy"), txt[0][4].get_best_tag())
        self.assertEqual(sppasTag("m"), txt[0][5].get_best_tag())
        l = txt[0][4].get_labels()[0]
        self.assertEqual(0.45, l.get_score(l.get_best()))

# ---------------------------------------------------------------------------


class TestLabFiles(unittest.TestCase):
    """Write HTK label files, then read them."""

    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    @staticmethod
    def _read(content, extension):
        """Return the transcription of a file with the given content."""
        filename = os.path.join(TEMP, "given." + extension)
        with open(filename, "w", encoding="utf-8", newline="") as fp:
            fp.write(content)
        return sppasTrsRW(filename).read()

    # -----------------------------------------------------------------------

    @staticmethod
    def _write(trs, extension):
        """Return the lines of the written file, without the comments, and its transcription."""
        filename = os.path.join(TEMP, "written." + extension)
        sppasTrsRW(filename).write(trs)
        with open(filename, "r", encoding="utf-8-sig") as fp:
            lines = [line for line in fp.read().splitlines() if len(line) > 0 and line.startswith(";;") is False]
        return lines, sppasTrsRW(filename).read()

    # -----------------------------------------------------------------------

    @staticmethod
    def _create(*annotations, name="tok"):
        """Return a transcription with a tier, from tuples (begin, end, labels)."""
        trs = sppasTranscription("trs")
        tier = trs.create_tier(name)
        for begin, end, texts in annotations:
            labels = [sppasLabel(sppasTag(text)) for text in texts]
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))), labels)
        return trs

    # -----------------------------------------------------------------------

    @staticmethod
    def _content(tier):
        """Return the list of (begin, end, labels) of a tier."""
        return [(ann.get_lowest_localization().get_midpoint(),
                 ann.get_highest_localization().get_midpoint(),
                 serialize_labels(ann.get_labels(), separator=" ")) for ann in tier]

    # -----------------------------------------------------------------------

    def test_label_without_end(self):
        """A label with only a begin time is read with its time."""
        trs = self._read("0 ice\n10000000 cream\n20000000 30000000 end\n", "lab")
        self.assertEqual([(0., 1., "ice"), (1., 2., "cream"), (2., 3., "end")], self._content(trs[0]))

        lines, trs = self._write(self._create((0., 1., ["ice", "cream"]), (1., 2., ["end"])), "lab")
        self.assertEqual(["0 ice", "cream", "10000000 20000000 end"], lines)
        self.assertEqual([(0., 1., "ice cream"), (1., 2., "end")], self._content(trs[0]))

    # -----------------------------------------------------------------------

    def test_last_labels(self):
        """The labels without end time at the end of the file are read."""
        self.assertEqual([(0., 1., "ice"), (1., 2., "cream end")],
                         self._content(self._read("0 10000000 ice\ncream\nend\n\n", "lab")[0]))
        self.assertEqual([(3., 4., "ice")], self._content(self._read("30000000 ice\n", "lab")[0]))

    # -----------------------------------------------------------------------

    def test_detect_first_column(self):
        """The whole first column is an integer, not only its first character."""
        filename = os.path.join(TEMP, "detect.txt")
        for content, expected in (("0 10000000 ice", True), ("0 ice", True), ("0 ice 0.5", True),
                                  ("0 10000000 ice 0.5", True), ("3 chats mangent", False),
                                  ("12abc def", False), ("2018-10-02 hello", False)):
            with open(filename, "w") as fp:
                fp.write(content + "\n")
            self.assertEqual(expected, sppasLab.detect(filename), content)
