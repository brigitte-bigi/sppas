# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.anndata.test_aio_sclite.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the reader/writer of SPPAS for CTM/STM files.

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

from sppas.core.coreutils import u

from sppas.src.anndata.aio.sclite import sppasBaseSclite
from sppas.src.anndata.aio.sclite import sppasCTM
from sppas.src.anndata.aio.sclite import sppasSTM
from sppas.src.anndata.aio.readwrite import sppasTrsRW
from sppas.src.anndata.aio.aioutils import serialize_labels
from sppas.src.anndata.anndataexc import AioLineFormatError

from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annotation import sppasAnnotation
from sppas.src.anndata.ann.annlocation import sppasLocation
from sppas.src.anndata.media import sppasMedia
from sppas.src.anndata.transcription import sppasTranscription
from sppas.src.utils.fileutils import sppasFileUtils

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
TEMP = sppasFileUtils().set_random()

# ---------------------------------------------------------------------------


class TestBaseSclite(unittest.TestCase):
    """
    Base text is mainly made of utility methods.

    """
    def test_members(self):
        txt = sppasBaseSclite()
        self.assertTrue(txt.multi_tiers_support())
        self.assertTrue(txt.no_tiers_support())
        self.assertFalse(txt.empty_tier_support())
        self.assertFalse(txt.metadata_support())
        self.assertTrue(txt.comments_support())
        self.assertFalse(txt.ctrl_vocab_support())
        self.assertTrue(txt.media_support())
        self.assertFalse(txt.hierarchy_support())
        self.assertFalse(txt.point_support())
        self.assertTrue(txt.interval_support())
        self.assertFalse(txt.disjoint_support())
        self.assertFalse(txt.alternative_localization_support())
        self.assertTrue(txt.alternative_tag_support())
        self.assertFalse(txt.radius_support())
        self.assertTrue(txt.gaps_support())
        self.assertTrue(txt.overlaps_support())

    # -----------------------------------------------------------------------

    def test_make_point(self):
        """Convert data into the appropriate digit type, or not."""

        self.assertEqual(sppasPoint(3., 0.005), sppasBaseSclite.make_point("3.0"))
        self.assertEqual(sppasPoint(3., 0.005), sppasBaseSclite.make_point("3."))
        self.assertEqual(sppasPoint(3), sppasBaseSclite.make_point("3"))
        with self.assertRaises(TypeError):
            sppasBaseSclite.make_point("3a")

# ---------------------------------------------------------------------------


