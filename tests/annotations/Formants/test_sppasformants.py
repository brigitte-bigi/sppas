# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.Formants.test_sppasformants.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unit tests of the result of the Formants automatic annotation.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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

import contextlib
import io
import os
import shutil
import tempfile
import unittest

from sppas.bin.formants import print_formants
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.annotationsexc import NoChannelInputError
from sppas.src.annotations.Formants.formants import FormantsEstimator
from sppas.src.annotations.Formants.sppasformants import sppasFormants

from tests.annotations.Formants.synthetic import create_noise
from tests.annotations.Formants.synthetic import create_vowel
from tests.annotations.Formants.synthetic import write_audio

# ---------------------------------------------------------------------------

# Frequencies of the formants of the synthetic vowel
VOWEL = (700, 1200, 2500, 3500)

# ---------------------------------------------------------------------------


def create_tier(intervals, radius=None):
    """Return a tier with the phonemes of the given (begin, end, content)."""
    tier = sppasTier("PhonAlign")
    for begin, end, content in intervals:
        tier.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(begin, radius), sppasPoint(end, radius))),
            sppasLabel(sppasTag(content)))

    return tier


def get_values(tier):
    """Return the list of the values of each annotation of a tier."""
    return [[tag.get_typed_content() for tag, score in ann.get_labels()[0]] for ann in tier]

# ---------------------------------------------------------------------------


