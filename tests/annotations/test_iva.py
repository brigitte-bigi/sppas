# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_iva.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Test of IVA auto annotation.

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

from sppas.core.coreutils import IOExtensionError
from sppas.src.annotations.IVA import sppasIVA
from sppas.src.annotations.IVA import IntervalValuesAnalysis
from sppas.src.annotations.annotationsexc import EmptyInputError
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.annotationsexc import NoTierInputError
from sppas.src.anndata import sppasCtrlVocab
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation, sppasInterval, sppasPoint

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# --------------------------------------------------------------------------


class TestIVA(unittest.TestCase):

    def setUp(self):
        self.iva_items = dict()
        self.iva_items["sgmt_1"] = [0.1, 0.2, 0.3]  # deceleration
        self.iva_items["sgmt_2"] = [0.1, 0.3, 0.2]  # deceleration then acceleration
        self.iva_items["sgmt_3"] = [0.3, 0.2, 0.1]  # acceleration

    # -----------------------------------------------------------------------

    def test_iva_estimator(self):
        ts = IntervalValuesAnalysis(self.iva_items)

        self.assertEqual(len(self.iva_items), len(ts.len()))
        self.assertEqual(3, ts.len()["sgmt_1"])  # nb of occurrences of 1st segment
        self.assertEqual(3, ts.len()["sgmt_2"])
        self.assertEqual(3, ts.len()["sgmt_3"])

        self.assertEqual(0.6, ts.total()["sgmt_1"])  # total duration of 1st segment
        self.assertEqual(0.6, ts.total()["sgmt_2"])
        self.assertEqual(0.6, ts.total()["sgmt_3"])

        self.assertEqual(0.2, round(ts.mean()["sgmt_1"], 2))  # mean duration of 1st segment
        self.assertEqual(0.2, round(ts.mean()["sgmt_2"], 2))
        self.assertEqual(0.2, round(ts.mean()["sgmt_3"], 2))

        self.assertEqual(0.2, round(ts.median()["sgmt_1"], 2))  # median duration of 1st segment
        self.assertEqual(0.2, round(ts.median()["sgmt_2"], 2))
        self.assertEqual(0.2, round(ts.median()["sgmt_3"], 2))

        # stdev = sqrt(variance) ; variance = sum(value-mean)^2 / N
        # the use of N = for a population, not a sample (with N-1).
        self.assertEqual(0.0816, round(ts.stdev()["sgmt_1"], 4))  # stdev duration of tg1
        self.assertEqual(0.0816, round(ts.stdev()["sgmt_2"], 4))
        self.assertEqual(0.0816, round(ts.stdev()["sgmt_3"], 4))

        # linear regression
        self.assertEqual(0.1, round(ts.intercept_slope()["sgmt_1"][0], 2))  # intercept
        self.assertEqual(0.1, round(ts.intercept_slope()["sgmt_1"][1], 2))  # slope
        self.assertEqual(0.15, round(ts.intercept_slope()["sgmt_2"][0], 2))
        self.assertEqual(0.05, round(ts.intercept_slope()["sgmt_2"][1], 2))
        self.assertEqual(0.3, round(ts.intercept_slope()["sgmt_3"][0], 2))
        self.assertEqual(-0.1, round(ts.intercept_slope()["sgmt_3"][1], 2))

    # -----------------------------------------------------------------------

    def test_tier_iva(self):
        tier = sppasTier("tier")
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(0., 0.), sppasPoint(1., 0.0))),
                               sppasLabel(sppasTag('#')))
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(1., 0.), sppasPoint(2., 0.01))),
                               sppasLabel(sppasTag('toto')))
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(3., 0.01), sppasPoint(4., 0.01))),
                               sppasLabel(sppasTag('titi')))
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(4., 0.01), sppasPoint(5., 0.01))))
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(5., 0.01), sppasPoint(6.5, 0.005))),
                               sppasLabel(sppasTag('toto')))
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(6.5, 0.005), sppasPoint(9.5, 0.))),
                               sppasLabel(sppasTag('toto')))

        tier_values = sppasTier("PitchTier")
        tier_values.create_annotation(sppasLocation(sppasPoint(1.)), sppasLabel(sppasTag("180", "int")))
        tier_values.create_annotation(sppasLocation(sppasPoint(1.5)), sppasLabel(sppasTag("200", "int")))
        tier_values.create_annotation(sppasLocation(sppasPoint(3.)), sppasLabel(sppasTag("100", "int")))
        tier_values.create_annotation(sppasLocation(sppasPoint(3.5)), sppasLabel(sppasTag(150, "int")))
        tier_values.create_annotation(sppasLocation(sppasPoint(5.5)), sppasLabel(sppasTag(400, "int")))
        tier_values.create_annotation(sppasLocation(sppasPoint(6.5)), sppasLabel(sppasTag(300, "int")))
        tier_values.create_annotation(sppasLocation(sppasPoint(7.5)), sppasLabel(sppasTag(350, "int")))
        tier_values.create_annotation(sppasLocation(sppasPoint(8.5)), sppasLabel(sppasTag(250, "int")))

        # test the created segments tier
        tg = sppasIVA().tier_to_segments(tier)
        self.assertEqual(3, len(tg))
        # to be tested:
        #  [1., 2.] tg_1
        #  [3.; 4.] tg_2
        #  [5.; 9.5] tg_3

        tg_dur, ts = sppasIVA().tier_to_labelled_segments(tg, tier_values)
        self.assertEqual(3, len(ts))
        self.assertEqual(3, len(tg_dur))
        self.assertEqual([180, 200], tg_dur['sgmt_1'])
        self.assertEqual([100, 150], tg_dur['sgmt_2'])
        self.assertEqual([400, 300, 350, 250], tg_dur['sgmt_3'])

        iva = IntervalValuesAnalysis(tg_dur)

        occurrences = iva.len()
        self.assertEqual(2, occurrences['sgmt_1'])
        self.assertEqual(2, occurrences['sgmt_2'])
        self.assertEqual(4, occurrences['sgmt_3'])

        mean = iva.mean()
        self.assertEqual(190., mean['sgmt_1'])
        self.assertEqual(125., mean['sgmt_2'])
        self.assertEqual(325, mean['sgmt_3'])