class TestScliteCTM(unittest.TestCase):
    """
    CTM file format, from Sclite tool.

    """
    def test_detect(self):
        """Test the file format detection method."""

        for filename in os.listdir(DATA):
            f = os.path.join(DATA, filename)
            if filename.endswith('.ctm'):
                self.assertTrue(sppasCTM.detect(f))
            else:
                self.assertFalse(sppasCTM.detect(f))

    # -----------------------------------------------------------------------

    def test_check_line(self):
        """Check whether a line is correct or not."""

        # Ignore comments
        self.assertFalse(sppasCTM.check_line(";;"))
        self.assertFalse(sppasCTM.check_line(";; comment"))
        self.assertFalse(sppasCTM.check_line("   \t ;; comment"))

        # Blank line
        self.assertFalse(sppasCTM.check_line(""))

        # malformed line
        with self.assertRaises(AioLineFormatError):
            sppasCTM.check_line("not enough columns")
        with self.assertRaises(AioLineFormatError):
            sppasCTM.check_line("too many columns that should be less than 7")
        with self.assertRaises(ValueError):
            sppasCTM.check_line("waveform channel begin 2.0 word")
        with self.assertRaises(ValueError):
            sppasCTM.check_line("waveform channel 1.9 duration word")

        self.assertTrue(sppasCTM.check_line("waveform channel 1.3 2.0 word"))

    # -----------------------------------------------------------------------
    # read
    # -----------------------------------------------------------------------

    def test_get_tier(self):
        """Return the tier related to the given line."""

        ctm = sppasCTM()

        # a tier will be created
        line = "D_NONE 1 108.74 0.31 SO"
        tier = ctm.get_tier(line)
        self.assertIsNotNone(tier)
        self.assertEqual(tier.get_name(), "D_NONE-1")
        self.assertEqual(len(ctm), 1)

        # the same tier is returned
        line = "D_NONE 1 109.05 0.2 FULL"
        tier = ctm.get_tier(line)
        self.assertIsNotNone(tier)
        self.assertEqual(tier.get_name(), "D_NONE-1")
        self.assertEqual(len(ctm), 1)
        self.assertEqual(tier.get_meta("media_channel"), "1")

        # a new tier is created
        line = "SHOW_1 1 1.0 0.2 JAVA 0.98"
        tier = ctm.get_tier(line)
        self.assertIsNotNone(tier)
        self.assertEqual(tier.get_name(), "SHOW_1-1")
        self.assertEqual(len(ctm), 2)
        self.assertEqual(tier.get_meta("media_channel"), "1")

    # -----------------------------------------------------------------------

    def test_get_score(self):
        """Return the score of the label of a given line."""

        # no score
        self.assertIsNone(sppasCTM.get_score("D_NONE 1 108.74 0.31 SO"))
        # score is not a float
        self.assertIsNone(sppasCTM.get_score("D_NONE 1 108.74 0.31 SO aw"))
        # normal score
        self.assertEqual(sppasCTM.get_score("D_NONE 1 108.74 0.31 SO 3"), 3.)
        # normal score with an error in writing the word!
        self.assertEqual(sppasCTM.get_score("D_NONE 1 108.74 0.31 SO SO SO 3"), 3.)

    # -----------------------------------------------------------------------

    def test_create_annotation(self):
        """Return the annotation corresponding to data of a line."""

        # basic
        ann = sppasCTM._create_annotation(0.3, 0.22, "toto", score=None)
        self.assertEqual(ann.get_location().get_best().get_begin().get_midpoint(), 0.3)
        self.assertEqual(ann.get_location().get_best().get_end().get_midpoint(), 0.52)
        self.assertEqual(ann.get_labels()[0].get_best().get_content(), "toto")
        self.assertIsNone(ann.get_labels()[0].get_score(ann.get_labels()[0].get_best()))

        # tag with score
        ann = sppasCTM._create_annotation(0.3, 0.22, "toto", score=0.95)
        self.assertEqual(ann.get_location().get_best().get_begin().get_midpoint(), 0.3)
        self.assertEqual(ann.get_location().get_best().get_end().get_midpoint(), 0.52)
        self.assertEqual(ann.get_labels()[0].get_best().get_content(), "toto")
        self.assertEqual(ann.get_labels()[0].get_score(ann.get_labels()[0].get_best()), 0.95)

        # tag with whitespace
        # (in theory, ctm files contain only time-aligned words)
        ann = sppasCTM._create_annotation(0.3, 0.22, "bye bye", score=0.95)
        self.assertEqual(ann.get_location().get_best().get_begin().get_midpoint(), 0.3)
        self.assertEqual(ann.get_location().get_best().get_end().get_midpoint(), 0.52)
        self.assertEqual(ann.get_labels()[0].get_best().get_content(), "bye_bye")
        self.assertEqual(ann.get_labels()[0].get_score(ann.get_labels()[0].get_best()), 0.95)

    # -----------------------------------------------------------------------

    def test_parse_lines(self):
        """Fill the transcription from the lines of the CTM file."""

        # 1 media, 1 channel, no alt: the basic (... with a gap and an overlap)
        # -------------------------------------

        lines = list()
        lines.append("D_NONE 1 108.74 0.31 THIS")
        lines.append("D_NONE 1 109.05 0.25 IS")
        lines.append("D_NONE 1 109.25 0.15 AN")
        lines.append("D_NONE 1 109.53 0.16 EXAMPLE")

        ctm = sppasCTM()
        ctm._parse_lines(lines)
        self.assertEqual(len(ctm), 1)
        self.assertEqual(ctm[0].get_name(), "D_NONE-1")
        self.assertEqual(len(ctm[0]), 4)
        self.assertEqual(ctm[0][0].get_labels()[0].get_best().get_content(), "THIS")
        self.assertEqual(ctm[0][1].get_labels()[0].get_best().get_content(), "IS")
        self.assertEqual(ctm[0][2].get_labels()[0].get_best().get_content(), "AN")
        self.assertEqual(ctm[0][3].get_labels()[0].get_best().get_content(), "EXAMPLE")
        self.assertEqual(ctm[0][0].get_location().get_best().get_begin(), sppasPoint(108.74))
        self.assertEqual(ctm[0][0].get_location().get_best().get_end(), sppasPoint(109.05))
        self.assertEqual(ctm[0][1].get_location().get_best().get_begin(), sppasPoint(109.05))
        self.assertEqual(ctm[0][1].get_location().get_best().get_end(), sppasPoint(109.30))
        self.assertEqual(ctm[0][2].get_location().get_best().get_begin(), sppasPoint(109.25))
        self.assertEqual(ctm[0][2].get_location().get_best().get_end(), sppasPoint(109.40))
        self.assertEqual(ctm[0][3].get_location().get_best().get_begin(), sppasPoint(109.53))
        self.assertEqual(ctm[0][3].get_location().get_best().get_end(), sppasPoint(109.69))

        # 1 media, 2 channels, no alt
        # ---------------------------

        lines = list()
        lines.append("D_NONE 1 108.74 0.31 THIS")
        lines.append("D_NONE 1 109.05 0.25 IS")
        lines.append("D_NONE 1 109.25 0.15 AN")
        lines.append("D_NONE 1 109.53 0.16 EXAMPLE")
        lines.append("D_NONE 2 109.8 0.2 YEP")

        ctm = sppasCTM()
        ctm._parse_lines(lines)
        self.assertEqual(len(ctm), 2)
        self.assertEqual(ctm[0].get_name(), "D_NONE-1")
        self.assertEqual(ctm[1].get_name(), "D_NONE-2")
        self.assertEqual(len(ctm[0]), 4)
        self.assertEqual(len(ctm[1]), 1)
        self.assertEqual(ctm[1][0].get_labels()[0].get_best().get_content(), "YEP")
        self.assertEqual(ctm[1][0].get_location().get_best().get_begin(), sppasPoint(109.8))
        self.assertEqual(ctm[1][0].get_location().get_best().get_end(), sppasPoint(110.))

        # 2 medias, 1 channel, no alt
        # ---------------------------

        lines = list()
        lines.append("D_WAV 1 108.74 0.31 THIS")
        lines.append("D_WAV 1 109.05 0.25 IS")
        lines.append("D_WAV 1 109.25 0.15 AN")
        lines.append("D_WAV 1 109.53 0.16 EXAMPLE")
        lines.append("D_NONE 1 109.8 0.2 YEP")

        ctm = sppasCTM()
        ctm._parse_lines(lines)
        self.assertEqual(len(ctm), 2)
        self.assertEqual(ctm[0].get_name(), "D_WAV-1")
        self.assertEqual(ctm[1].get_name(), "D_NONE-1")
        self.assertEqual(len(ctm[0]), 4)
        self.assertEqual(len(ctm[1]), 1)
        self.assertEqual(ctm[1][0].get_labels()[0].get_best().get_content(), "YEP")
        self.assertEqual(ctm[1][0].get_location().get_best().get_begin(), sppasPoint(109.8))
        self.assertEqual(ctm[1][0].get_location().get_best().get_end(), sppasPoint(110.))

        # alternations! currently ignored...
        # ----------------------------------
        lines = list()
        lines.append("D_WAV 1 * * <ALT_BEGIN>")
        lines.append("D_WAV 1 12.00 0.34 THIS")
        lines.append("D_WAV 1 * * <ALT>")
        lines.append("D_WAV 1 12.00 0.34 IS")
        lines.append("D_WAV 1 * * <ALT_END>")

        ctm = sppasCTM()
        ctm._parse_lines(lines)
        self.assertEqual(1, len(ctm))
        self.assertEqual("D_WAV-1", ctm[0].get_name())
        self.assertEqual(1, len(ctm[0]))

    # -----------------------------------------------------------------------

    def test_read(self):
        """Sample ctm."""

        ctm = sppasCTM()
        ctm.read(os.path.join(DATA, "sample.ctm"))
        self.assertEqual(4, len(ctm))
        self.assertEqual(3, len(ctm.get_media_list()))
        self.assertEqual("SHOW_1-1", ctm[0].get_name())
        self.assertEqual("SHOW_2-1", ctm[1].get_name())
        self.assertEqual("SHOW_2-2", ctm[2].get_name())
        self.assertEqual("SHOW_3-1", ctm[3].get_name())
        self.assertEqual(7, len(ctm[0]))
        self.assertEqual(3, len(ctm[1]))
        self.assertEqual(5, len(ctm[2]))
        self.assertEqual(6, len(ctm[3]))

    # -----------------------------------------------------------------------
    # Write
    # -----------------------------------------------------------------------

    def test_serialize_tag(self):
        """Convert a tag with its score into a line for CTM files."""

        line = sppasCTM._serialize_tag("WAV", "A", 0.5, 0.22, sppasTag('byebye'), None)
        self.assertEqual("WAV A 0.5 0.22 byebye\n", line)

        line = sppasCTM._serialize_tag("WAV", "A", 0.5, 0.22, sppasTag('byebye'), 0.96)
        self.assertEqual("WAV A 0.5 0.22 byebye 0.96\n", line)

        line = sppasCTM._serialize_tag("WAV", "A", 0.5, 0.22, sppasTag(''), 0.96)
        self.assertEqual("", line)

    # -----------------------------------------------------------------------

    def test_serialize_annotation(self):
        """Convert an annotation into lines for CTM files."""

        # annotation without label
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))))
        line = sppasCTM._serialize_annotation(a1, "WAV", "A")
        self.assertEqual("", line)

        # annotation with 1 tag in the label
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))),
                             sppasLabel(sppasTag("label")))
        line = sppasCTM._serialize_annotation(a2, "WAV", "A")
        self.assertEqual("WAV A 1.0 2.5 label\n", line)

        # annotation with 2 tags + scores
        a3 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))),
                             sppasLabel([sppasTag("label"), sppasTag("level")],
                                        [0.60, 0.4]))
        line = sppasCTM._serialize_annotation(a3, "WAV", "A")
        self.assertEqual("WAV A * * <ALT_BEGIN>\n"
                         "WAV A 1.0 2.5 label 0.6\n"
                         "WAV A * * <ALT>\n"
                         "WAV A 1.0 2.5 level 0.4\n"
                         "WAV A * * <ALT_END>\n", line)

    # -----------------------------------------------------------------------

    def test_read_write(self):
        """Write a transcription into a file."""

        ctm = sppasCTM()
        ctm.read(os.path.join(DATA, "sample.ctm"))
        self.assertEqual(len(ctm), 4)

