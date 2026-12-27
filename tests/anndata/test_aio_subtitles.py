# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.anndata.test_aio_subtitles.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the reader/writer classes of the subtitle file formats.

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

from sppas.src.anndata.aio.subtitle import sppasBaseSubtitles
from sppas.src.anndata.aio.subtitle import sppasSubRip
from sppas.src.anndata.aio.subtitle import sppasSubViewer
from sppas.src.anndata.aio.subtitle import sppasWebVTT
from sppas.src.anndata.aio.subtitle import sppasLRC

from sppas.src.anndata.aio.readwrite import sppasTrsRW
from sppas.src.anndata.hierarchy import HierarchyAlignmentError
from sppas.src.anndata.transcription import sppasTranscription
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annotation import sppasAnnotation
from sppas.src.anndata.ann.annlocation import sppasLocation

from sppas.src.utils.fileutils import sppasFileUtils

# ---------------------------------------------------------------------------

TEMP = sppasFileUtils().set_random()
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


def create_transcription_with_silence():
    """Return a transcription with two speech and one silence annotations.

    :return: (sppasTranscription)

    """
    trs = sppasTranscription()
    tier = trs.create_tier(name="subtitles")
    tier.append(sppasAnnotation(
        sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))),
        sppasLabel(sppasTag("Lorem ipsum"))))
    tier.append(sppasAnnotation(
        sppasLocation(sppasInterval(sppasPoint(3.5), sppasPoint(5.))),
        sppasLabel(sppasTag("#"))))
    tier.append(sppasAnnotation(
        sppasLocation(sppasInterval(sppasPoint(5.), sppasPoint(7.))),
        sppasLabel(sppasTag("dolor sit amet"))))
    return trs

# ---------------------------------------------------------------------------


def create_transcription(*annotations):
    """Return a transcription with one tier.

    :param annotations: (tuple) begin, end, and the text of each label
    :return: (sppasTranscription)

    """
    trs = sppasTranscription()
    tier = trs.create_tier(name="subtitles")
    for begin, end, *texts in annotations:
        tier.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
            [sppasLabel(sppasTag(text)) for text in texts])
    return trs

# ---------------------------------------------------------------------------


def write_file(extension, trs):
    """Write a transcription and return the content of the file.

    :param extension: (str) Extension of the file, without the dot
    :param trs: (sppasTranscription)
    :return: (str)

    """
    filename = os.path.join(TEMP, "written." + extension)
    sppasTrsRW(filename).write(trs)
    with open(filename, "r", encoding="utf-8", newline="") as fp:
        return fp.read()

# ---------------------------------------------------------------------------


def read_text(extension, text):
    """Write a text into a file and return the transcription read from it.

    :param extension: (str) Extension of the file, without the dot
    :param text: (str) Content of the file
    :return: (sppasTranscription)

    """
    filename = os.path.join(TEMP, "read." + extension)
    with open(filename, "w", encoding="utf-8", newline="") as fp:
        fp.write(text)
    return sppasTrsRW(filename).read()

# ---------------------------------------------------------------------------


def get_texts(tier):
    """Return the text of the labels of each annotation.

    :param tier: (sppasTier)
    :return: (list of list of str)

    """
    return [[label.get_best().get_content() for label in ann.get_labels()] for ann in tier]

# ---------------------------------------------------------------------------


def get_begins(tier):
    """Return the begin time of each annotation.

    :param tier: (sppasTier)
    :return: (list of float)

    """
    return [ann.get_lowest_localization().get_midpoint() for ann in tier]

# ---------------------------------------------------------------------------


