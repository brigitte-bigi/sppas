# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_rms.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of RMS automatic annotation.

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

import os
import shutil
import struct
import tempfile
import unittest
import wave

import audioopy.aio

from sppas.core.coreutils import IOExtensionError
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.annotationsexc import EmptyInputError
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.RMS.irms import IntervalsRMS
from sppas.src.annotations.RMS.sppasrms import sppasRMS

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestIntervalsRMS(unittest.TestCase):
    """Test of the rms estimator on intervals.

    """

    def setUp(self):
        audio_speech = audioopy.aio.open(
            os.path.join(DATA, "oriana1.wav")
        )
        n = audio_speech.get_nchannels()
        if n != 1:
            raise IOError("An audio file with only one channel is expected. "
                          "Got {:d} channels.".format(n))

        # Extract the channel and set it to the RMS estimator
        idx = audio_speech.extract_channel(0)
        self.channel = audio_speech.get_channel(idx)

    def test_estimator(self):
        estimator = IntervalsRMS()
        self.assertEqual(0, estimator.get_rms())
        self.assertEqual(list(), estimator.get_values())

        estimator.set_channel(self.channel)
        self.assertEqual(0, estimator.get_rms())
        self.assertEqual(list(), estimator.get_values())

        # The expected values are the ones of audioopy 0.5: the volumes are
        # float values instead of the truncated int ones of the previous
        # releases, and the mean depends on the number of windows too.
        estimator.estimate(0., self.channel.get_duration())
        self.assertEqual(360.118, round(estimator.get_mean(), 3))
        self.assertEqual(696.02, round(estimator.get_rms(), 3))

        # only on silence (at the beginning)
        estimator.estimate(0., 0.7)
        self.assertEqual(2.13, round(estimator.get_rms(), 3))
        self.assertEqual(2.121, round(estimator.get_mean(), 3))
        estimator.estimate(0., 1.4)
        self.assertEqual(2.15, round(estimator.get_rms(), 3))
        self.assertEqual(2.137, round(estimator.get_mean(), 3))

        # only speech
        estimator.estimate(1.4, 2.4)
        self.assertEqual(1069.66, round(estimator.get_rms(), 3))
        self.assertEqual(633.714, round(estimator.get_mean(), 3))
        estimator.estimate(2.4, 3.4)
        self.assertEqual(1228.61, round(estimator.get_rms(), 3))
        self.assertEqual(954.319, round(estimator.get_mean(), 3))

    def test_sppasrms(self):
        rms = sppasRMS()
        rms.set_tiername("Tokens")
        audio_file = os.path.join(DATA, "oriana1.wav")
        trs_file = os.path.join(DATA, "oriana1-token.xra")
        out = rms.run([audio_file, trs_file])

# ---------------------------------------------------------------------------


