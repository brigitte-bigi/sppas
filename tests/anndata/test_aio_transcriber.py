# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.anndata.test_aio_transcriber.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the reader of SPPAS for Transcriber files.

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
import xml.etree.cElementTree as ET

from sppas.src.anndata.aio.transcriber import sppasTRS
from sppas.src.anndata.aio.readwrite import sppasTrsRW
from sppas.src.anndata.aio.aioutils import serialize_labels
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annlocation import sppasLocation
from sppas.src.anndata.transcription import sppasTranscription
from sppas.src.utils.fileutils import sppasFileUtils

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
TEMP = sppasFileUtils().set_random()

# ---------------------------------------------------------------------------


class TestTranscriber(unittest.TestCase):
    """
    Base text is mainly made of utility methods.

    """
    def test_members(self):
        txt = sppasTRS()
        self.assertTrue(txt.multi_tiers_support())
        self.assertFalse(txt.no_tiers_support())
        self.assertFalse(txt.empty_tier_support())
        self.assertTrue(txt.metadata_support())
        self.assertFalse(txt.comments_support())
        self.assertFalse(txt.ctrl_vocab_support())
        self.assertTrue(txt.media_support())
        self.assertTrue(txt.hierarchy_support())
        self.assertFalse(txt.point_support())
        self.assertTrue(txt.interval_support())
        self.assertFalse(txt.disjoint_support())
        self.assertFalse(txt.alternative_localization_support())
        self.assertFalse(txt.alternative_tag_support())
        self.assertFalse(txt.radius_support())
        self.assertFalse(txt.gaps_support())
        self.assertFalse(txt.overlaps_support())

    # -----------------------------------------------------------------

    def test_make_point(self):
        """Convert data into the appropriate digit type, or not."""

        self.assertEqual(sppasPoint(3., 0.005), sppasTRS.make_point("3.0"))
        self.assertEqual(sppasPoint(3., 0.005), sppasTRS.make_point("3."))
        self.assertEqual(sppasPoint(3., 0.005), sppasTRS.make_point("3"))
        with self.assertRaises(TypeError):
            sppasTRS.make_point("3a")

    # -----------------------------------------------------------------

    def test_parse_metadata(self):
        """Test metadata."""

        # All attributes filled
        trs_attribs = '<Trans scribe="Alice" ' \
                      'audio_filename="ESLO2_ENT_6" ' \
                      'version="28" ' \
                      'version_date="101129" ' \
                      'xml:lang = "fr" ' \
                      'elapsed_time="29" >' \
                      '<Episode></Episode>' \
                      '</Trans>'
        root = ET.fromstring(trs_attribs)
        trs = sppasTRS()
        trs._parse_metadata(root)
        # audio_filename ( --> Media)
        self.assertEqual(len(trs.get_media_list()), 1)
        # annotator
        self.assertTrue(trs.is_meta_key('annotator_name'))
        self.assertEqual(trs.get_meta('annotator_name'), "Alice")
        # version/date
        self.assertTrue(trs.is_meta_key('annotator_version'))
        self.assertEqual(trs.get_meta('annotator_version'), "28")
        self.assertTrue(trs.is_meta_key('annotator_version_date'))
        self.assertEqual(trs.get_meta('annotator_version_date'), "101129")
        # elapsed_time: not extracted
        self.assertFalse(trs.is_meta_key('elapsed_time'))

        # No attribute filled
        trs_attribs = '<Trans scribe="Alice"> '\
                      '</Trans>'
        root = ET.fromstring(trs_attribs)
        trs = sppasTRS()
        trs._parse_metadata(root)

    # -----------------------------------------------------------------

    def test_parse_speakers(self):
        """Test speakers."""

        spks = '<Speakers> <Speaker ' \
               'id = "spk1" ' \
               'name = "ch_NS3" ' \
               'check = "no" ' \
               'dialect = "native" ' \
               'accent = "" ' \
               'scope = "local" /> <Speaker ' \
               'id = "spk2" ' \
               'name = "OS6" ' \
               'check = "no" ' \
               'dialect = "native" ' \
               'accent = "" ' \
               'scope = "local" /> </Speakers>'

        root = ET.fromstring(spks)
        trs = sppasTRS()
        trs._parse_speakers(root)

        self.assertEqual(len(trs), 2)
        self.assertEqual(len(trs[0]), 0)
        self.assertEqual(len(trs[1]), 0)
        self.assertEqual(trs[0].get_name(), "Trans-spk1")
        self.assertEqual(trs[1].get_name(), "Trans-spk2")

        self.assertEqual(trs[0].get_meta('speaker_name'), "ch_NS3")
        self.assertEqual(trs[1].get_meta('speaker_name'), "OS6")
        self.assertEqual(trs[0].get_meta('speaker_check'), "no")
        self.assertEqual(trs[0].get_meta('speaker_dialect'), "native")
        self.assertEqual(trs[0].get_meta('speaker_accent'), "")
        self.assertEqual(trs[0].get_meta('speaker_scope'), "local")

    # -----------------------------------------------------------------

    def test_parse_topics(self):
        """Test Topics."""

        topics = '<Topics> '\
                 '<Topic id="to1" desc="S14"/> ' \
                 '<Topic id="to2" /> ' \
                 '</Topics>'

        root = ET.fromstring(topics)
        trs = sppasTRS()
        topics = trs.create_tier('Topics')
        sppasTRS._parse_topics(root, topics)

        ctrl = trs.get_ctrl_vocab_from_name("topics")
        self.assertEqual(topics.get_ctrl_vocab(), ctrl)
        self.assertTrue(ctrl.contains(sppasTag("to1")))
        self.assertTrue(ctrl.contains(sppasTag("to2")))
        self.assertFalse(ctrl.contains(sppasTag("to3")))
        self.assertEqual(ctrl.get_tag_description(sppasTag("to1")), "S14")
        self.assertEqual(ctrl.get_tag_description(sppasTag("to2")), "")

    # -----------------------------------------------------------------

    def test_parse_section(self):
        """Test Section."""

        sections = '<Episode> ' \
                   ' <Section type="report" startTime="0" endTime="32.114" topic="to1"> </Section>' \
                   ' <Section type="nontrans" startTime="34.736" endTime="39.609"> </Section>' \
                   ' <Section type="report" startTime="103.202" endTime="157.738"> </Section>' \
                   ' <Section type="filler" startTime="9.609" endTime="10.790"> </Section>' \
                   '</Episode> '

        root = ET.fromstring(sections)
        trs = sppasTRS()
        topics = trs.create_tier('Topics')
        sections = trs.create_tier('Sections')
        for section_root in root.iter('Section'):
            trs._parse_section_attributes(section_root, sections)

        self.assertEqual(len(trs), 2)
        self.assertIsNotNone(topics)
        self.assertTrue(len(topics), 1)
        self.assertTrue(len(sections), 4)

    # -----------------------------------------------------------------

    def test_parse_turn_attributes(self):
        """Test Turn."""

        turns = '<Section type="report" startTime="0" endTime="32.114" topic="to1"> ' \
                '<Turn speaker="spk1 spk2" startTime="0.000" endTime="0.387"> </Turn> '\
                '<Turn startTime="4.736" endTime="9.609" ' \
                ' mode="spontaneous" ' \
                ' fidelity="medium" ' \
                ' channel="studio"> </Turn> ' \
                '<Turn speaker="spk2" startTime="18.909" endTime="31.568"> </Turn> ' \
                '</Section>'

        root = ET.fromstring(turns)
        trs = sppasTRS()
        trs.create_tier('Trans-spk1')
        trs.create_tier('Trans-spk2')
        trs.create_tier('Topics')
        trs.create_tier('Turns')
        for turn_root in root.iter('Turn'):
            trs._parse_turn_attributes(turn_root)

        self.assertEqual(len(trs), 7)
        tier = trs.find('TurnChannel')
        self.assertIsNotNone(tier)
        self.assertEqual(len(tier), 1)
        self.assertEqual(tier[0].get_location(),
                         sppasLocation(sppasInterval(
                             sppasPoint(4.736, 0.005),
                             sppasPoint(9.609, 0.005))),
                         sppasLabel(sppasTag("studio")))
        tier = trs.find('TurnRecordingQuality')
        self.assertIsNotNone(tier)
        self.assertEqual(len(tier), 1)
        self.assertEqual(tier[0].get_location(),
                         sppasLocation(sppasInterval(
                             sppasPoint(4.736, 0.005),
                             sppasPoint(9.609, 0.005))),
                         sppasLabel(sppasTag("medium")))
        tier = trs.find('TurnElocutionMode')
        self.assertIsNotNone(tier)
        self.assertEqual(len(tier), 1)
        self.assertEqual(tier[0].get_location(),
                         sppasLocation(sppasInterval(
                             sppasPoint(4.736, 0.005),
                             sppasPoint(9.609, 0.005))),
                         sppasLabel(sppasTag("spontaneous")))

    # -----------------------------------------------------------------

    def test_parse_turn_emptied(self):
        """Test Turn."""

        turns = '<Section type="report" startTime="0" endTime="32.114" topic="to1"> ' \
                '<Turn speaker="spk1 spk2" startTime="0.000" endTime="0.387"> </Turn> '\
                '<Turn startTime="4.736" endTime="9.609" ' \
                ' mode="spontaneous" ' \
                ' fidelity="medium" ' \
                ' channel="studio"> </Turn> ' \
                '<Turn speaker="spk2" startTime="18.909" endTime="31.568"> </Turn> ' \
                '</Section>'

        root = ET.fromstring(turns)
        trs = sppasTRS()
        trs.create_tier('Trans-spk1')
        trs.create_tier('Trans-spk2')
        trs.create_tier('Topics')
        turns = trs.create_tier('Turns')
        for turn_root in root.iter('Turn'):
            trs._parse_turn(turn_root)

        self.assertEqual(len(turns), 3)

    # -----------------------------------------------------------------

    def test_parse_turn_filled(self):
        """Test Turn."""

        turns = '<Section type="report" startTime="0" endTime="32.114" topic="to1"> ' \
                '<Turn speaker="spk1 spk2" startTime="0.000" endTime="0.387"> </Turn> '\
                '<Turn startTime="4.736" endTime="9.609" ' \
                ' mode="spontaneous" ' \
                ' fidelity="medium" ' \
                ' channel="studio"> </Turn> ' \
                '<Turn speaker="spk2" startTime="18.909" endTime="31.568"> </Turn> ' \
                '</Section>'

        root = ET.fromstring(turns)
        trs = sppasTRS()

    # -----------------------------------------------------------------

    def test_read_demo(self):
        """Demo in the transcriber package ."""

        trs = sppasTRS()
        trs.read(os.path.join(DATA, "sample-demo.trs"))

        # One episode in the example
        episodes = trs.find('Episodes')
        self.assertIsNotNone(episodes)
        self.assertEqual(len(episodes), 1)

        # One topic
        topics = trs.find('Topics')
        self.assertIsNotNone(topics)
        self.assertEqual(len(topics), 1)

        # Four sections
        sections = trs.find('Sections')
        self.assertIsNotNone(sections)
        self.assertEqual(len(sections), 4)

        # Five turns
        turns = trs.find('Turns')
        self.assertIsNotNone(turns)
        self.assertEqual(len(turns), 5)

        # Spk1
        spk1 = trs.find('Trans-sp1')
        self.assertEqual(len(spk1), 9)

        # Spk2
        spk2 = trs.find('Trans-sp2')
        self.assertEqual(len(spk2), 2)

        # No speaker
        spk0 = trs.find('Trans-NoSpeaker')
        self.assertEqual(len(spk0), 1)

    # -----------------------------------------------------------------

    def test_read_example(self):
        """Real-life file."""

        trs = sppasTRS()
        trs.read(os.path.join(DATA, "20000410_0930_1030_rfi_fm_dga.trs"))

        # One episode in the example
        episodes = trs.find('Episodes')
        self.assertIsNotNone(episodes)
        self.assertEqual(len(episodes), 1)

        # topic
        topics = trs.find('Topics')
        self.assertIsNotNone(topics)
        self.assertEqual(len(topics), 8)

        # sections
        sections = trs.find('Sections')
        self.assertIsNotNone(sections)
        self.assertEqual(len(sections), 15)

        # turns
        turns = trs.find('Turns')
        self.assertIsNotNone(turns)
        self.assertEqual(len(turns), 208)

        # No speaker
        spk0 = trs.find('Trans-NoSpeaker')
        self.assertEqual(len(spk0), 26)