class TestBaseSubtitle(unittest.TestCase):
    """
    Base text is mainly made of utility methods.

    """
    def test_members(self):
        txt = sppasBaseSubtitles()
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

        self.assertEqual(sppasPoint(3., 0.02), sppasBaseSubtitles.make_point("3.0"))
        self.assertEqual(sppasPoint(3., 0.02), sppasBaseSubtitles.make_point("3."))
        self.assertEqual(sppasPoint(3), sppasBaseSubtitles.make_point("3"))
        with self.assertRaises(TypeError):
            sppasBaseSubtitles.make_point("3a")

    # -----------------------------------------------------------------

    def test_serialize_location(self):
        """Test location -> timestamps."""

        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.),
                                                         sppasPoint(3.5))))
        self.assertEqual(sppasSubRip._serialize_location(a1),
                         "00:00:01,000 --> 00:00:03,500\n")

        a2 = sppasAnnotation(sppasLocation(sppasPoint(1.)))
        self.assertEqual(sppasSubRip._serialize_location(a2),
                         "00:00:01,000 --> 00:00:02,000\n")

        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1),
                                                         sppasPoint(3))))
        self.assertEqual(sppasSubRip._serialize_location(a1),
                         "00:00:01,000 --> 00:00:03,000\n")

        a2 = sppasAnnotation(sppasLocation(sppasPoint(1)))
        self.assertEqual(sppasSubRip._serialize_location(a2),
                         "00:00:01,000 --> 00:00:02,000\n")

        # precision is 1 ms by default:
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.23456789),
                                                         sppasPoint(3.56719))))
        self.assertEqual(sppasSubRip._serialize_location(a1),
                         "00:00:01,235 --> 00:00:03,567\n")

    # -----------------------------------------------------------------

    def test_is_silence(self):
        """Test if the best tag of an annotation is a silence."""

        location = sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5)))

        a1 = sppasAnnotation(location, sppasLabel(sppasTag("#")))
        self.assertTrue(sppasBaseSubtitles._is_silence(a1))

        a2 = sppasAnnotation(location, sppasLabel(sppasTag("sil")))
        self.assertTrue(sppasBaseSubtitles._is_silence(a2))

        a3 = sppasAnnotation(location, sppasLabel(sppasTag("Lorem ipsum")))
        self.assertFalse(sppasBaseSubtitles._is_silence(a3))

        a4 = sppasAnnotation(location)
        self.assertFalse(sppasBaseSubtitles._is_silence(a4))

        # a silence followed by speech, or by nothing
        a5 = sppasAnnotation(location, [sppasLabel(sppasTag("#")), sppasLabel(sppasTag("Lorem"))])
        self.assertFalse(sppasBaseSubtitles._is_silence(a5))

        a6 = sppasAnnotation(location, [sppasLabel(sppasTag("#")), sppasLabel(sppasTag(""))])
        self.assertTrue(sppasBaseSubtitles._is_silence(a6))

    # -----------------------------------------------------------------

    def test_time(self):
        """Test seconds -> time -> seconds, whatever the number of hours."""

        for seconds, text in ((0., "00:00:00,000"), (1.5, "00:00:01,500"),
                              (86399.999, "23:59:59,999"), (86400., "24:00:00,000"),
                              (90001.25, "25:00:01,250"), (360000., "100:00:00,000")):
            self.assertEqual(text, sppasBaseSubtitles._format_time(seconds))
            self.assertEqual(seconds, sppasBaseSubtitles._parse_time(text))

        for text in ("", "1", "00:01,000", "-1:00:00,000", "a:00:00,000",
                     "00:60:00,000", "00:00:60,000", "00:00:01"):
            with self.assertRaises(ValueError):
                sppasBaseSubtitles._parse_time(text)

# ---------------------------------------------------------------------


