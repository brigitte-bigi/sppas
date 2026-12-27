# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.anndata.tests.test_aio_text.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the reader/writer of SPPAS for TXT files.

.. _This file is part of SPPAS: https://sppas.org/
..
    ---------------------------------------------------------------------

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

    ---------------------------------------------------------------------

"""

import unittest
import os.path
import shutil

from sppas.src.utils.fileutils import sppasFileUtils

from sppas.src.anndata.aio.text import sppasRawText
from sppas.src.anndata.aio.text import sppasCSV
from sppas.src.anndata.aio.text import sppasBaseText
from sppas.src.anndata.aio.readwrite import sppasTrsRW
from sppas.src.anndata.aio.aioutils import serialize_labels
from sppas.src.anndata.ann.annlocation import sppasLocation
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ctrlvocab import sppasCtrlVocab
from sppas.src.anndata.media import sppasMedia
from sppas.src.anndata.transcription import sppasTranscription

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
TEMP = sppasFileUtils().set_random()

# ---------------------------------------------------------------------------


class TestBaseText(unittest.TestCase):
    """
    Base text is mainly made of utility methods.
    """
    def test_members(self):
        txt = sppasBaseText()
        self.assertTrue(txt.multi_tiers_support())
        self.assertTrue(txt.no_tiers_support())
        self.assertFalse(txt.empty_tier_support())
        self.assertFalse(txt.metadata_support())
        self.assertFalse(txt.comments_support())
        self.assertFalse(txt.ctrl_vocab_support())
        self.assertFalse(txt.media_support())
        self.assertFalse(txt.hierarchy_support())
        self.assertTrue(txt.point_support())
        self.assertTrue(txt.interval_support())
        self.assertFalse(txt.disjoint_support())
        self.assertFalse(txt.alternative_localization_support())
        self.assertFalse(txt.alternative_tag_support())
        self.assertFalse(txt.radius_support())
        self.assertTrue(txt.gaps_support())
        self.assertTrue(txt.overlaps_support())

    # -----------------------------------------------------------------

    def test_make_point(self):
        """Convert data into the appropriate digit type, or not."""

        self.assertEqual(sppasPoint(3., 0.001), sppasBaseText.make_point("3.0"))
        self.assertEqual(sppasPoint(3., 0.001), sppasBaseText.make_point("3."))
        self.assertEqual(sppasPoint(3), sppasBaseText.make_point("3"))
        with self.assertRaises(TypeError):
            sppasBaseText.make_point("3a")

    # -----------------------------------------------------------------

    def test_format_quotation_marks(self):
        """Remove initial and final quotation mark."""

        self.assertEqual("ab", sppasBaseText.format_quotation_marks("ab"))
        self.assertEqual("ab", sppasBaseText.format_quotation_marks('"ab"'))
        self.assertEqual("ab", sppasBaseText.format_quotation_marks("'ab'"))
        self.assertEqual("ab", sppasBaseText.format_quotation_marks(' "ab" '))
        self.assertEqual("", sppasBaseText.format_quotation_marks(""))
        self.assertEqual("'", sppasBaseText.format_quotation_marks("'"))

    # -----------------------------------------------------------------

    def test_split_lines(self):
        """Split the lines with the given separator."""

        self.assertEqual(list(), sppasBaseText.split_lines(list()))
        self.assertEqual([['a']], sppasBaseText.split_lines(['a']))
        self.assertEqual([['a'], ['b']], sppasBaseText.split_lines(['a', 'b']))
        self.assertEqual([['a', 'a'], ['b', 'b']], sppasBaseText.split_lines(['a a', 'b b']))
        self.assertEqual([['a', 'a'], ['b', 'b']], sppasBaseText.split_lines(['a;a', 'b;b'], ";"))
        self.assertIsNone(sppasBaseText.split_lines(['a;a;a', 'b;b'], ";"))

        lines = list()
        lines.append("7.887\t10.892\tGo maith anois a mhac. Anois cé acub?\t0")
        lines.append("11.034\t12.343\tTá neart ábhair ansin anois agat.\t1")
        columns = sppasBaseText.split_lines(lines, separator=" ")
        self.assertIsNone(columns)

        columns = sppasBaseText.split_lines(lines, separator="\t")
        self.assertIsNotNone(columns)
        self.assertEqual(len(columns), 2)     # 2 lines
        self.assertEqual(len(columns[0]), 4)  # 4 columns in each line
        self.assertEqual(columns[1][0], "11.034")
        self.assertEqual(columns[1][1], "12.343")
        self.assertEqual(columns[1][2], "Tá neart ábhair ansin anois agat.")
        self.assertEqual(columns[1][3], "1")

        lines.append(' ')
        lines.append(';; comment')
        columns = sppasBaseText.split_lines(lines, separator="\t")
        self.assertIsNotNone(columns)
        self.assertEqual(len(columns), 2)     # 2 lines
        self.assertEqual(len(columns[0]), 4)  # 4 columns in each line

    # -----------------------------------------------------------------

    def test_location(self):
        """Fix the location from the content of the data."""

        # Point/Interval (int)
        self.assertEqual(sppasLocation(sppasPoint(3)), sppasBaseText.fix_location("3", "3"))
        self.assertEqual(sppasLocation(sppasPoint(3)), sppasBaseText.fix_location('"3"', '"3"'))
        self.assertEqual(sppasLocation(sppasPoint(3)), sppasBaseText.fix_location('"3"', ''))
        self.assertEqual(sppasLocation(sppasPoint(3)), sppasBaseText.fix_location('', '3'))
        self.assertEqual(sppasLocation(sppasInterval(sppasPoint(3), sppasPoint(4))),
                         sppasBaseText.fix_location("3", "4"))
        # Point/Interval (float)
        self.assertEqual(sppasLocation(sppasPoint(3.)), sppasBaseText.fix_location("3.0", "3."))
        self.assertEqual(sppasLocation(sppasInterval(sppasPoint(3.), sppasPoint(4.))),
                         sppasBaseText.fix_location("3.0", "4.0"))
        # Errors
        with self.assertRaises(TypeError):
            sppasBaseText.fix_location("a", "b")
        with self.assertRaises(ValueError):
            sppasBaseText.fix_location("4", "3")

        # None
        self.assertIsNone(sppasBaseText.fix_location("", ""))

    # -----------------------------------------------------------------

    def test_is_comment(self):
        """Check if the line is a comment."""

        self.assertTrue(sppasBaseText.is_comment(";;"))
        self.assertTrue(sppasBaseText.is_comment(";; comment"))
        self.assertTrue(sppasBaseText.is_comment("   \t ;; comment"))
        self.assertFalse(sppasBaseText.is_comment("; not a comment"))
        self.assertFalse(sppasBaseText.is_comment("2"))

    # -----------------------------------------------------------------

    def test_create_media(self):
        """Return the media of the given name (create it if necessary)."""

        trs = sppasBaseText()
        self.assertEqual(len(trs.get_media_list()), 0)

        media = sppasBaseText.create_media("filename.wav", trs)
        self.assertEqual(len(trs.get_media_list()), 1)
        self.assertEqual(trs.get_media_list()[0], media)
        self.assertEqual(media.get_filename(), "filename.wav")

        media2 = sppasBaseText.create_media("filename.wav", trs)
        self.assertEqual(len(trs.get_media_list()), 1)
        self.assertEqual(media2, media)

    # -----------------------------------------------------------------

    def test_parse_comment(self):
        """Parse a comment and eventually fill metadata."""

        ctm = sppasRawText()
        line = ";; this is a simple comment."
        sppasBaseText._parse_comment(line, ctm)

        line = ";; meta_key=meta_value"
        sppasBaseText._parse_comment(line, ctm)
        self.assertTrue(ctm.is_meta_key("meta_key"))
        self.assertEqual("meta_value", ctm.get_meta("meta_key"))

        line = ";; \t meta key whitespace   =   meta value\t whitespace   "
        sppasBaseText._parse_comment(line, ctm)
        self.assertTrue(ctm.is_meta_key("meta key whitespace"))
        self.assertEqual("meta value whitespace", ctm.get_meta("meta key whitespace"))

    # -----------------------------------------------------------------

    def test_serialize_header(self):
        """Create a comment with the metadata to be written."""

        ctm = sppasRawText()
        lines = sppasBaseText.serialize_header("sample.ctm", ctm)
        nb_lines = len(lines.split('\n'))

        ctm = sppasRawText()
        ctm.set_meta("meta_key", "meta_value")
        lines = sppasBaseText.serialize_header("sample.ctm", ctm)
        self.assertEqual(nb_lines+1, len(lines.split('\n')))

    # -----------------------------------------------------------------

    def test_serialize_header_software(self):
        """Create a comment with the metadata to be written."""

        header = sppasBaseText.serialize_header_software().split("\n")
        self.assertEqual(len(header), 9)
        for i in range(8):
            self.assertTrue(header[i].startswith(";;"))

    # -----------------------------------------------------------------

    def test_serialize_metadata_private(self):
        """Serialize the metadata of an object in a multi-lines comment."""

        ctm = sppasRawText()
        ctm.set_meta("meta_key", "meta_value")
        line = sppasBaseText.serialize_metadata(ctm)
        self.assertTrue(";; meta_key=meta_value\n" in line)

        stm = sppasRawText()
        stm.set_meta("meta key whitespace", "meta value\t whitespace  ")
        line = sppasBaseText.serialize_metadata(stm)
        self.assertTrue(";; meta key whitespace=meta value whitespace\n" in line)

# ---------------------------------------------------------------------


class TestRawText(unittest.TestCase):
    """
    Represents a Text reader/writer.
    """
    def test_members(self):
        txt = sppasRawText()
        self.assertFalse(txt.multi_tiers_support())
        self.assertTrue(txt.no_tiers_support())
        self.assertFalse(txt.empty_tier_support())
        self.assertFalse(txt.metadata_support())
        self.assertTrue(txt.comments_support())
        self.assertFalse(txt.ctrl_vocab_support())
        self.assertFalse(txt.media_support())
        self.assertFalse(txt.hierarchy_support())
        self.assertTrue(txt.point_support())
        self.assertTrue(txt.interval_support())
        self.assertFalse(txt.disjoint_support())
        self.assertFalse(txt.alternative_localization_support())
        self.assertFalse(txt.alternative_tag_support())
        self.assertFalse(txt.radius_support())
        self.assertTrue(txt.gaps_support())
        self.assertTrue(txt.overlaps_support())

    # -----------------------------------------------------------------

    def test_read1(self):
        """Simple transcription, one utterance a line."""

        txt = sppasRawText()
        txt.read(os.path.join(DATA, "sample-irish-1.txt"))
        self.assertEqual(len(txt), 1)
        self.assertEqual(len(txt[0]), 9)  # was 6

    # -----------------------------------------------------------------

    def test_read2(self):
        """Column-based transcription."""

        txt = sppasRawText()
        txt.read(os.path.join(DATA, "sample-irish-2.txt"))
        self.assertEqual(len(txt), 2)
        self.assertEqual(len(txt[0]), 5)
        self.assertEqual(len(txt[1]), 5)
        self.assertEqual(txt[0].get_name(), "Transcription")
        self.assertEqual(txt[1].get_name(), "Tier-1")

    # -----------------------------------------------------------------

    def test_read3(self):
        """Column-based transcription."""

        txt = sppasRawText()
        txt.read(os.path.join(DATA, "sample.txt"))
        self.assertEqual(len(txt), 1)
        self.assertEqual(len(txt[0]), 18)
        self.assertEqual(txt[0].get_name(), "Transcription")
        for i in range(1, 18, 2):
            self.assertEqual(txt[0][i].get_labels()[0].get_best().get_content(), 'sil')
        for i in range(0, 18, 2):
            self.assertEqual(txt[0][i].get_labels()[0].get_best().get_content(), 'speech')

# ---------------------------------------------------------------------


class TestCSVText(unittest.TestCase):
    """
    Represents a CSV reader/writer.

    """
    def test_detect(self):
        """Test the file format detection method."""

        for filename in os.listdir(DATA):
            f = os.path.join(DATA, filename)
            if filename.endswith('.csv'):
                self.assertTrue(sppasCSV.detect(f))
            else:
                self.assertFalse(sppasCSV.detect(f))

    # -----------------------------------------------------------------

    def test_write_read_unsupported(self):
        """CSV holds in a tier what it can't hold otherwise."""
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)
        output = os.path.join(TEMP, "sample-unsupported.csv")

        trs = sppasCSV("sample")
        trs.set_meta("annotator_name", "Brigitte Bigi")
        tier = trs.create_tier("phonemes")
        for begin, end, tag in ((1., 2., "a"), (2., 3., "b")):
            tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                sppasLabel(sppasTag(tag)))
        ctrl_vocab = sppasCtrlVocab("phones")
        ctrl_vocab.add(sppasTag("a"))
        ctrl_vocab.add(sppasTag("b"))
        trs.add_ctrl_vocab(ctrl_vocab)
        tier.set_ctrl_vocab(ctrl_vocab)
        media = sppasMedia("sample.wav", mime_type="audio/wav")
        trs.add_media(media)
        tier.set_media(media)

        trs.write(output)
        # the tier was a way to write, not data of the transcription
        self.assertEqual(1, len(trs))

        txt = sppasCSV()
        txt.read(output)
        shutil.rmtree(TEMP)

        self.assertEqual(1, len(txt))
        # CSV can't hold a whitespace in such a tier: it is an underscore
        self.assertEqual("Brigitte_Bigi", txt.get_meta("annotator_name"))
        tier = txt.find("phonemes")
        self.assertEqual("phones", tier.get_ctrl_vocab().get_name())
        self.assertTrue(tier.get_ctrl_vocab().contains(sppasTag("a")))
        self.assertEqual("sample.wav", tier.get_media().get_filename())
        self.assertEqual("audio/wav", tier.get_media().get_mime_type())

    # -----------------------------------------------------------------

    def test_members(self):
        txt = sppasCSV()
        self.assertTrue(txt.multi_tiers_support())
        self.assertTrue(txt.no_tiers_support())
        self.assertFalse(txt.empty_tier_support())
        self.assertFalse(txt.metadata_support())
        self.assertFalse(txt.comments_support())
        self.assertFalse(txt.ctrl_vocab_support())
        self.assertFalse(txt.media_support())
        self.assertFalse(txt.hierarchy_support())
        self.assertTrue(txt.point_support())
        self.assertTrue(txt.interval_support())
        self.assertFalse(txt.disjoint_support())
        self.assertFalse(txt.alternative_localization_support())
        self.assertFalse(txt.alternative_tag_support())
        self.assertFalse(txt.radius_support())
        self.assertTrue(txt.gaps_support())
        self.assertTrue(txt.overlaps_support())

    # -----------------------------------------------------------------

    def test_format_lines(self):
        """Append lines content into self."""

        csv = sppasCSV()
        lines = list()
        lines.append('"transcript"\t"7.887"\t"10.892"\t"Go maith anois a mhac. Anois cé acub?"'.split("\t"))
        lines.append('"transcript"\t"11.034"\t"12.343"\t"Tá neart ábhair ansin anois agat."'.split("\t"))

        csv.format_columns_lines(lines)
        #self.assertEqual(len(csv), 1)
        #self.assertEqual(csv[0].get_name(), "transcript")
        #self.assertEqual(len(csv[0]), 2)

        csv = sppasCSV()
        lines = list()
        lines.append('"transcript";"7.887";"10.892";"Go maith anois a mhac. Anois cé acub?"'.split(";"))
        lines.append('"transcript";"11.034";"12.343";"Tá neart ábhair ansin anois agat."'.split(";"))
        csv.format_columns_lines(lines)
        #self.assertEqual(len(csv), 1)
        #self.assertEqual(csv[0].get_name(), "transcript")
        #self.assertEqual(len(csv[0]), 2)

        csv = sppasCSV()
        lines = list()
        lines.append('"transcript","7.887","10.892","Go maith anois a mhac. Anois cé acub?"'.split(","))
        lines.append('"transcript","11.034","12.343","Tá neart, ábhair, ansin anois agat."'.split(","))
        csv.format_columns_lines(lines)
        #self.assertEqual(len(csv), 1)
        #self.assertEqual(csv[0].get_name(), "transcript")
        #self.assertEqual(len(csv[0]), 2)

    # -----------------------------------------------------------------

    def test_read(self):
        txt = sppasCSV()
        txt.read(os.path.join(DATA, "sample-irish.csv"))
        self.assertEqual(len(txt), 2)
        self.assertEqual(len(txt[0]), 5)
        self.assertEqual(len(txt[1]), 5)

    # -----------------------------------------------------------------

    def test_read_write(self):
        txt = sppasCSV()
        txt.read(os.path.join(DATA, "sample-irish.csv"))
        txt.write(os.path.join(DATA, "sample-irish-test.csv"))

        txt = sppasCSV()
        txt.read(os.path.join(DATA, "sample-irish-test.csv"))
        self.assertEqual(len(txt), 2)
        self.assertEqual(len(txt[0]), 5)
        self.assertEqual(len(txt[1]), 5)
        os.remove(os.path.join(DATA, "sample-irish-test.csv"))