# ---------------------------------------------------------------------------


class TestScliteSTM(unittest.TestCase):
    """
    STM file format, from Sclite tool.

    """
    def test_detect(self):
        """Test the file format detection method."""

        for filename in os.listdir(DATA):
            f = os.path.join(DATA, filename)
            if filename.endswith('.stm'):
                self.assertTrue(sppasSTM.detect(f))
            else:
                self.assertFalse(sppasSTM.detect(f))

    # -----------------------------------------------------------------------

    def test_check_line(self):
        """Check whether a line is correct or not."""

        # Ignore comments
        self.assertFalse(sppasSTM.check_line(";;"))
        self.assertFalse(sppasSTM.check_line(";; comment"))
        self.assertFalse(sppasSTM.check_line("   \t ;; comment"))

        # Blank line
        self.assertFalse(sppasSTM.check_line(""))

        # malformed line: not enough columns
        with self.assertRaises(AioLineFormatError):
            sppasSTM.check_line("not enough columns if five")

        # malformed line: column 4 and 5 are time markers
        with self.assertRaises(ValueError):
            sppasSTM.check_line("waveform channel speaker begin 3.0 label")
        with self.assertRaises(ValueError):
            sppasSTM.check_line("waveform channel speaker 3.0 end label")

        self.assertTrue(sppasSTM.check_line("waveform channel speaker 3.0 4.0 label"))

    # -----------------------------------------------------------------------
    # read
    # -----------------------------------------------------------------------

    def test_get_tier(self):
        """Return the tier related to the given line."""

        stm = sppasSTM()

        # a tier will be created
        line = "D_NONE 1 A 108.74 0.31 SO"
        tier = stm.get_tier(line)
        self.assertIsNotNone(tier)
        self.assertEqual("D_NONE-1-A", tier.get_name())
        self.assertEqual(1, len(stm))

        # the same tier is returned
        line = "D_NONE 1 A 109.05 0.2 FULL"
        tier = stm.get_tier(line)
        self.assertIsNotNone(tier)
        self.assertEqual("D_NONE-1-A", tier.get_name())
        self.assertEqual(1, len(stm))
        self.assertEqual("1", tier.get_meta("media_channel"))
        self.assertEqual("A", tier.get_meta("speaker_id"))

        # a new tier is created
        line = "D_NONE 1 B 1.0 0.2 JAVA 0.98"
        tier = stm.get_tier(line)
        self.assertIsNotNone(tier)
        self.assertEqual("D_NONE-1-B", tier.get_name())
        self.assertEqual(2, len(stm))
        self.assertEqual("1", tier.get_meta("media_channel"))
        self.assertEqual("B", tier.get_meta("speaker_id"))

    # -----------------------------------------------------------------------

    def test_create_annotation(self):
        """Return the annotation corresponding to data of a line."""

        stm = sppasSTM()
        tier = stm.create_tier("test")

        sppasSTM._create_annotation(1, 2, "utterance", tier)
        self.assertEqual(len(tier), 1)
        ann = tier[0]
        self.assertEqual(ann.get_location().get_best().get_begin().get_midpoint(), 1.)
        self.assertEqual(ann.get_location().get_best().get_end().get_midpoint(), 2)
        self.assertEqual(ann.get_labels()[0].get_best().get_content(), "utterance")

    # -----------------------------------------------------------------------

    def test_parse_lines(self):
        """Fill the transcription from the lines of the STM file."""

        # 1 media, 1 channel, 1 speaker: the basic (... with a gap and an overlap)
        # ----------------------------------------

        lines = list()
        lines.append("D_NONE 1 A 108.74 109.05 THIS")
        lines.append("D_NONE 1 A 109.05 109.30 IS")
        lines.append("D_NONE 1 A 109.25 109.40 AN")
        lines.append("D_NONE 1 A 109.53 109.69 EXAMPLE")

        stm = sppasSTM()
        stm._parse_lines(lines)
        self.assertEqual(len(stm), 1)
        self.assertEqual(stm[0].get_name(), "D_NONE-1-A")
        self.assertEqual(len(stm[0]), 4)
        self.assertEqual(stm[0][0].get_labels()[0].get_best().get_content(), "THIS")
        self.assertEqual(stm[0][1].get_labels()[0].get_best().get_content(), "IS")
        self.assertEqual(stm[0][2].get_labels()[0].get_best().get_content(), "AN")
        self.assertEqual(stm[0][3].get_labels()[0].get_best().get_content(), "EXAMPLE")
        self.assertEqual(stm[0][0].get_location().get_best().get_begin(), sppasPoint(108.74))
        self.assertEqual(stm[0][0].get_location().get_best().get_end(), sppasPoint(109.05))
        self.assertEqual(stm[0][1].get_location().get_best().get_begin(), sppasPoint(109.05))
        self.assertEqual(stm[0][1].get_location().get_best().get_end(), sppasPoint(109.30))
        self.assertEqual(stm[0][2].get_location().get_best().get_begin(), sppasPoint(109.25))
        self.assertEqual(stm[0][2].get_location().get_best().get_end(), sppasPoint(109.40))
        self.assertEqual(stm[0][3].get_location().get_best().get_begin(), sppasPoint(109.53))
        self.assertEqual(stm[0][3].get_location().get_best().get_end(), sppasPoint(109.69))

        # 1 media, 2 channels, 1 speaker
        # ------------------------------

        lines = list()
        lines.append("D_NONE 1 A 108.74 109.05 THIS")
        lines.append("D_NONE 1 A 109.05 109.30 IS")
        lines.append("D_NONE 1 A 109.25 109.40 AN")
        lines.append("D_NONE 1 A 109.53 109.69 EXAMPLE")
        lines.append("D_NONE 2 A 109.8 110.2 YEP")

        stm = sppasSTM()
        stm._parse_lines(lines)
        self.assertEqual(len(stm), 2)
        self.assertEqual(stm[0].get_name(), "D_NONE-1-A")
        self.assertEqual(stm[1].get_name(), "D_NONE-2-A")
        self.assertEqual(len(stm[0]), 4)
        self.assertEqual(len(stm[1]), 1)
        self.assertEqual(stm[1][0].get_labels()[0].get_best().get_content(), "YEP")
        self.assertEqual(stm[1][0].get_location().get_best().get_begin(), sppasPoint(109.8))
        self.assertEqual(stm[1][0].get_location().get_best().get_end(), sppasPoint(110.2))

        # 2 medias, 1 channel, 1 speaker
        # -------------------------------

        lines = list()
        lines.append("D_WAV 1 A 108.74 109.05 THIS")
        lines.append("D_WAV 1 A 109.05 109.30 IS")
        lines.append("D_WAV 1 A 109.25 109.40 AN")
        lines.append("D_WAV 1 A 109.53 109.69 EXAMPLE")
        lines.append("D_NONE 1 A 109.8 110.20 YEP")

        stm = sppasSTM()
        stm._parse_lines(lines)
        self.assertEqual(len(stm), 2)
        self.assertEqual(stm[0].get_name(), "D_WAV-1-A")
        self.assertEqual(stm[1].get_name(), "D_NONE-1-A")
        self.assertEqual(len(stm[0]), 4)
        self.assertEqual(len(stm[1]), 1)
        self.assertEqual(stm[1][0].get_labels()[0].get_best().get_content(), "YEP")
        self.assertEqual(stm[1][0].get_location().get_best().get_begin(), sppasPoint(109.8))
        self.assertEqual(stm[1][0].get_location().get_best().get_end(), sppasPoint(110.2))

    # -----------------------------------------------------------------------

    def test_read(self):
        """Sample stm."""

        stm = sppasSTM()
        stm.read(os.path.join(DATA, "sample.stm"))
        self.assertEqual(len(stm), 2)
        self.assertEqual(len(stm.get_media_list()), 1)
        self.assertEqual(stm[0].get_name(), "ma_0029-1-A")
        self.assertEqual(stm[1].get_name(), "ma_0029-2-B")
        self.assertEqual(len(stm[0]), 4)
        self.assertEqual(len(stm[1]), 6)

        # Test labels (whitespace is the labels' separator)
        self.assertEqual(len(stm[0][3].get_labels()), 3)
        self.assertEqual(len(stm[1][0].get_labels()), 2)

        # Check tags' content (unicode)
        self.assertEqual(stm[1][0].get_labels()[0].get_best().get_content(), u("对"))
        self.assertEqual(stm[1][0].get_labels()[1].get_best().get_content(), u("因为"))
        self.assertEqual(stm[1][0].get_labels()[1].get_best().get_typed_content(), u("因为"))
        self.assertEqual(stm[0][3].get_labels()[0].get_best().get_content(), u("OK"))
        self.assertEqual(stm[0][3].get_labels()[2].get_best().get_content(), u("OK"))
        self.assertEqual(stm[0][3].get_labels()[2].get_best().get_typed_content(), u("OK"))

        # Alternative tags are interpreted yet!
        self.assertEqual(len(stm[0][3].get_labels()[1]), 2)
        self.assertEqual(stm[0][3].get_labels()[1][0][0].get_content(), u("um"))
        self.assertEqual(stm[0][3].get_labels()[1][1][0].get_content(), u("uh"))

        # their scores are set to None.
        self.assertIsNone(stm[0][3].get_labels()[1][0][1])
        self.assertIsNone(stm[0][3].get_labels()[1][1][1])

    # -----------------------------------------------------------------------
    # write
    # -----------------------------------------------------------------------

    def test_serialize_annotation(self):
        """Convert an annotation into lines for STM files."""

        # annotation without label
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))))
        line = sppasSTM._serialize_annotation(a1, "WAV", "1", "A")
        self.assertEqual("WAV 1 A 1.0 3.5 IGNORE_TIME_SEGMENT_IN_SCORING\n", line)

        # annotation with 1 tag in the label
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))),
                             sppasLabel(sppasTag("label")))
        line = sppasSTM._serialize_annotation(a2, "WAV", "1", "A")
        self.assertEqual("WAV 1 A 1.0 3.5 label\n", line)

        # annotation with 2 tags + scores
        a3 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))),
                             sppasLabel([sppasTag("label"), sppasTag("level")],
                                        [0.60, 0.4]))
        line = sppasSTM._serialize_annotation(a3, "WAV", "1", "A")
        self.assertEqual("WAV 1 A 1.0 3.5 { label=0.6 / level=0.4 }\n", line)