class TestRMS(unittest.TestCase):
    """Test of the annotation, with an audio of 1 second."""

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_rms_")
        self.audio = self.write_audio("audio.wav", [1000] * 16000)

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def write_audio(self, name, samples):
        """Write a mono audio file at 16000 Hz, and return its name."""
        filename = os.path.join(self.folder, name)
        with wave.open(filename, "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(16000)
            audio.writeframes(struct.pack("<{:d}h".format(len(samples)), *samples))
        return filename

    # -----------------------------------------------------------------------

    def write_intervals(self, name, intervals, labelled=True):
        """Write a file with a tier of the given (begin, end), and return its name."""
        trs = sppasTranscription("trs")
        tier = trs.create_tier("PhonAlign")
        for begin, end in intervals:
            location = sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end)))
            if labelled is True:
                tier.create_annotation(location, sppasLabel(sppasTag("a")))
            else:
                tier.create_annotation(location)
        filename = os.path.join(self.folder, name)
        sppasTrsRW(filename).write(trs)
        return filename

    # -----------------------------------------------------------------------

    def estimate(self, audio, intervals):
        """Save the result, and return the values of each tier: a list for each annotation."""
        rms = sppasRMS()
        rms.set_minmax(True)
        output = os.path.join(self.folder, "audio-rms.xra")
        self.assertEqual([output], rms.run([audio, intervals], output))

        values = dict()
        for tier in sppasTrsRW(output).read():
            values[tier.get_name()] = list()
            for ann in tier:
                content = [label.get_best().get_typed_content() for label in ann.get_labels()]
                values[tier.get_name()].append(content)
        return values

    # -----------------------------------------------------------------------

    def test_short_interval(self):
        """An interval of 10 ms has a value, a shorter one has no label."""
        intervals = self.write_intervals("audio-palign.xra", [(0., 0.1), (0.1, 0.11), (0.11, 0.115), (0.115, 1.)])
        values = self.estimate(self.audio, intervals)
        self.assertEqual(5, len(values))
        for name in ("RMS", "RMS-mean", "RMS-min", "RMS-max"):
            self.assertEqual([[1000.], [1000.], [], [1000.]], values[name])
        self.assertEqual([], values["RMS-values"][2])

    # -----------------------------------------------------------------------

    def test_after_the_audio(self):
        """An interval which starts after the end of the audio has no label."""
        intervals = self.write_intervals("audio-palign.xra", [(0., 0.5), (0.5, 1.), (1., 1.5), (1.5, 2.)])
        values = self.estimate(self.audio, intervals)
        for name in ("RMS", "RMS-mean", "RMS-min", "RMS-max"):
            self.assertEqual([[1000.], [1000.], [], []], values[name])

    # -----------------------------------------------------------------------

    def test_digital_silence(self):
        """The RMS of null samples is 0."""
        audio = self.write_audio("silence.wav", [0] * 16000)
        intervals = self.write_intervals("audio-palign.xra", [(0., 1.)])
        self.assertEqual([[0.]], self.estimate(audio, intervals)["RMS"])

    # -----------------------------------------------------------------------

    def test_digits(self):
        """The values are not truncated, and they have 2 digits."""
        # sqrt((1 + 4) / 2) = 1.5811
        audio = self.write_audio("digits.wav", [1, 2] * 8000)
        intervals = self.write_intervals("audio-palign.xra", [(0., 0.05)])
        values = self.estimate(audio, intervals)
        self.assertEqual([[1.58]], values["RMS"])
        self.assertEqual([[1.58] * 5], values["RMS-values"])

        # 3 windows of 10 ms: (1 + 1 + 2) / 3 = 1.3333
        audio = self.write_audio("windows.wav", [1] * 320 + [2] * 160)
        intervals = self.write_intervals("audio-palign.xra", [(0., 0.03)])
        values = self.estimate(audio, intervals)
        self.assertEqual([[1., 1., 2.]], values["RMS-values"])
        self.assertEqual([[1.33]], values["RMS-mean"])

    # -----------------------------------------------------------------------

    def test_upper_case_extensions(self):
        """The case of the extensions is ignored."""
        intervals = self.write_intervals("audio-palign.xra", [(0., 1.)])
        upper_audio = os.path.join(self.folder, "UPPER.WAV")
        upper_intervals = os.path.join(self.folder, "UPPER-palign.XRA")
        shutil.copy(self.audio, upper_audio)
        shutil.copy(intervals, upper_intervals)
        self.assertEqual([[1000.]], self.estimate(upper_audio, upper_intervals)["RMS"])

    # -----------------------------------------------------------------------

    def test_without_labels(self):
        """No file is created if there is no labelled interval."""
        intervals = self.write_intervals("audio-palign.xra", [(0., 0.5), (0.5, 1.)], labelled=False)
        output = os.path.join(self.folder, "audio-rms.xra")
        with self.assertRaises(EmptyOutputError):
            sppasRMS().run([self.audio, intervals], output)
        self.assertFalse(os.path.exists(output))

    # -----------------------------------------------------------------------

    def test_errors(self):
        """The error is the one of the empty tier, or the one of the extension."""
        intervals = self.write_intervals("audio-palign.xra", [])
        with self.assertRaises(EmptyInputError):
            sppasRMS().run([self.audio, intervals])

        intervals = self.write_intervals("audio-palign.xra", [(0., 1.)])
        unknown = os.path.join(self.folder, "audio.unknown")
        shutil.copy(self.audio, unknown)
        with self.assertRaises(IOExtensionError):
            sppasRMS().run([self.audio, unknown])
        with self.assertRaises(IOExtensionError):
            sppasRMS().run([unknown, intervals])


if __name__ == "__main__":
    unittest.main()