class TestSubRip(unittest.TestCase):
    """
    Represents a SubRip reader/writer.

    """
    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------

    def test_read(self):
        """Test of reading a SRT sample file."""

        txt = sppasSubRip()
        txt.read(os.path.join(DATA, "sample.srt"))
        self.assertEqual(len(txt), 1)
        self.assertEqual(len(txt[0]), 4)
        self.assertEqual(sppasPoint(0.), txt[0].get_first_point())
        self.assertEqual(sppasPoint(15.), txt[0].get_last_point())
        self.assertTrue(txt[0][2].is_meta_key('position_pixel_X1'))

        # multi-lines: 2 sppasLabel() created in the same annotation
        self.assertEqual(len(txt[0][1].get_labels()), 2)
        self.assertFalse("<i>" in txt[0][1].get_labels()[0].get_best().get_content())
        self.assertTrue("une classe" in txt[0][1].get_labels()[0].get_best().get_content())
        self.assertTrue("bien vu" in txt[0][1].get_labels()[1].get_best().get_content())

    # -----------------------------------------------------------------

    def test_serialize_metadata(self):
        """Test metadata -> position."""

        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.5))))
        self.assertEqual(sppasSubRip._serialize_metadata(a1), "")
        a1.set_meta("position_pixel_X1", "10")
        a1.set_meta("position_pixel_Y1", "20")
        self.assertEqual(sppasSubRip._serialize_metadata(a1), "")
        a1.set_meta("position_pixel_X2", "100")
        a1.set_meta("position_pixel_Y2", "200")
        self.assertEqual(sppasSubRip._serialize_metadata(a1), " X1:10 X2:100 Y1:20 Y2:200")

    # -----------------------------------------------------------------

    def test_write(self):
        """Test of writing a SRT file: silences are not written."""

        txt = sppasSubRip()
        txt.set(create_transcription_with_silence())
        output = os.path.join(TEMP, "sample.srt")
        txt.write(output)

        with open(output, "r", encoding="utf-8", newline="") as fp:
            content = fp.read()

        self.assertTrue("1\n00:00:01,000 --> 00:00:03,500\nLorem ipsum\n" in content)
        self.assertTrue("2\n00:00:05,000 --> 00:00:07,000\ndolor sit amet\n" in content)
        self.assertFalse("#" in content)

    # -----------------------------------------------------------------

    def test_position(self):
        """Test the position on screen, at the end of the timestamps line."""

        text = "1\n00:00:01,000 --> 00:00:02,000 X1:63 X2:223 Y1:43 Y2:58\nLorem\n"
        trs = read_text("srt", text)
        self.assertEqual([["Lorem"]], get_texts(trs[0]))
        self.assertEqual("63", trs[0][0].get_meta("position_pixel_X1"))
        self.assertEqual("223", trs[0][0].get_meta("position_pixel_X2"))
        self.assertEqual("43", trs[0][0].get_meta("position_pixel_Y1"))
        self.assertEqual("58", trs[0][0].get_meta("position_pixel_Y2"))
        self.assertEqual(text, write_file("srt", trs))

        # something else than a position after the timestamps
        for end in ("Lorem", "X1:63", "X1:63 Lorem"):
            with self.assertRaises(ValueError):
                read_text("srt", "1\n00:00:01,000 --> 00:00:02,000 " + end + "\nLorem\n")

    # -----------------------------------------------------------------

    def test_text_like_position(self):
        """Test a text in which there are the names of coordinates."""

        for text in ("les points X1 et Y1", "X1:3", "voir X1:3 Y1:4"):
            trs = read_text("srt", "1\n00:00:01,000 --> 00:00:02,000\n" + text + "\n")
            self.assertEqual([[text]], get_texts(trs[0]))
            self.assertFalse(trs[0][0].is_meta_key("position_pixel_X1"))

    # -----------------------------------------------------------------

    def test_font(self):
        """Test the font tag: removed with its attributes."""

        for tag in ("<font>", '<font color="#ff0000">', '<FONT COLOR="red" SIZE="3">'):
            trs = read_text("srt", "1\n00:00:01,000 --> 00:00:02,000\n" + tag + "Lorem</font> ipsum\n")
            self.assertEqual([["Lorem ipsum"]], get_texts(trs[0]))

        trs = read_text("srt", "1\n00:00:01,000 --> 00:00:02,000\n<fontaine>\n")
        self.assertEqual([["<fontaine>"]], get_texts(trs[0]))

    # -----------------------------------------------------------------

    def test_empty_label(self):
        """Test an empty label: no blank line inside a subtitle."""

        content = write_file("srt", create_transcription(
            (1., 2., "Lorem", "", "ipsum"), (2., 3., "", ""), (3., 4., "dolor")))
        self.assertTrue("Lorem\nipsum\n\n2\n" in content)
        self.assertEqual([["Lorem", "ipsum"], ["dolor"]], get_texts(read_text("srt", content)[0]))

    # -----------------------------------------------------------------

    def test_hours(self):
        """Test times of more than 24 hours."""

        content = write_file("srt", create_transcription((90000., 90001.5, "Lorem")))
        self.assertTrue("25:00:00,000 --> 25:00:01,500\n" in content)
        self.assertEqual([90000.], get_begins(read_text("srt", content)[0]))

    # -----------------------------------------------------------------

    def test_no_subtitle(self):
        """Test a file without subtitle."""

        for text in ("", "\n\n", "\ufeff", write_file("srt", create_transcription((1., 2., "#")))):
            trs = read_text("srt", text)
            self.assertEqual(1, len(trs))
            self.assertEqual(0, len(trs[0]))

        # not a SRT file
        with self.assertRaises(IndexError):
            read_text("srt", "Lorem ipsum\n")

    # -----------------------------------------------------------------

    def test_silence_then_speech(self):
        """Test an annotation with a silence followed by speech."""

        content = write_file("srt", create_transcription((1., 2., "#", "Lorem"), (2., 3., "#")))
        self.assertEqual([["#", "Lorem"]], get_texts(read_text("srt", content)[0]))