# ---------------------------------------------------------------------------


class TestTextFiles(unittest.TestCase):
    """Write CSV and raw text files, then read them."""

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

    def test_csv_integers_and_floats(self):
        """The times of a tier are floats if one of them is."""
        trs = self._read('t,0,1.5,a\nt,1.5,2,b\nu,0,1,c\n', "csv")
        self.assertEqual([(0., 1.5, "a"), (1.5, 2., "b")], self._content(trs.find("t")))
        self.assertIsInstance(trs.find("t").get_first_point().get_midpoint(), float)
        self.assertIsInstance(trs.find("u").get_first_point().get_midpoint(), int)

    # -----------------------------------------------------------------------

    def test_csv_blank_lines(self):
        """The blank lines are ignored."""
        trs = self._read('t,0.0,1.0,a\n\n   \nt,1.0,2.0,b\n\n', "csv")
        self.assertEqual([(0., 1., "a"), (1., 2., "b")], self._content(trs[0]))

    # -----------------------------------------------------------------------

    def test_csv_quotation_marks(self):
        """The quotation marks are read wherever they are in the file."""
        given = [(float(i), i + 1., ["mot"]) for i in range(100)] + [(100., 101., ['dit "oui, non"'])]
        lines, trs = self._write(self._create(*given), "csv")
        self.assertEqual((100., 101., 'dit "oui, non"'), self._content(trs[0])[-1])

        content = "".join("t,{:d}.0,{:d}.0,mot\n".format(i, i + 1) for i in range(100))
        trs = self._read(content + 't,100.0,101.0,"dit ""oui, non"""\n', "csv")
        self.assertEqual((100., 101., 'dit "oui, non"'), self._content(trs[0])[-1])

    # -----------------------------------------------------------------------

    def test_csv_tier_name_is_a_number(self):
        """The name of a tier can be a number."""
        lines, trs = self._write(self._create((3., 4., ["a"]), name="2018"), "csv")
        self.assertEqual("2018", trs[0].get_name())
        self.assertEqual([(3., 4., "a")], self._content(trs[0]))

        # the times can be the first columns
        trs = self._read("0,1,12,a\n1,2,12,b\n", "csv")
        self.assertEqual("12", trs[0].get_name())
        self.assertEqual([(0, 1, "a"), (1, 2, "b")], self._content(trs[0]))

    # -----------------------------------------------------------------------

    def test_raw_text_without_columns(self):
        """The lines don't have the same number of columns, whatever the separator."""
        trs = self._read("bonjour a tous\nsalut, toi\n", "txt")
        self.assertEqual(["#", "bonjour a tous", "#", "salut, toi", "#"],
                         [text for begin, end, text in self._content(trs[0])])

    # -----------------------------------------------------------------------

    def test_write_error(self):
        """The transcription is not modified if it can't be written."""
        trs = self._create((0., 1., ["a"]))
        trs.set_meta("annotator_name", "me")
        with self.assertRaises(OSError):
            sppasTrsRW(os.path.join(TEMP, "missing", "written.csv")).write(trs)
        self.assertEqual(["tok"], [tier.get_name() for tier in trs])