# ---------------------------------------------------------------------------


class TestTranscriberFiles(unittest.TestCase):
    """Read the turns of TRS files."""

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
        with open(filename, "w", encoding="iso-8859-1", newline="") as fp:
            fp.write(content)
        return sppasTrsRW(filename).read()

    # -----------------------------------------------------------------------

    @staticmethod
    def _content(tier):
        """Return the list of (begin, end, labels) of a tier."""
        return [(ann.get_lowest_localization().get_midpoint(),
                 ann.get_highest_localization().get_midpoint(),
                 serialize_labels(ann.get_labels(), separator=" ")) for ann in tier]

    # -----------------------------------------------------------------------

    def _read_turns(self, turns):
        """Return the content of the tiers of the transcription, by name."""
        trs = self._read(
            '<?xml version="1.0" encoding="ISO-8859-1"?>\n<!DOCTYPE Trans SYSTEM "trans-14.dtd">\n'
            '<Trans audio_filename="x"><Speakers><Speaker id="spk1" name="A"/><Speaker id="spk2" name="B"/></Speakers>'
            '<Episode><Section type="report" startTime="0" endTime="10">' + turns + '</Section></Episode></Trans>',
            "trs")
        return dict((tier.get_name(), self._content(tier)) for tier in trs if tier.get_name().startswith("Trans"))

    # -----------------------------------------------------------------------

    def test_detect_doctype(self):
        """A TRS file is detected with the 2nd line."""
        self.assertTrue(sppasTRS.detect(os.path.join(DATA, "sample-demo.trs")))

    # -----------------------------------------------------------------------

    def test_two_speakers(self):
        """The text of each speaker is in its tier, for all the Sync."""
        tiers = self._read_turns(
            '<Turn speaker="spk1 spk2" startTime="0" endTime="10"><Sync time="0"/>\n'
            '<Event desc="rire" type="noise" extent="instantaneous"/>\n'
            '<Who nb="1"/>\nun\n<Who nb="2"/>\ndeux\n<Sync time="5"/>\n'
            '<Who nb="1"/>\ntrois\n<Who nb="2"/>\nquatre\n</Turn>')
        self.assertEqual([(0., 5., "un"), (5., 10., "trois")], tiers["Trans-spk1"])
        self.assertEqual([(0., 5., "deux"), (5., 10., "quatre")], tiers["Trans-spk2"])

    # -----------------------------------------------------------------------

    def test_accepted_turns(self):
        """An undeclared speaker, an Event without Sync, and a Sync at the end of a Turn are read."""
        tiers = self._read_turns('<Turn speaker="spk9" startTime="0" endTime="10"><Sync time="0"/>un</Turn>')
        self.assertEqual([(0., 10., "un")], tiers["Trans-spk9"])

        tiers = self._read_turns('<Turn speaker="spk1" startTime="0" endTime="10">'
                                 '<Event desc="rire" type="noise" extent="instantaneous"/>\nbonjour</Turn>')
        self.assertEqual(1, len(tiers["Trans-spk1"]))
        self.assertTrue("bonjour" in tiers["Trans-spk1"][0][2])

        tiers = self._read_turns('<Turn speaker="spk1" startTime="0" endTime="10">'
                                 '<Sync time="0"/>un<Sync time="10"/></Turn>')
        self.assertEqual([(0., 10., "un")], tiers["Trans-spk1"])

    # -----------------------------------------------------------------------

    def test_text_is_read_once(self):
        """The text after a Sync is not repeated if there is no whitespace between the elements."""
        tiers = self._read_turns('<Turn speaker="spk1" startTime="0" endTime="10">'
                                 '<Sync time="0"/>bonjour<Sync time="5"/>salut</Turn>')
        self.assertEqual([(0., 5., "bonjour"), (5., 10., "salut")], tiers["Trans-spk1"])