class TestFormantsResult(unittest.TestCase):
    """Test of the values of the formants of a synthetic vowel."""

    def setUp(self):
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.folder)

    # -----------------------------------------------------------------------

    def write_audio(self, name, signals, sampwidth=2):
        """Write the concatenated signals in a file and return its name."""
        samples = list()
        for signal in signals:
            samples.extend(signal)

        filename = os.path.join(self.folder, name)
        write_audio(filename, samples, sampwidth)

        return filename

    # -----------------------------------------------------------------------

    def estimate(self, filename, tier, out_type, *methods):
        """Return the tiers estimated by the given methods."""
        estimator = FormantsEstimator(out_type)
        for name in methods:
            estimator.enable_method(name)
        tiers = estimator.estimate(filename, tier)

        return dict([(t.get_name(), t) for t in tiers])

    # -----------------------------------------------------------------------

    def test_mean_of_the_estimated_values(self):
        # Half of the windows of the phoneme are in the noise
        filename = self.write_audio("a.wav", [create_noise(0.5), create_vowel(VOWEL, 0.3), create_noise(0.5)])
        tier = create_tier([(0.2, 0.8, "a")])
        for method in ("burg", "autocorrelation"):
            tiers = self.estimate(filename, tier, "mean", method)
            self.assertAlmostEqual(700, get_values(tiers["F1"])[0][0], delta=50)
            self.assertAlmostEqual(1200, get_values(tiers["F2"])[0][0], delta=50)

    # -----------------------------------------------------------------------

    def test_no_value_of_a_method(self):
        # The volume of the 1st phoneme is under the threshold, so that it is
        # estimated by Praat only.
        filename = self.write_audio("a.wav", [create_noise(0.5), create_vowel(VOWEL, 0.5), create_noise(0.5)])
        tier = create_tier([(0., 0.4, "s"), (0.5, 1., "a")])
        for out_type in FormantsEstimator.OUTPUT_TYPES:
            tiers = self.estimate(filename, tier, out_type, "burg", "praat_burg")
            for name in tiers:
                for values in get_values(tiers[name]):
                    self.assertNotIn(0, values)

        tiers = self.estimate(filename, tier, "center", "burg", "praat_burg")
        self.assertEqual([1, 2], [len(values) for values in get_values(tiers["F1"])])
        self.assertEqual(1, len(tiers["F1-burg"]))
        self.assertEqual(2, len(tiers["F1-praat_burg"]))

        # The score is the proportion of the methods proposing the value
        label = tiers["F1"][0].get_labels()[0]
        self.assertEqual([0.5], [score for tag, score in label])

    # -----------------------------------------------------------------------

    def test_undefined_value_of_praat(self):
        # Praat has no value at the end of the audio, but burg has one
        filename = self.write_audio("a.wav", [create_noise(0.5), create_vowel(VOWEL, 0.5)])
        tier = create_tier([(0.5, 0.98, "a"), (0.98, 1., "e")])
        tiers = self.estimate(filename, tier, "center", "burg", "praat_burg")
        self.assertEqual(1, len(tiers["F1-praat_burg"]))
        self.assertEqual(2, len(tiers["F1-burg"]))
        self.assertEqual(2, len(tiers["F1"]))
        self.assertEqual(get_values(tiers["F1-burg"])[1], get_values(tiers["F1"])[1])

    # -----------------------------------------------------------------------

    def test_rms_threshold(self):
        filename = self.write_audio("a.wav", [create_noise(0.5), create_vowel(VOWEL, 0.5), create_noise(0.5)])
        tier = create_tier([(0.5, 1., "a")])
        estimator = FormantsEstimator("center")
        estimator.enable_method("burg")
        self.assertEqual(0, estimator.get_rms_threshold())

        estimator.set_rms_threshold(100)
        tiers = estimator.estimate(filename, tier)
        self.assertEqual("100", tiers[0].get_meta("rms_threshold"))
        self.assertEqual(1, len(tiers[0]))

        estimator.set_rms_threshold(30000)
        self.assertEqual(0, len(estimator.estimate(filename, tier)[0]))

    # -----------------------------------------------------------------------

    def test_automatic_threshold_of_each_audio(self):
        loud = self.write_audio(
            "loud.wav", [create_noise(0.5, 0.02), create_vowel(VOWEL, 0.5, 0.9), create_noise(0.5, 0.02)])
        low = self.write_audio("low.wav", [create_noise(0.5), create_vowel(VOWEL, 0.5, 0.03), create_noise(0.5)])
        tier = create_tier([(0.5, 1., "a")])
        estimator = FormantsEstimator("center")
        estimator.enable_method("burg")
        self.assertEqual(1, len(estimator.estimate(loud, tier)[0]))
        self.assertEqual(1, len(estimator.estimate(low, tier)[0]))

    # -----------------------------------------------------------------------

    def test_radius_of_the_points(self):
        # The windows are the same ones whatever the radius of the points
        filename = self.write_audio("a.wav", [create_noise(0.5), create_vowel(VOWEL, 0.5), create_noise(0.5)])
        intervals = [(0.5, 0.55, "a"), (0.55, 0.6, "e"), (0.6, 0.9, "i")]
        for out_type in ("mean", "all"):
            expected = self.estimate(filename, create_tier(intervals), out_type, "burg")
            tiers = self.estimate(filename, create_tier(intervals, 0.02), out_type, "burg")
            for name in expected:
                self.assertGreaterEqual(len(expected[name]), 3)
                self.assertEqual(get_values(expected[name]), get_values(tiers[name]))

    # -----------------------------------------------------------------------

    def test_phonemes_at_the_edges(self):
        filename = self.write_audio("a.wav", [create_vowel(VOWEL, 0.5), create_noise(0.3), create_vowel(VOWEL, 0.5)])
        # The last phoneme is after the end of the audio
        tier = create_tier([(0., 0.002, "b"), (0.002, 0.02, "a"), (0.02, 0.5, "e"),
                            (0.8, 1.29, "i"), (1.29, 1.3, "o"), (1.3, 1.4, "u")])
        for method in ("burg", "autocorrelation"):
            for out_type in FormantsEstimator.OUTPUT_TYPES:
                tiers = self.estimate(filename, tier, out_type, method)
                phonemes = [ann.get_labels()[0].get_key() for ann in tiers["F1"]]
                self.assertIn("e", phonemes)
                self.assertIn("i", phonemes)
                self.assertNotIn("u", phonemes)
                if out_type == "center":
                    self.assertIn("a", phonemes)

    # -----------------------------------------------------------------------

    def test_sample_width(self):
        # Only the vowel is louder than the threshold, whatever the width
        tier = create_tier([(0., 0.5, "s"), (0.5, 1., "a"), (1., 1.5, "t")])
        for sampwidth in (1, 2, 4):
            filename = self.write_audio(
                "a%d.wav" % sampwidth,
                [create_noise(0.5, 0.01), create_vowel(VOWEL, 0.5), create_noise(0.5, 0.01)], sampwidth)
            tiers = self.estimate(filename, tier, "center", "burg")
            self.assertEqual(["a"], [ann.get_labels()[0].get_key() for ann in tiers["F1"]])
            self.assertAlmostEqual(700, get_values(tiers["F1"])[0][0], delta=50)

    # -----------------------------------------------------------------------

    def test_phoneme_with_a_score(self):
        filename = self.write_audio("a.wav", [create_noise(0.5), create_vowel(VOWEL, 0.5), create_noise(0.5)])
        tier = sppasTier("PhonAlign")
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(0.5), sppasPoint(1.))),
                               sppasLabel(sppasTag("a"), 0.8))
        tiers = self.estimate(filename, tier, "center", "burg")
        self.assertEqual("a", tiers["F1"][0].get_labels()[0].get_key())

