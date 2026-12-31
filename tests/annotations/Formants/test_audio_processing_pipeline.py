"""
:filename: tests.annotations.Formants.tests_audio_processing_pipeline.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Base classes for all formant estimators whatever the method.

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
import numpy as np

from sppas.src.annotations.Formants.audio_processing_pipeline import AudioProcessingPipeline
from sppas.src.annotations.Formants.audio_processing_pipeline import Resampler
from sppas.src.annotations.Formants.audio_processing_pipeline import PreEmphasizer
from sppas.src.annotations.Formants.audio_processing_pipeline import RmsComputer
from sppas.src.annotations.Formants.audio_processing_pipeline import HammingWindow

# ---------------------------------------------------------------------------
# Helper: Simulate 440Hz sine wave, full scale

def generate_test_frames(duration_sec=0.03, sampwidth=2, sr=8000):
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False)
    signal = np.sin(2 * np.pi * 440 * t).astype(np.float32)  # Full amplitude
    int_signal = (signal * (2**(8 * sampwidth - 1) - 1)).astype(np.int16)
    return int_signal.tobytes(), sampwidth, 1, sr

# ---------------------------------------------------------------------------


class TestAudioProcessingPipeline(unittest.TestCase):

    def setUp(self):
        self.frames, self.sampwidth, self.nchannels, self.sr = generate_test_frames()
    def test_pipeline_executes_successfully(self):
        pipeline = AudioProcessingPipeline([
            Resampler(8000),
            PreEmphasizer(),
            RmsComputer()
        ])
        signal, sr, rms = pipeline.run(self.frames, self.sampwidth, self.sr)

        self.assertIsInstance(signal, np.ndarray)
        self.assertEqual(sr, 8000)
        self.assertGreater(rms, 0.01)

    def test_invalid_frames_type_raises(self):
        pipeline = AudioProcessingPipeline([])
        with self.assertRaises(TypeError):
            pipeline.run(None, self.sampwidth, self.sr)

    def test_invalid_sample_width_raises(self):
        pipeline = AudioProcessingPipeline([])
        with self.assertRaises(ValueError):
            pipeline.run(self.frames, 0, self.sr)

    def test_invalid_sample_rate_raises(self):
        pipeline = AudioProcessingPipeline([])
        with self.assertRaises(ValueError):
            pipeline.run(self.frames, self.sampwidth, -16000)

    def test_rms_of_each_sample_width(self):
        rms = RmsComputer()
        self.assertEqual(100., rms.apply(np.array([100, -100] * 50, dtype="<i2").tobytes(), 2))
        self.assertEqual(10000000., rms.apply(np.array([10000000, -10000000] * 50, dtype="<i4").tobytes(), 4))
        # The samples of 8 bits are unsigned: 128 is the silence
        self.assertEqual(10., rms.apply(bytes([138, 118] * 50), 1))
        self.assertEqual(0., rms.apply(bytes([128] * 100), 1))

    def test_rms_of_invalid_frames(self):
        with self.assertRaises(TypeError):
            RmsComputer().apply(None)
        with self.assertRaises(ValueError):
            RmsComputer().apply(b"")

    def test_preemphasis_behavior(self):
        frames = np.array([500, 400, 300, 200], dtype="<i2").tobytes()
        emphasized = np.frombuffer(PreEmphasizer(0.97).apply(frames, 2), dtype="<i2")
        self.assertEqual([500, -85, -88, -91], emphasized.tolist())

    def test_resampler_identity(self):
        frames = np.array([1, -1] * 128, dtype="<i2").tobytes()
        resampled, sr = Resampler(8000).apply(frames, 8000, 2)
        self.assertEqual(frames, resampled)
        self.assertEqual(sr, 8000)

    def test_hamming_window_applies(self):
        frames = np.array([1000] * 10, dtype="<i2").tobytes()
        windowed = np.frombuffer(HammingWindow().apply(frames, 2), dtype="<i2")
        self.assertEqual(len(windowed), 10)
        self.assertLess(windowed[0], 1000)
        self.assertLess(windowed[-1], 1000)

    def test_full_pipeline_with_hamming(self):
        pipeline = AudioProcessingPipeline([
            Resampler(8000),
            PreEmphasizer(),
            HammingWindow(),
            RmsComputer()
        ])
        signal, sr, rms = pipeline.run(self.frames, self.sampwidth, self.sr)
        self.assertIsInstance(signal, np.ndarray)
        self.assertEqual(sr, 8000)

    def test_signal_of_each_sample_width(self):
        # The processed signal has the amplitude of the audio segment
        pipeline = AudioProcessingPipeline([Resampler(8000), PreEmphasizer(), HammingWindow()])
        samples = np.array([int(100. * np.sin(0.2 * i)) for i in range(480)])
        signal, _, _ = pipeline.run((samples + 128).astype(np.uint8).tobytes(), 1, 16000)
        self.assertEqual(240, len(signal))
        self.assertGreater(np.max(np.abs(signal)), 10.)
        for sampwidth, gain in ((2, 256), (4, 16777216)):
            frames = (samples * gain).astype("<i%d" % sampwidth).tobytes()
            other, _, _ = pipeline.run(frames, sampwidth, 16000)
            self.assertTrue(np.allclose(signal, other / gain, rtol=0., atol=0.0001))

    def test_full_scale_signal_is_not_truncated(self):
        # The pre-emphasis almost doubles the amplitude of this signal
        frames = np.array([32767, -32768] * 100, dtype="<i2").tobytes()
        signal, _, _ = AudioProcessingPipeline([PreEmphasizer(0.97)]).run(frames, 2, 16000)
        self.assertAlmostEqual(-32768. - (0.97 * 32767.), signal[1], places=2)
        self.assertAlmostEqual(32767. + (0.97 * 32768.), signal[2], places=2)

    def test_pipeline_with_invalid_step_raises(self):
        class BadStep:
            pass  # no apply()

        with self.assertRaises(TypeError):
            AudioProcessingPipeline([BadStep()])

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()

