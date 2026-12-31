# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.Formants.test_continuity.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unit tests of the continuity of the estimated formants.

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

import json
import os
import shutil
import tempfile
import unittest

from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.searchtier import sppasFindTier
from sppas.src.annotations.Formants.audio_processing_pipeline import AudioProcessingPipeline
from sppas.src.annotations.Formants.audio_processing_pipeline import HammingWindow
from sppas.src.annotations.Formants.audio_processing_pipeline import PreEmphasizer
from sppas.src.annotations.Formants.audio_processing_pipeline import Resampler
from sppas.src.annotations.Formants.formants import FormantsEstimator
from sppas.src.annotations.Formants.formants import MethodFormantsFactory
from sppas.src.annotations.Formants.lpc_formants import AutocorrelationLPCFormantEstimator
from sppas.src.annotations.Formants.lpc_formants import BurgLPCFormantEstimator

from tests.annotations.Formants.synthetic import create_noise
from tests.annotations.Formants.synthetic import create_vowel
from tests.annotations.Formants.synthetic import to_frames
from tests.annotations.Formants.synthetic import write_audio

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data")

# The reference values were estimated with numpy 2.3.5 and scipy 1.17.0.
REFERENCE = os.path.join(DATA, "formantsreference.json")

# Frequencies of the formants of the synthetic vowels.
VOWELS = {
    "a": (700, 1200, 2500, 3500),
    "i": (300, 2200, 3000, 3700),
    "u": (320, 800, 2400, 3400)
}

# The LPC-based estimators.
ESTIMATORS = {
    "autocorrelation": AutocorrelationLPCFormantEstimator,
    "burg": BurgLPCFormantEstimator
}

RANKS = (1, 2, 3, 4)

# ---------------------------------------------------------------------------


class ContinuityOfFormants(object):
    """Compute all the values which are compared to the reference ones.

    The results do not depend on the type of the signals, which are only
    iterated: they can be either numpy arrays or lists.

    """

    # Output type, method and LPC order of the estimations on the speech file
    CONFIGS = (
        ("center", "burg", 0), ("center", "autocorrelation", 0), ("center", "praat_burg", 0),
        ("mean", "burg", 0), ("mean", "autocorrelation", 0),
        ("all", "burg", 0), ("all", "autocorrelation", 0),
        ("center", "burg", 30), ("center", "autocorrelation", 30)
    )

    # Sample rates of the synthetic audio files
    RATES = (8000, 11025, 16000, 22050, 32000, 44100, 48000)

    # Sample rates the methods are resampling to
    TARGET_RATES = (8000, 11000, 12000)

    # -----------------------------------------------------------------------

    @staticmethod
    def estimate(filename, tier, out_type, method, order=0):
        """Return the threshold and the estimated values of each formant.

        :return: (dict) The [begin, phoneme, value] of the annotations

        """
        estimator = FormantsEstimator(out_type)
        estimator.enable_method(method)
        estimator.set_order(order)

        result = dict()
        for formant_tier in estimator.estimate(filename, tier):
            result["threshold"] = formant_tier.get_meta("rms_threshold")
            result[formant_tier.get_name()] = [
                [round(ann.get_lowest_localization().get_midpoint(), 3),
                 ann.get_labels()[0].get_key(),
                 ann.get_best_tag().get_typed_content()] for ann in formant_tier]

        return result

    # -----------------------------------------------------------------------

    @staticmethod
    def speech(out_type, method, order):
        """Return the formants of a recorded speech."""
        trs = sppasTrsRW(os.path.join(DATA, "F_F_B003-P8-palign.TextGrid")).read()

        return ContinuityOfFormants.estimate(
            os.path.join(DATA, "F_F_B003-P8.wav"), sppasFindTier.aligned_phones(trs), out_type, method, order)

    # -----------------------------------------------------------------------

    @staticmethod
    def vowels(rate, method):
        """Return the formants of synthetic vowels at the given rate."""
        tier = sppasTier("PhonAlign")
        signal = create_noise(0.3, rate=rate)
        begin = 0.3
        for name in sorted(VOWELS):
            signal.extend(create_vowel(VOWELS[name], 0.2, rate=rate))
            signal.extend(create_noise(0.3, rate=rate))
            tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(round(begin + 0.2, 3)))),
                sppasLabel(sppasTag(name)))
            begin = round(begin + 0.5, 3)

        folder = tempfile.mkdtemp()
        try:
            filename = os.path.join(folder, "vowels.wav")
            write_audio(filename, signal, rate=rate)
            return ContinuityOfFormants.estimate(filename, tier, "center", method)
        finally:
            shutil.rmtree(folder)

    # -----------------------------------------------------------------------

    @staticmethod
    def pipeline(steps, rate=16000):
        """Return the samples of a vowel after the given processing steps."""
        frames = to_frames(create_vowel(VOWELS["a"], 0.012, rate=rate))
        signal, _, _ = AudioProcessingPipeline(steps).run(frames, 2, rate)

        return [round(float(value), 4) for value in signal]

    # -----------------------------------------------------------------------

    @staticmethod
    def lpc(method, name, target_rate, order):
        """Return the frequencies estimated by an LPC method on a window."""
        frames = to_frames(create_vowel(VOWELS[name], 0.03))
        signal, rate, _ = MethodFormantsFactory.create_pipeline(target_rate, 0.97).run(frames, 2, 16000)
        estimator = ESTIMATORS[method](signal, rate, order=order)

        return estimator.compute(70., RANKS)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_steps():
        """Return the arguments of pipeline() for each processing to test."""
        steps = dict()
        steps["emphasis"] = ([PreEmphasizer(0.97)], 16000)
        steps["hamming"] = ([HammingWindow()], 16000)
        for rate in (8000, 16000, 44100, 48000):
            for target_rate in ContinuityOfFormants.TARGET_RATES:
                steps["resample %d %d" % (rate, target_rate)] = ([Resampler(target_rate)], rate)

        return steps

    # -----------------------------------------------------------------------

    @staticmethod
    def get_lpc_configs():
        """Return the arguments of lpc() for each analysis to test."""
        configs = dict()
        for method in sorted(ESTIMATORS):
            for name in sorted(VOWELS):
                for target_rate in ContinuityOfFormants.TARGET_RATES:
                    for order in (6, 10, 14, 30, 60):
                        key = "%s %s %d %d" % (method, name, target_rate, order)
                        configs[key] = (method, name, target_rate, order)

        return configs

    # -----------------------------------------------------------------------

    @staticmethod
    def compute_all():
        """Return all the values, to create the file of the reference ones."""
        values = {"speech": dict(), "vowels": dict(), "pipeline": dict(), "lpc": dict()}
        for config in ContinuityOfFormants.CONFIGS:
            values["speech"]["%s %s %d" % config] = ContinuityOfFormants.speech(*config)
        for method in sorted(ESTIMATORS):
            for rate in ContinuityOfFormants.RATES:
                values["vowels"]["%s %d" % (method, rate)] = ContinuityOfFormants.vowels(rate, method)
        steps = ContinuityOfFormants.get_steps()
        for key in steps:
            values["pipeline"][key] = ContinuityOfFormants.pipeline(*steps[key])
        configs = ContinuityOfFormants.get_lpc_configs()
        for key in configs:
            values["lpc"][key] = ContinuityOfFormants.lpc(*configs[key])

        return values