# ---------------------------------------------------------------------------


class TestSppasFormants(unittest.TestCase):
    """Test of the options and of the inputs of the annotation."""

    def test_options(self):
        ann = sppasFormants()
        self.assertEqual(0, ann.get_lpc_order())
        ann.set_lpc_order(14)
        self.assertEqual(14, ann.get_lpc_order())

        ann.set_output_type("all")
        self.assertEqual("all", ann.get_option("output_type"))

    # -----------------------------------------------------------------------

    def test_extension_in_upper_case(self):
        folder = tempfile.mkdtemp()
        try:
            trs = sppasTranscription()
            trs.append(create_tier([(0., 0.5, "a")]))
            for audio_ext, annot_ext in ((".WAV", ".XRA"), (".wav", ".TextGrid"), (".Wav", ".textgrid")):
                with self.subTest(audio_ext=audio_ext, annot_ext=annot_ext):
                    audio = os.path.join(folder, "a" + audio_ext)
                    write_audio(audio, create_vowel((500, 1500, 2500, 3500), 0.5))
                    filename = os.path.join(folder, "a-palign" + annot_ext)
                    sppasTrsRW(filename).write(trs)
                    audio_filename, tier = sppasFormants().get_inputs([audio, filename])
                    self.assertEqual(audio, audio_filename)
                    self.assertEqual("PhonAlign", tier.get_name())
        finally:
            shutil.rmtree(folder)

    # -----------------------------------------------------------------------

    def test_no_audio_file(self):
        folder = tempfile.mkdtemp()
        try:
            trs = sppasTranscription()
            trs.append(create_tier([(0., 0.5, "a")]))
            filename = os.path.join(folder, "a-palign.xra")
            sppasTrsRW(filename).write(trs)
            with self.assertRaises(NoChannelInputError):
                sppasFormants().get_inputs([filename])
        finally:
            shutil.rmtree(folder)

# ---------------------------------------------------------------------------


class TestPrintFormants(unittest.TestCase):
    """Test of the values printed by the script."""

    def test_missing_formant(self):
        trs = sppasTranscription()
        for name, estimated in (("F1", ((0., 1., "a", 700), (1., 2., "i", 300), (2., 3., "u", 310))),
                                ("F2", ((0., 1., "a", 1200), (2., 3., "u", 800)))):
            tier = trs.create_tier(name)
            for begin, end, phoneme, value in estimated:
                label = sppasLabel(sppasTag(value, "int"))
                label.set_key(phoneme)
                tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))), label)

        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            print_formants(trs)
        self.assertEqual(["0.000 1.000 a F1=700 F2=1200",
                          "1.000 2.000 i F1=300",
                          "2.000 3.000 u F1=310 F2=800"], output.getvalue().splitlines())

# ---------------------------------------------------------------------------


if __name__ == "__main__":
    unittest.main()
