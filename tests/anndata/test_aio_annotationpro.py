# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.anndata.test_aio_annotationpro.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the reader/writer for AnnotationPro files.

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
import tempfile
from datetime import datetime
import xml.etree.cElementTree as ET

from sppas.src.anndata.aio.annotationpro import sppasANTX
from sppas.src.anndata.aio.annotationpro import sppasANT
from sppas.src.anndata.aio.annotationpro import rgb_to_color
from sppas.src.anndata.aio.annotationpro import color_to_rgb
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlocation import sppasDisjoint
from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlocation import sppasLocation
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.tier import sppasTier
from sppas.src.anndata.media import sppasMedia
from sppas.src.utils.fileutils import sppasFileUtils

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestANTX(unittest.TestCase):
    """
    Test reader of ANTX files.

    """
    def test_detect(self):
        """Test the file format detection method."""

        for filename in os.listdir(DATA):
            f = os.path.join(DATA, filename)
            if filename.endswith(sppasANTX().default_extension):
                self.assertTrue(sppasANTX.detect(f))
            else:
                self.assertFalse(sppasANTX.detect(f))

    # -----------------------------------------------------------------------

    def test_members(self):
        txt = sppasANTX()
        self.assertTrue(txt.multi_tiers_support())
        self.assertTrue(txt.no_tiers_support())
        self.assertTrue(txt.empty_tier_support())
        self.assertTrue(txt.metadata_support())
        self.assertFalse(txt.comments_support())
        self.assertFalse(txt.ctrl_vocab_support())
        self.assertTrue(txt.media_support())
        self.assertFalse(txt.hierarchy_support())
        self.assertFalse(txt.point_support())
        self.assertTrue(txt.interval_support())
        self.assertFalse(txt.disjoint_support())
        self.assertFalse(txt.alternative_localization_support())
        self.assertFalse(txt.alternative_tag_support())
        self.assertFalse(txt.radius_support())
        self.assertTrue(txt.gaps_support())
        self.assertFalse(txt.overlaps_support())

    # -----------------------------------------------------------------------

    def test_make_point(self):
        """Convert data into the appropriate digit type, or not."""

        self.assertEqual(sppasPoint(3., 0.005), sppasANTX.make_point("132300"))
        with self.assertRaises(TypeError):
            sppasANTX.make_point("3a")
        with self.assertRaises(TypeError):
            sppasANTX.make_point("3.")

    # -----------------------------------------------------------------------

    def test_configuration(self):
        """'sppasAppConfig' <-> metadata."""

        root = ET.Element('AnnotationSystemDataSet')
        root.set('xmlns', 'http://tempuri.org/AnnotationSystemDataSet.xsd')
        antx = sppasANTX()

        # Format antx: from antx.metadata (or default value) to 'sppasAppConfig
        antx._format_configuration(root)

        # Parse the tree: from 'sppasAppConfig' to antx.metadata
        for child in root.iter('sppasAppConfig'):
            antx._parse_configuration(child)

        # so, test the result!
        self.assertEqual("", antx.get_meta("Version"))  # 5
        self.assertEqual("", antx.get_meta("file_version"))  # 1
        self.assertEqual("", antx.get_meta("media_sample_rate"))  # 44100

    # -----------------------------------------------------------------------

    def test_audiofile(self):
        """'AudioFile' <-> sppasMedia."""

        root = ET.Element('AnnotationSystemDataSet')
        root.set('xmlns', 'http://tempuri.org/AnnotationSystemDataSet.xsd')
        antx = sppasANTX()
        media = sppasMedia("filename.wav")

        # Format antx: from sppasMedia() to 'AudioFile'
        sppasANTX._format_media(root, media)

        # Parse the tree: from 'AudioFile' to antx.media
        for child in root.iter('AudioFile'):
            antx._parse_audiofile(child)

        self.assertEqual(len(antx.get_media_list()), 1)
        antx_media = antx.get_media_list()[0]
        self.assertEqual(antx_media.get_filename(), media.get_filename())
        self.assertEqual(antx_media.get_mime_type(), media.get_mime_type())
        self.assertEqual('44100', antx_media.get_meta('media_sample_rate'))
        self.assertEqual('NoName', antx_media.get_meta('Name'))
        self.assertEqual('false', antx_media.get_meta('Current'))

    # -----------------------------------------------------------------------

    def test_layer(self):
        """'Layer' <-> sppasTier."""

        root = ET.Element('AnnotationSystemDataSet')
        root.set('xmlns', 'http://tempuri.org/AnnotationSystemDataSet.xsd')
        antx = sppasANTX()
        tier1 = sppasTier()
        tier2 = sppasTier()

        # Format antx: from sppasTier() to 'Layer'
        sppasANTX._format_tier(root, tier1)
        sppasANTX._format_tier(root, tier2)

        # Parse the tree: from 'Layer' to antx.tier
        for child in root.iter('Layer'):
            antx._parse_layer(child)

        self.assertEqual(len(antx), 2)
        self.assertEqual(antx[0].get_name(), tier1.get_name())
        self.assertEqual(antx[0].get_meta('id'), tier1.get_meta('id'))
        self.assertEqual(antx[1].get_name(), tier2.get_name())
        self.assertEqual(antx[1].get_meta('id'), tier2.get_meta('id'))

        elt_layer = {'CoordinateControlStyle': "0",
                     'IsLocked': "false",
                     'ShowOnSpectrogram': "false",
                     'ShowAsChart': "false",
                     'ChartMinimum': "-50",
                     'ChartMaximum': "50",
                     'ShowBoundaries': "true",
                     'IncludeInFrequency': "true",
                     'Parameter1Name': "Parameter 1",
                     'Parameter2Name': "Parameter 2",
                     'Parameter3Name': "Parameter 3",
                     'IsVisible': "true", 'FontSize': "10",
                     "tier_is_closed": "false",
                     "tier_height": "70",
                     "tier_is_selected": "false",
                     }
        for key in elt_layer:
            self.assertEqual(antx[0].get_meta(key), elt_layer[key])
            self.assertEqual(antx[1].get_meta(key), elt_layer[key])

    # -----------------------------------------------------------------------

    def test_segment(self):
        """'Segment' <-> sppasAnnotation."""

        root = ET.Element('AnnotationSystemDataSet')
        root.set('xmlns', 'http://tempuri.org/AnnotationSystemDataSet.xsd')
        antx = sppasANTX()
        pass

    # -----------------------------------------------------------------------

    def test_read(self):
        """"""
        antx = sppasANTX()
        antx.read(os.path.join(DATA, "grenelle.antx"))
        self.assertEqual(len(antx), 20)

    # -----------------------------------------------------------------------

    @staticmethod
    def __write(antx):
        """Return the root of the file written by an ANTX."""
        temp = sppasFileUtils().set_random()
        os.mkdir(temp)
        try:
            filename = os.path.join(temp, "sample.antx")
            antx.write(filename)
            return ET.parse(filename).getroot()
        finally:
            shutil.rmtree(temp)

    # -----------------------------------------------------------------------

    @staticmethod
    def __segments(root):
        """Return the start and the duration of each segment."""
        uri = "{http://tempuri.org/AnnotationSystemDataSet.xsd}"
        return [(int(segment.find(uri + "Start").text), int(segment.find(uri + "Duration").text))
                for segment in root.iter(uri + "Segment")]

    # -----------------------------------------------------------------------

    def test_colors(self):
        """A color is the same after it was read and written."""
        self.assertEqual(-16777216, rgb_to_color(0, 0, 0))
        self.assertEqual(-1, rgb_to_color(255, 255, 255))
        self.assertEqual((5, 5, 5), color_to_rgb(rgb_to_color(5, 5, 5)))
        for color in (-1, -256, -3281999, -8355172, -16777216):
            self.assertEqual(color, rgb_to_color(*color_to_rgb(color)))

    # -----------------------------------------------------------------------

    def test_colors_of_a_file(self):
        """The colors of the layers of a file don't change if it's written."""
        uri = "{http://tempuri.org/AnnotationSystemDataSet.xsd}"
        filename = os.path.join(DATA, "grenelle.antx")
        antx = sppasANTX()
        antx.read(filename)
        colors = list()
        for root in (ET.parse(filename).getroot(), TestANTX.__write(antx)):
            colors.append([(layer.find(uri + "ForeColor").text, layer.find(uri + "BackColor").text)
                           for layer in root.iter(uri + "Layer")])
        self.assertGreater(len(colors[0]), 0)
        self.assertEqual(colors[0], colors[1])

    # -----------------------------------------------------------------------

    def test_date(self):
        """The default date has the month."""
        uri = "{http://tempuri.org/AnnotationSystemDataSet.xsd}"
        before = datetime.now().replace(second=0, microsecond=0)
        antx = sppasANTX()
        antx.create_tier("tier")
        dates = [conf.find(uri + "Value").text for conf in TestANTX.__write(antx).iter(uri + "Configuration")
                 if conf.find(uri + "Key").text == "Created"]
        self.assertEqual(1, len(dates))
        date = datetime.strptime(dates[0], "%Y-%m-%d %H:%M")
        self.assertTrue(before <= date <= datetime.now())

    # -----------------------------------------------------------------------

    def test_contiguous(self):
        """The end of an annotation is the start of the next one."""
        antx = sppasANTX()
        tier = antx.create_tier("tier")
        begin = 0.
        for i in range(500):
            end = round(begin + 0.031 + (i % 7) * 0.0137, 4)
            tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                sppasLabel(sppasTag("a")))
            begin = end
        segments = TestANTX.__segments(TestANTX.__write(antx))
        self.assertEqual(500, len(segments))
        for i in range(499):
            self.assertEqual(segments[i + 1][0], segments[i][0] + segments[i][1])

    # -----------------------------------------------------------------------

    def test_disjoint(self):
        """A disjoint lasts from its first to its last bound."""
        antx = sppasANTX()
        antx.create_tier("tier").create_annotation(
            sppasLocation(sppasDisjoint([sppasInterval(sppasPoint(0.), sppasPoint(1.)),
                                         sppasInterval(sppasPoint(2.), sppasPoint(3.))])),
            sppasLabel(sppasTag("a")))
        self.assertEqual([(0, 3 * 44100)], TestANTX.__segments(TestANTX.__write(antx)))