# ---------------------------------------------------------------------


class TestWebVTT(unittest.TestCase):
    """
    Represents a WebVTT writer.

    """
    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------

    def test_write(self):
        """Test of writing a VTT file: header, timestamps, no silence."""

        txt = sppasWebVTT()
        txt.set(create_transcription_with_silence())
        output = os.path.join(TEMP, "sample.vtt")
        txt.write(output)

        with open(output, "r", encoding="utf-8", newline="") as fp:
            content = fp.read()

        self.assertTrue(content.startswith("WEBVTT\n\n"))
        self.assertTrue("1\n00:00:01.000 --> 00:00:03.500\nLorem ipsum\n" in content)
        self.assertTrue("2\n00:00:05.000 --> 00:00:07.000\ndolor sit amet\n" in content)
        self.assertFalse("#" in content)
        self.assertFalse("," in content)

    # -----------------------------------------------------------------

    def test_escape(self):
        """Test the characters which are forbidden in a cue text."""

        content = write_file("vtt", create_transcription(
            (1., 2., "AT&T a<b"), (3., 4., "x --> y"), (5., 6., "&lt;")))
        self.assertTrue("\nAT&amp;T a&lt;b\n" in content)
        self.assertTrue("\nx --&gt; y\n" in content)
        self.assertTrue("\n&amp;lt;\n" in content)
        self.assertEqual(3, content.count("-->"))

    # -----------------------------------------------------------------

    def test_hours_and_silence(self):
        """Test more than 24 hours, and a silence followed by speech."""

        content = write_file("vtt", create_transcription((90000., 90001.5, "#", "Lorem")))
        self.assertTrue("25:00:00.000 --> 25:00:01.500\n# Lorem\n" in content)

# ---------------------------------------------------------------------


