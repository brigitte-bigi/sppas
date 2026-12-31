# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.anndata.test_aio_phonedit.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the reader/writer of SPPAS for MRK files.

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

from sppas.src.utils.fileutils import sppasFileUtils

from sppas.src.anndata.anndataexc import AioNoTiersError
from sppas.src.anndata.aio.phonedit import sppasBasePhonedit
from sppas.src.anndata.aio.phonedit import sppasMRK
from sppas.src.anndata.aio.phonedit import sppasSignaix

from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annlocation import sppasLocation
from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ctrlvocab import sppasCtrlVocab
from sppas.src.anndata.media import sppasMedia

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
TEMP = sppasFileUtils().set_random()

# ---------------------------------------------------------------------------


class TestBasePhonedit(unittest.TestCase):
    """
    Base Phonedit is mainly made of utility methods.

    """
    def test_members(self):
        txt = sppasBasePhonedit()
        self.assertTrue(txt.multi_tiers_support())
        self.assertFalse(txt.no_tiers_support())
        self.assertTrue(txt.empty_tier_support())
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

# ---------------------------------------------------------------------------


class TestMRK(unittest.TestCase):
    """
    Test reader/writer of MRK files.

    """
    def test_detect(self):
        """Test the file format detection method."""

        for filename in os.listdir(DATA):
            f = os.path.join(DATA, filename)
            if filename.endswith('.mrk'):
                self.assertTrue(sppasMRK.detect(f))
            else:
                self.assertFalse(sppasMRK.detect(f))

    # -----------------------------------------------------------------

    def test_make_point(self):
        """Convert data into the appropriate digit type, or not."""

        self.assertEqual(sppasPoint(3., 0.0005), sppasMRK.make_point("3000."))
        self.assertEqual(sppasPoint(3., 0.0005), sppasMRK.make_point("3000."))
        self.assertEqual(sppasPoint(3), sppasMRK.make_point("3000"))
        with self.assertRaises(TypeError):
            sppasMRK.make_point("3a")

    # -----------------------------------------------------------------

    def test_write_read_unsupported(self):
        """MRK holds in a tier what it can't hold otherwise."""
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)
        output = os.path.join(TEMP, "sample-unsupported.mrk")

        trs = sppasMRK("sample")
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

        txt = sppasMRK()
        txt.read(output)
        shutil.rmtree(TEMP)

        self.assertEqual(1, len(txt))
        # MRK can't hold a whitespace in such a tier: it is an underscore
        self.assertEqual("Brigitte_Bigi", txt.get_meta("annotator_name"))
        tier = txt.find("phonemes")
        self.assertEqual("phones", tier.get_ctrl_vocab().get_name())
        self.assertTrue(tier.get_ctrl_vocab().contains(sppasTag("a")))
        self.assertEqual("sample.wav", tier.get_media().get_filename())
        self.assertEqual("audio/wav", tier.get_media().get_mime_type())

    # -----------------------------------------------------------------

    def test_read(self):
        """Sample mrk."""

        mrk = sppasMRK()
        mrk.read(os.path.join(DATA, "sample.mrk"))
        self.assertEqual(len(mrk), 2)
        self.assertEqual(len(mrk.get_media_list()), 0)
        self.assertEqual(mrk[0].get_name(), u("transcription"))
        self.assertEqual(mrk[1].get_name(), u("ipus"))
        self.assertEqual(len(mrk[0]), 11)
        self.assertEqual(len(mrk[1]), 11)
        for i, ann in enumerate(mrk[1]):
            if i % 2:
                ipu_index = int(i/2) + 1
                self.assertEqual(ann.get_labels()[0].get_best().get_content(),
                                 u("ipu_"+str(ipu_index)))
            else:
                self.assertEqual(ann.get_labels()[0].get_best().get_content(),
                                 u("#"))

    # -----------------------------------------------------------------

    @staticmethod
    def __read(content):
        """Return the MRK of a file with the given content."""
        os.mkdir(TEMP)
        try:
            filename = os.path.join(TEMP, "sample.mrk")
            with open(filename, "w", encoding="iso-8859-1") as fd:
                fd.write(content)
            mrk = sppasMRK()
            mrk.read(filename)
            return mrk
        finally:
            shutil.rmtree(TEMP)

    # -----------------------------------------------------------------

    @staticmethod
    def __write_read(mrk):
        """Return the MRK of the file written by the given one."""
        os.mkdir(TEMP)
        try:
            filename = os.path.join(TEMP, "sample.mrk")
            mrk.write(filename)
            other = sppasMRK()
            other.read(filename)
            return other
        finally:
            shutil.rmtree(TEMP)

    # -----------------------------------------------------------------

    def test_percent(self):
        """The character % of a label is not an interpolation."""
        for text in ("50%", "%(a)s", "%%"):
            mrk = sppasMRK()
            mrk.create_tier("tier").create_annotation(
                sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
                sppasLabel(sppasTag(text)))
            self.assertEqual(text, TestMRK.__write_read(mrk)[0][0].serialize_labels())

    # -----------------------------------------------------------------

    def test_single_point(self):
        """A single point is enough to write what MRK can't hold."""
        mrk = sppasMRK()
        mrk.set_meta("annotator_name", "me")
        mrk.create_tier("tier").create_annotation(sppasLocation(sppasPoint(1.)), sppasLabel(sppasTag("a")))
        other = TestMRK.__write_read(mrk)
        self.assertEqual(1, len(other))
        self.assertEqual(1, len(other[0]))
        self.assertTrue(other[0].is_point())
        self.assertEqual("me", other.get_meta("annotator_name"))

    # -----------------------------------------------------------------

    def test_refused_character(self):
        """The transcription is not modified if it can't be written."""
        mrk = sppasMRK()
        mrk.set_meta("annotator_name", "me")
        mrk.create_tier("tier").create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
            sppasLabel(sppasTag("\u0283")))
        with self.assertRaises(UnicodeError):
            TestMRK.__write_read(mrk)
        self.assertEqual(["tier"], [tier.get_name() for tier in mrk])

    # -----------------------------------------------------------------

    def test_points_and_intervals(self):
        """A level with both points and intervals is read in two tiers."""
        mrk = TestMRK.__read(
            '[DSC_LEVEL_AA]\nDSC_LEVEL_NAME="tone"\n'
            '[DSC_LEVEL_AB]\nDSC_LEVEL_NAME="word"\n'
            '[LBL_LEVEL_AA]\n'
            'LBL_LEVEL_AA_000000= "a" 0.0 1000.0\n'
            'LBL_LEVEL_AA_000001= "b" 1500.0 1500.0\n'
            'LBL_LEVEL_AA_000002= "c" 2000.0 3000.0\n'
            '[LBL_LEVEL_AB]\n'
            'LBL_LEVEL_AB_000000= "d" 0.0 1000.0\n')
        for trs in (mrk, TestMRK.__write_read(mrk)):
            self.assertEqual(["toneIntervals", "word", "tonePoints"], [tier.get_name() for tier in trs])
            self.assertEqual(["a", "c"], [ann.serialize_labels() for ann in trs[0]])
            self.assertEqual(["d"], [ann.serialize_labels() for ann in trs[1]])
            self.assertEqual(["b"], [ann.serialize_labels() for ann in trs[2]])
            self.assertTrue(trs[0].is_interval())
            self.assertTrue(trs[2].is_point())
            self.assertEqual(1.5, trs[2][0].get_lowest_localization().get_midpoint())