# ---------------------------------------------------------------------------


class TestScliteFiles(unittest.TestCase):
    """Write CTM and STM files, then read them."""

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

    def test_ctm_labels(self):
        """All the labels of an annotation are written, with a tag of several words in one."""
        lines, trs = self._write(self._create((0., 1., ["a", "b"]), (1., 2., ["le chat noir"])), "ctm")
        self.assertEqual(["waveform-0 A 0.0 1.0 a",
                          "waveform-0 A 0.0 1.0 b",
                          "waveform-0 A 1.0 1.0 le_chat_noir"], lines)
        self.assertEqual([(0., 1., "a b"), (1., 2., "le_chat_noir")], self._content(trs[0]))

    # -----------------------------------------------------------------------

    def test_ctm_label_before_alternatives(self):
        """The labels before an alternation are written."""
        trs = self._create((0., 1., ["a"]))
        trs[0][0].append_label(sppasLabel([sppasTag("le"), sppasTag("les")], [0.6, 0.4]))
        lines, read_trs = self._write(trs, "ctm")
        self.assertEqual("waveform-0 A 0.0 1.0 a", lines[0])
        self.assertEqual("waveform-0 A * * <ALT_BEGIN>", lines[1])
        self.assertEqual(6, len(lines))
        self.assertEqual("a", read_trs[0][0].get_labels()[0].get_best().get_content())
        self.assertEqual("le", read_trs[0][0].get_labels()[1].get_best().get_content())

    # -----------------------------------------------------------------------

    def test_ctm_empty_label(self):
        """An empty label is not a laugh."""
        lines, trs = self._write(self._create((0., 1., [""]), (1., 2., ["@"]), (2., 3., []), (3., 4., ["b"])), "ctm")
        self.assertEqual(2, len(lines))
        self.assertEqual([(1., 2., "@"), (3., 4., "b")], self._content(trs[0]))

    # -----------------------------------------------------------------------

    def test_media(self):
        """The media has neither extension nor whitespace, and the tiers are not mixed."""
        trs = self._create((0., 1., ["a"]))
        trs.create_tier("other").create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))), sppasLabel(sppasTag("b")))
        media = sppasMedia(os.path.join("path", "le son.wav"))
        for tier in trs:
            tier.set_media(media)
            tier.set_meta("speaker_name", "Jean Dupont")

        for extension in ("ctm", "stm"):
            lines, read_trs = self._write(trs, extension)
            self.assertEqual(["le_son", "le_son-1"], [line.split()[0] for line in lines])
            self.assertEqual([[(0., 1., "a")], [(0., 1., "b")]], [self._content(tier) for tier in read_trs])
        self.assertEqual("le_son A Jean_Dupont 0.0 1.0 a", lines[0])

    # -----------------------------------------------------------------------

    def test_media_with_a_dot(self):
        """What follows the dot of a name is not always an extension."""
        trs = self._create((0., 1., ["a"]))
        trs[0].set_media(sppasMedia("S.1"))
        lines, read_trs = self._write(trs, "ctm")
        self.assertEqual(["S.1 A 0.0 1.0 a"], lines)

    # -----------------------------------------------------------------------

    def test_stm_alternatives(self):
        """The alternatives are separated by a slash."""
        trs = self._read("w A s 0 1 i've { um / uh / @ } as {a|b}\n", "stm")
        labels = trs[0][0].get_labels()
        self.assertEqual([1, 3, 1, 2], [len(label) for label in labels])
        self.assertEqual(["um", "uh", ""], [tag.get_content() for tag, score in labels[1]])

        lines, read_trs = self._write(trs, "stm")
        self.assertEqual(["w A s 0.0 1.0 i've { um / uh / @ } as { a / b }"], lines)
        self.assertEqual([1, 3, 1, 2], [len(label) for label in read_trs[0][0].get_labels()])

    # -----------------------------------------------------------------------

    def test_stm_label_and_ignored_segment(self):
        """Neither the label of a line nor the string of an ignored segment is a word."""
        content = "w A s 0.0 1.0 <o,f0,male> bonjour toi\nw A s 1.0 2.0 <o> IGNORE_TIME_SEGMENT_IN_SCORING\n"
        trs = self._read(content, "stm")
        self.assertEqual([(0., 1., "bonjour toi"), (1., 2., "")], self._content(trs[0]))
        self.assertEqual("<o,f0,male>", trs[0][0].get_meta("stm_label"))
        self.assertEqual(0, len(trs[0][1].get_labels()))
        self.assertEqual(content.splitlines(), self._write(trs, "stm")[0])

        # only one word: it is not the label of the line
        self.assertEqual([(0., 1., "<unk>")], self._content(self._read("w A s 0 1 <unk>\n", "stm")[0]))