class TestSubViewer(unittest.TestCase):
    """
    Represents a SubViewer reader/writer.

    """
    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------

    def test_read(self):
        """Test of reading a SUB sample file."""

        txt = sppasSubViewer()
        txt.read(os.path.join(DATA, "sample.sub"))
        self.assertEqual(txt.get_meta('annotator_name'), "FK")

        self.assertEqual(1, len(txt))
        self.assertEqual(6, len(txt[0]))
        self.assertEqual(sppasPoint(22.5), txt[0].get_first_point())
        self.assertEqual(sppasPoint(34.80), txt[0].get_last_point())
        self.assertFalse("[br]" in txt[0][0].get_labels()[0].get_best().get_content())
        self.assertTrue("Lorem ipsum dolor sit amet" in txt[0][0].get_labels()[0].get_best().get_content())
        self.assertTrue("consectetur adipiscing elit" in txt[0][0].get_labels()[1].get_best().get_content())

        self.assertTrue("Lorem ipsum dolor sit amet" in txt[0][0].get_labels()[0].get_best().get_content())
        self.assertTrue("consectetur adipiscing elit" in txt[0][0].get_labels()[1].get_best().get_content())

    # -----------------------------------------------------------------

    def test_serialize_header(self):
        """Test metadata -> header."""

        txt = sppasSubViewer()
        header = txt._serialize_header()
        self.assertEqual(len(header.split('\n')), 14)

    # -----------------------------------------------------------------

    def test_header(self):
        """Test header -> metadata -> header."""

        trs = read_text("sub", "[INFORMATION]\n[TITLE]Lorem\n[AUTHOR]FK\n[PRG]gedit\n[FILEPATH]/extdata\n"
                               "[DELAY]5\n[END INFORMATION]\n[SUBTITLE]\n\n00:00:01.00,00:00:02.00\nLorem\n")
        self.assertEqual("gedit", trs.get_meta("prg_editor_name"))
        self.assertEqual("/extdata", trs.get_meta("file_path"))
        self.assertEqual("5", trs.get_meta("media_shift_delay"))

        content = write_file("sub", trs)
        self.assertTrue("\n[PRG]gedit\n[FILEPATH]/extdata\n[DELAY]5\n" in content)

        # no path in the header: the one of the file is not lost
        trs = read_text("sub", "[INFORMATION]\n[FILEPATH]\n[END INFORMATION]\n\n00:00:01.00,00:00:02.00\nLorem\n")
        self.assertEqual(TEMP, trs.get_meta("file_path"))

    # -----------------------------------------------------------------

    def test_decimals(self):
        """Test the times: the precision is the hundredth of a second."""

        content = write_file("sub", create_transcription((1.234, 2.567, "Lorem"), (90000., 90001.5, "ipsum")))
        self.assertTrue("\n00:00:01.23,00:00:02.57\nLorem\n" in content)
        self.assertTrue("\n25:00:00.00,25:00:01.50\nipsum\n" in content)
        self.assertEqual([1.23, 90000.], get_begins(read_text("sub", content)[0]))

        # the times with 3 decimals can still be read
        trs = read_text("sub", "00:00:01.230,00:00:02.570\nLorem\n")
        self.assertEqual([1.23], get_begins(trs[0]))

    # -----------------------------------------------------------------

    def test_no_subtitle(self):
        """Test a file without subtitle."""

        for text in ("", "\n\n", "\ufeff", write_file("sub", create_transcription((1., 2., "#")))):
            trs = read_text("sub", text)
            self.assertEqual(1, len(trs))
            self.assertEqual(0, len(trs[0]))

        # not a SubViewer file
        for text in ("{0}{25}Lorem\n", "Lorem ipsum\n", "[00:12.00]Lorem\n"):
            with self.assertRaises(IndexError):
                read_text("sub", text)

    # -----------------------------------------------------------------

    def test_silence_then_speech(self):
        """Test an annotation with a silence followed by speech."""

        content = write_file("sub", create_transcription((1., 2., "#", "Lorem"), (2., 3., "#")))
        self.assertEqual([["#", "Lorem"]], get_texts(read_text("sub", content)[0]))

    # -----------------------------------------------------------------

    def test_write(self):
        """Test of writing a SUB file: silences are not written."""

        txt = sppasSubViewer()
        txt.set(create_transcription_with_silence())
        output = os.path.join(TEMP, "sample.sub")
        txt.write(output)

        with open(output, "r", encoding="utf-8", newline="") as fp:
            content = fp.read()

        self.assertTrue("00:00:01.00,00:00:03.50\nLorem ipsum\n" in content)
        self.assertTrue("00:00:05.00,00:00:07.00\ndolor sit amet\n" in content)
        self.assertFalse("#" in content)