# ---------------------------------------------------------------------------


class TestSignaix(unittest.TestCase):
    """
    Test reader/writer of MRK files.

    """
    def test_detect(self):
        """Test the file format detection method."""

        for filename in os.listdir(DATA):
            f = os.path.join(DATA, filename)
            if filename.endswith('.hz'):
                self.assertTrue(sppasSignaix.detect(f))
            else:
                self.assertFalse(sppasSignaix.detect(f))

    # -----------------------------------------------------------------------

    def test_members(self):

            txt = sppasSignaix()
            self.assertFalse(txt.multi_tiers_support())
            self.assertFalse(txt.no_tiers_support())
            self.assertFalse(txt.empty_tier_support())
            self.assertFalse(txt.metadata_support())
            self.assertFalse(txt.comments_support())
            self.assertFalse(txt.ctrl_vocab_support())
            self.assertFalse(txt.media_support())
            self.assertFalse(txt.hierarchy_support())
            self.assertTrue(txt.point_support())
            self.assertFalse(txt.interval_support())
            self.assertFalse(txt.disjoint_support())
            self.assertFalse(txt.alternative_localization_support())
            self.assertFalse(txt.alternative_tag_support())
            self.assertFalse(txt.radius_support())
            self.assertFalse(txt.gaps_support())
            self.assertFalse(txt.overlaps_support())

    # -----------------------------------------------------------------------

    def test_read(self):
        """Test file reader."""

        hz = sppasSignaix()
        hz.read(os.path.join(DATA, "sample.hz"))
        self.assertEqual(len(hz), 1)
        self.assertEqual(len(hz.get_media_list()), 0)
        self.assertEqual(hz[0].get_name(), u("PitchHz"))
        self.assertTrue(hz[0].is_point())
        self.assertTrue(hz[0].is_float())

    # -----------------------------------------------------------------------

    def test_to_pitch_tier(self):
        """Test the conversion to a tier like the one of a PitchTier."""

        hz = sppasSignaix()
        with self.assertRaises(AioNoTiersError):
            hz.to_pitch_tier()

        hz.read(os.path.join(DATA, "sample.hz"))
        nb_values = len(hz[0])
        tier = hz.to_pitch_tier()
        self.assertEqual("PitchTier", tier.get_name())

        # The values without pitch are not converted, all the others are
        expected = list()
        for ann in hz[0]:
            value = ann.get_best_tag().get_typed_content()
            if value != 0.:
                time = ann.get_lowest_localization().get_midpoint()
                expected.append((round(time, 3), value))
        converted = list()
        for ann in tier:
            time = ann.get_lowest_localization().get_midpoint()
            converted.append((time, ann.get_best_tag().get_typed_content()))
        self.assertGreater(len(expected), 0)
        self.assertLess(len(expected), nb_values)
        self.assertEqual(expected, converted)

        # The tier of the file is not modified
        self.assertEqual(1, len(hz))
        self.assertEqual(nb_values, len(hz[0]))