# ---------------------------------------------------------------------------


class TestContinuityOfFormants(unittest.TestCase):
    """Test if the values are still the reference ones.

    The estimated formants must not depend on the libraries they are
    estimated with.

    """

    @classmethod
    def setUpClass(cls):
        with open(REFERENCE, "r", encoding="utf-8") as fp:
            cls.reference = json.load(fp)

    # -----------------------------------------------------------------------

    def assert_formants(self, expected, result):
        """Compare the annotations: a value can differ from 1Hz at most.

        The estimated frequencies are truncated to an integer, so that a very
        small difference can result in 1Hz.

        """
        self.assertEqual(sorted(expected), sorted(result))
        self.assertEqual(expected["threshold"], result["threshold"])
        for name in expected:
            if name == "threshold":
                continue
            # The same phonemes have to be estimated
            self.assertEqual([ann[:2] for ann in expected[name]], [ann[:2] for ann in result[name]])
            for expected_ann, ann in zip(expected[name], result[name]):
                self.assertAlmostEqual(expected_ann[2], ann[2], delta=1, msg="%s %s" % (name, ann))

    # -----------------------------------------------------------------------

    def test_speech(self):
        for config in ContinuityOfFormants.CONFIGS:
            key = "%s %s %d" % config
            with self.subTest(config=key):
                self.assert_formants(self.reference["speech"][key], ContinuityOfFormants.speech(*config))

    # -----------------------------------------------------------------------

    def test_vowels_of_each_sample_rate(self):
        for method in sorted(ESTIMATORS):
            for rate in ContinuityOfFormants.RATES:
                key = "%s %d" % (method, rate)
                with self.subTest(config=key):
                    self.assert_formants(self.reference["vowels"][key], ContinuityOfFormants.vowels(rate, method))

    # -----------------------------------------------------------------------

    def test_processing_steps(self):
        # The highest absolute value of the samples is 16383.
        steps = ContinuityOfFormants.get_steps()
        self.assertEqual(sorted(steps), sorted(self.reference["pipeline"]))
        for key in steps:
            with self.subTest(step=key):
                expected = self.reference["pipeline"][key]
                result = ContinuityOfFormants.pipeline(*steps[key])
                self.assertEqual(len(expected), len(result))
                for expected_value, value in zip(expected, result):
                    self.assertAlmostEqual(expected_value, value, delta=0.01)

    # -----------------------------------------------------------------------

    def test_lpc_frequencies(self):
        configs = ContinuityOfFormants.get_lpc_configs()
        self.assertEqual(sorted(configs), sorted(self.reference["lpc"]))
        for key in configs:
            with self.subTest(config=key):
                expected = self.reference["lpc"][key]
                result = ContinuityOfFormants.lpc(*configs[key])
                self.assertEqual(len(expected), len(result))
                for expected_value, value in zip(expected, result):
                    self.assertAlmostEqual(expected_value, value, delta=0.1)

    # -----------------------------------------------------------------------

    def test_digital_silence(self):
        frames = to_frames([0.] * 480)
        for method in ESTIMATORS:
            signal, rate, _ = MethodFormantsFactory.create_pipeline(8000, 0.97).run(frames, 2, 16000)
            self.assertIsNone(ESTIMATORS[method](signal, rate, order=10).compute(70., RANKS))

# ---------------------------------------------------------------------------


if __name__ == "__main__":
    unittest.main()