# ---------------------------------------------------------------------


class TestLRC(unittest.TestCase):
    """
    Represents a LRC reader/writer.

    """
    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------

    def test_read(self):
        """Test of reading a LRC sample file."""

        txt = sppasLRC()
        txt.read(os.path.join(DATA, "sample.lrc"))

        self.assertEqual(txt.get_meta("lrc_artist"), "The Artist")
        self.assertEqual(txt.get_meta("lrc_title"), "The Title")

        self.assertEqual(len(txt), 2)
        self.assertEqual(txt[0].get_name(), "Transcription")
        self.assertEqual(txt[1].get_name(), "Tokens")
        self.assertEqual(len(txt[0]), 3)
        self.assertEqual(len(txt[1]), 5)

        self.assertEqual(sppasPoint(12.), txt[0].get_first_point())
        self.assertEqual(sppasPoint(23.5), txt[0].get_last_point())

        self.assertEqual("Lorem ipsum dolor sit amet",
                         " ".join(label.get_best().get_content() for label in txt[0][0].get_labels()))
        self.assertEqual("sed", txt[1][2].get_best_tag().get_content())
        self.assertEqual(sppasPoint(21.8), txt[1][3].get_lowest_localization())

    # -----------------------------------------------------------------

    def test_write(self):
        """Test of writing a LRC file: header, line and word timestamps."""

        txt = sppasLRC()
        txt.read(os.path.join(DATA, "sample.lrc"))
        output = os.path.join(TEMP, "sample.lrc")
        txt.write(output)

        with open(output, "r", encoding="utf-8", newline="") as fp:
            content = fp.read()

        self.assertTrue("[ar:The Artist]" in content)
        self.assertTrue("[ti:The Title]" in content)
        self.assertTrue("[00:12.00]Lorem ipsum dolor sit amet" in content)
        self.assertTrue("[00:17.20]consectetur adipiscing elit" in content)
        self.assertTrue("[00:21.10]<00:21.10>sed <00:21.80>do <00:22.50>eiusmod" in content)

    # -----------------------------------------------------------------

    def test_first_word(self):
        """Test a line which begins before its first word."""

        trs = read_text("lrc", "[00:00.00] <00:00.04> When <00:00.16> the <00:00.82> truth\n"
                               "[00:06.47] <00:07.67> And <00:07.94> all\n")
        self.assertEqual([["When the truth"], ["And all"]], get_texts(trs[0]))
        self.assertEqual([0.04, 7.67], get_begins(trs[0]))
        self.assertEqual([0.04, 0.16, 0.82, 7.67, 7.94], get_begins(trs[1]))

        # a word can't begin before its line
        with self.assertRaises(HierarchyAlignmentError):
            read_text("lrc", "[00:10.00]<00:08.50>Lorem <00:11.00>ipsum\n")

    # -----------------------------------------------------------------

    def test_repeated_line(self):
        """Test a line with several timestamps."""

        for tags in ("[00:21.10][00:45.10]", "[00:45.10][00:21.10]"):
            trs = read_text("lrc", "[00:12.00]Lorem\n" + tags + "refrain\n[00:30.00]ipsum\n")
            for tier in trs:
                self.assertEqual([["Lorem"], ["refrain"], ["ipsum"], ["refrain"]], get_texts(tier))
                self.assertEqual([12., 21.1, 30., 45.1], get_begins(tier))

        content = write_file("lrc", trs)
        self.assertEqual("[00:12.00]Lorem\n[00:21.10]refrain\n[00:30.00]ipsum\n[00:45.10]refrain\n",
                         content.replace("<00:12.00>", "").replace("<00:21.10>", "")
                         .replace("<00:30.00>", "").replace("<00:45.10>", ""))

    # -----------------------------------------------------------------

    def test_silence(self):
        """Test the silences: they are not lyrics."""

        content = write_file("lrc", create_transcription_with_silence())
        self.assertEqual("[00:01.00]Lorem ipsum\n[00:05.00]dolor sit amet\n", content)

        content = write_file("lrc", create_transcription((1., 2., "#", "Lorem")))
        self.assertEqual("[00:01.00]# Lorem\n", content)

        # a silence between two words
        trs = read_text("lrc", "[00:01.00]<00:01.00>Lorem <00:02.00># <00:03.00>ipsum\n")
        self.assertEqual("[00:01.00]<00:01.00>Lorem <00:03.00>ipsum\n", write_file("lrc", trs))

    # -----------------------------------------------------------------

    @staticmethod
    def __lines(trs):
        """Return the begin and the text of each line."""
        return [(ann.get_lowest_localization().get_midpoint(), ann.serialize_labels(separator=" "))
                for ann in trs.find("Transcription")]

    # -----------------------------------------------------------------

    def test_without_hundredths(self):
        """Test the timestamps of the lines without hundredths."""

        trs = read_text("lrc", "[00:01.00]un\n[00:03]deux\n[00:05.00]trois\n")
        self.assertEqual([(1., "un"), (3., "deux"), (5., "trois")], TestLRC.__lines(trs))

        trs = read_text("lrc", "[00:01][00:05]refrain\n[00:03]couplet\n")
        self.assertEqual([(1., "refrain"), (3., "couplet"), (5., "refrain")], TestLRC.__lines(trs))

    # -----------------------------------------------------------------

    def test_without_hundredths_ignored(self):
        """Test a line without hundredths which can't be with the other ones."""

        for line in ("[00:03]deux", "[00:02]<00:02.00>deux <00:04.00>mots"):
            with self.assertLogs(level="WARNING") as logs:
                trs = read_text("lrc", "[00:01.00]un\n[00:03.00]trois\n" + line + "\n")
            self.assertEqual(1, len([message for message in logs.output if "is ignored" in message]))
            self.assertEqual([(1., "un"), (3., "trois")], TestLRC.__lines(trs))

    # -----------------------------------------------------------------

    def test_offset(self):
        """Test the offset: the lyrics are sooner if it is positive."""

        for offset, begin in (("500", 9.5), ("+500", 9.5), ("-500", 10.5), ("0", 10.)):
            content = "[offset:" + offset + "]\n\n[00:10.00]<00:10.00>un <00:11.00>deux\n[00:12.00]trois mots\n"
            trs = read_text("lrc", content)
            self.assertEqual([(begin, "un deux"), (begin + 2., "trois mots")], TestLRC.__lines(trs))
            self.assertEqual([begin, begin + 1., begin + 2.],
                             [ann.get_lowest_localization().get_midpoint() for ann in trs.find("Tokens")])
            self.assertEqual(content, write_file("lrc", trs))

    # -----------------------------------------------------------------

    def test_offset_ignored(self):
        """Test an offset which is not a number, and one which can't be written."""

        content = "[offset:abc]\n\n[00:10.00]un mot\n"
        trs = read_text("lrc", content)
        self.assertEqual([(10., "un mot")], TestLRC.__lines(trs))
        self.assertEqual(content, write_file("lrc", trs))

        # a timestamp can't be negative
        trs = create_transcription((0.2, 1., "un"))
        trs.set_meta("lrc_offset", "-500")
        self.assertEqual("[00:00.20]un\n", write_file("lrc", trs))