# ---------------------------------------------------------------------------


class TestSppasIVA(unittest.TestCase):
    """Test of the annotation."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.values = self.create_values([(1.2, 200.), (1.6, 220.), (3.5, 400.)])
        self.segments = self.create_segments(["#", "a", "#", "b", "#", "c"])

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    @staticmethod
    def create_values(values):
        """Return a tier with the given (time, value)."""
        tier = sppasTier("PitchTier")
        for time, value in values:
            tier.create_annotation(sppasLocation(sppasPoint(time)), sppasLabel(sppasTag(value, "float")))
        return tier

    @staticmethod
    def create_segments(contents, tag_type="str"):
        """Return a tier with an interval of 1 second for each content."""
        tier = sppasTier("TokensAlign")
        for i, content in enumerate(contents):
            interval = sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1)))
            tier.create_annotation(sppasLocation(interval), sppasLabel(sppasTag(content, tag_type)))
        return tier

    def write(self, *tiers):
        """Write the given tiers into a file."""
        trs = sppasTranscription()
        for tier in tiers:
            trs.append(tier)
        filename = os.path.join(self.temp, "test.xra")
        sppasTrsRW(filename).write(trs)
        return filename

    @staticmethod
    def get_contents(trs, tier_name):
        """Return the value of each annotation or None if there's no label."""
        contents = list()
        for ann in trs.find(tier_name):
            if ann.label_is_filled() is True:
                contents.append(ann.get_best_tag().get_typed_content())
            else:
                contents.append(None)
        return contents

    # -----------------------------------------------------------------------

    def test_segment_without_value(self):
        output = os.path.join(self.temp, "test-iva.xra")
        result = sppasIVA().run([self.write(self.values, self.segments)], output)
        trs = sppasTrsRW(result[0]).read()
        self.assertEqual([2, 1, 0], self.get_contents(trs, "IVA-Occurrences"))
        self.assertEqual([420., 400., 0.], self.get_contents(trs, "IVA-Total"))
        self.assertEqual([210., 400., None], self.get_contents(trs, "IVA-Mean"))
        self.assertEqual([210., 400., None], self.get_contents(trs, "IVA-Median"))
        self.assertEqual([10., 0., None], self.get_contents(trs, "IVA-StdDev"))
        self.assertEqual([200., 400., None], self.get_contents(trs, "IVA-Intercept"))
        self.assertEqual([20., 0., None], self.get_contents(trs, "IVA-Slope"))

        # There's no value in the first segment
        trs = sppasIVA().convert(self.create_values([(3.5, 400.)]), self.segments)
        self.assertEqual([None, 400., None], self.get_contents(trs, "IVA-Mean"))

    # -----------------------------------------------------------------------

    def test_alternative_values(self):
        # Only the best value is used
        values = sppasTier("PitchTier")
        label = sppasLabel([sppasTag(900., "float"), sppasTag(200., "float")], [0.1, 0.9])
        values.create_annotation(sppasLocation(sppasPoint(1.5)), label)
        trs = sppasIVA().convert(values, self.segments)
        self.assertEqual([1, 0, 0], self.get_contents(trs, "IVA-Occurrences"))
        self.assertEqual([200., None, None], self.get_contents(trs, "IVA-Mean"))

    # -----------------------------------------------------------------------

    def test_without_segment(self):
        filename = self.write(self.values, self.create_segments(["#", "#"]))
        self.assertEqual(0, len(sppasIVA().run([filename]).find("IVA-Segments")))

        # No file is created
        output = os.path.join(self.temp, "test-iva.xra")
        with self.assertRaises(EmptyOutputError):
            sppasIVA().run([filename], output)
        self.assertFalse(os.path.exists(output))

    # -----------------------------------------------------------------------

    def test_without_separator(self):
        iva = sppasIVA()
        iva.set_segments_separators("")

        # The labels of the segments are not in the controlled vocabulary
        segments = self.create_segments(["a", "b"])
        vocab = sppasCtrlVocab("vocab")
        vocab.add(sppasTag("a"))
        vocab.add(sppasTag("b"))
        segments.set_ctrl_vocab(vocab)
        trs = iva.convert(self.values, segments)
        self.assertEqual(["sgmt_1", "sgmt_2"], self.get_contents(trs, "IVA-Segments"))

        # The type of the labels of the segments is not the one of the tier
        trs = iva.convert(self.values, self.create_segments([1, 2], "int"))
        self.assertEqual(["sgmt_1", "sgmt_2"], self.get_contents(trs, "IVA-Segments"))

        # The given tier is not modified
        self.assertEqual(["a", "b"], [ann.get_best_tag().get_content() for ann in segments])
        self.assertIsNotNone(segments.get_ctrl_vocab())

    # -----------------------------------------------------------------------

    def test_empty_input(self):
        with self.assertRaises(EmptyInputError):
            sppasIVA().run([self.write(self.create_values(list()), self.segments)])
        with self.assertRaises(EmptyInputError):
            sppasIVA().run([self.write(self.values, self.create_segments(list()))])

    # -----------------------------------------------------------------------

    def test_option_separators(self):
        iva = sppasIVA()
        self.assertEqual("# + * @ dummy", iva.get_option("separators"))
        iva.set_segments_separators("# fp")
        self.assertEqual("# fp", iva.get_option("separators"))
        iva.set_segments_separators("")
        self.assertEqual("", iva.get_option("separators"))

    # -----------------------------------------------------------------------

    def test_input_files(self):
        # The files which are not annotated ones are ignored
        audio = os.path.join(self.temp, "test.wav")
        filename = self.write(self.values, self.segments)
        self.assertEqual(3, len(sppasIVA().run([audio, filename]).find("IVA-Segments")))
        with self.assertRaises(IOExtensionError) as error:
            sppasIVA().run([audio])
        self.assertIn("test.wav", str(error.exception))

        # The case of the extension is ignored
        renamed = os.path.join(self.temp, "renamed.XRA")
        shutil.copy(filename, renamed)
        self.assertEqual(3, len(sppasIVA().run([renamed]).find("IVA-Segments")))

        # A readable file without the tier with segments
        with self.assertRaises(NoTierInputError):
            sppasIVA().run([self.write(self.values)])

    # -----------------------------------------------------------------------

    def test_hz_file(self):
        # One value every 10 ms: there's no pitch in half of the segment "a"
        hz = os.path.join(self.temp, "test.hz")
        with open(hz, "w") as fp:
            fp.write("0\n" * 100 + "200\n" * 50 + "0\n" * 150 + "300\n" * 100 + "0\n" * 200)
        filename = self.write(self.segments)

        trs = sppasIVA().run([hz, filename])
        self.assertEqual([50, 100, 0], self.get_contents(trs, "IVA-Occurrences"))
        self.assertEqual([200., 300., None], self.get_contents(trs, "IVA-Mean"))
        self.assertEqual([0., 0., None], self.get_contents(trs, "IVA-StdDev"))

        # The tier of the file can still be chosen
        iva = sppasIVA()
        iva.set_input_tiername_values("PitchHz")
        self.assertEqual(3, len(iva.run([hz, filename]).find("IVA-Mean")))

        # No pitch at all
        with open(hz, "w") as fp:
            fp.write("0\n" * 600)
        with self.assertRaises(EmptyInputError):
            sppasIVA().run([hz, filename])