# ---------------------------------------------------------------------------


class TestANT(unittest.TestCase):
    """
    Test reader of ANT (zipped) files.

    """
    def test_detect(self):
        """Test the file format detection method."""

        for filename in os.listdir(DATA):
            f = os.path.join(DATA, filename)
            if filename.endswith(sppasANT().default_extension):
                self.assertTrue(sppasANT.detect(f))
            else:
                self.assertFalse(sppasANT.detect(f))

    # -----------------------------------------------------------------------

    def test_members(self):
        txt = sppasANT()
        self.assertTrue(txt.multi_tiers_support())
        self.assertTrue(txt.no_tiers_support())
        self.assertTrue(txt.empty_tier_support())
        self.assertTrue(txt.metadata_support())
        self.assertFalse(txt.comments_support())
        self.assertFalse(txt.ctrl_vocab_support())
        self.assertTrue(txt.media_support())
        self.assertFalse(txt.hierarchy_support())
        self.assertFalse(txt.point_support())
        self.assertTrue(txt.interval_support())
        self.assertFalse(txt.disjoint_support())
        self.assertFalse(txt.alternative_localization_support())
        self.assertFalse(txt.alternative_tag_support())
        self.assertFalse(txt.radius_support())
        self.assertTrue(txt.gaps_support())
        self.assertFalse(txt.overlaps_support())

    # -----------------------------------------------------------------------

    def test_read(self):
        """"""
        ant = sppasANT()
        #ant.read(os.path.join(DATA, "grenelle.ant"))
        #self.assertEqual(len(ant), 20)

    # -----------------------------------------------------------------------

    def test_write_read(self):
        """A file can be written again, and no temporary file remains."""
        temp = sppasFileUtils().set_random()
        os.mkdir(temp)
        temp_dir = tempfile.tempdir
        tempfile.tempdir = temp
        try:
            filename = os.path.join(temp, "sample.ant")
            for tag in ("a", "b"):
                ant = sppasANT()
                ant.create_tier("tier").create_annotation(
                    sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
                    sppasLabel(sppasTag(tag)))
                ant.write(filename)
                self.assertEqual(["sample.ant"], os.listdir(temp))

                ant = sppasANT()
                ant.read(filename)
                self.assertEqual(tag, ant[0][0].serialize_labels())
                self.assertEqual(["sample.ant"], os.listdir(temp))
        finally:
            tempfile.tempdir = temp_dir
            shutil.rmtree(temp)
