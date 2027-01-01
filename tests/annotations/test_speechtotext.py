# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_speechtotext.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Test of Speech-To-Text auto annotation.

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

    -------------------------------------------------------------------------

"""

import math
import os
import shutil
import struct
import sys
import tempfile
import unittest
import wave
from unittest.mock import patch

from sppas.bin import stt
from sppas.core.config import cfg
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.annotationsexc import NoChannelInputError
from sppas.src.annotations.manager import sppasAnnotationsManager
from sppas.src.annotations.param import sppasParam
from sppas.src.annotations.SpeechToText import sppasSpeechToText
from sppas.src.annotations.SpeechToText import WhisperSTTonIPUs

# ---------------------------------------------------------------------------


class FakeSTT:
    """Replace Whisper: no model is loaded and the transcription is always the same."""

    def __init__(self, model=None, language=None, prompt=None):
        self.model = model
        self.prompt = prompt
        self.name = "Fake"
        self.enabled = True
        self.language = "und"

    def set_prompt(self, new_prompt):
        self.prompt = new_prompt

    def transcribe(self, filename):
        return "hello"

# ---------------------------------------------------------------------------


@unittest.skipUnless(cfg.feature_installed("stt"), "The feature stt is not installed.")
class TestInputPattern(unittest.TestCase):
    """The transcribed IPUs are the ones of the file with the pattern of the option."""

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_speechtotext_")
        self.write_audio("audio.wav")
        self.write_ipus("audio-ipus.xra", 1)
        self.write_ipus("audio-other.xra", 2)

        self.parameters = sppasParam(["speechtotext.json"])
        self.parameters.activate_step(0)
        self.parameters.add_to_workspace(self.folder)

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def write_audio(self, name):
        """Write an audio file of 2 seconds, with one channel."""
        with wave.open(os.path.join(self.folder, name), "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(16000)
            audio.writeframes(bytes(2 * 2 * 16000))

    # -----------------------------------------------------------------------

    def write_ipus(self, name, number):
        """Write a file with the given number of IPUs, of 1 second each."""
        trs = sppasTranscription("trs")
        tier = trs.create_tier("IPUs")
        for i in range(number):
            location = sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1))))
            tier.create_annotation(location, sppasLabel(sppasTag("ipu_{:d}".format(i + 1))))
        sppasTrsRW(os.path.join(self.folder, name)).write(trs)

    # -----------------------------------------------------------------------

    def get_number_transcribed(self):
        """Annotate the files, and return the number of transcribed IPUs."""
        manager = sppasAnnotationsManager()
        manager.join()
        with patch("sppas.src.annotations.SpeechToText.sppasstt.WhisperSTT", FakeSTT):
            manager.annotate(self.parameters)

        trs = sppasTrsRW(os.path.join(self.folder, "audio-stt.xra")).read()
        return len(trs.find("SpeechToText"))

    # -----------------------------------------------------------------------

    def test_default(self):
        self.assertEqual(1, self.get_number_transcribed())

    # -----------------------------------------------------------------------

    def test_other_pattern(self):
        self.parameters.set_option_value(0, "inputpattern2", "-other")
        self.assertEqual(2, self.get_number_transcribed())

# ---------------------------------------------------------------------------


class FakeFrequencySTT(FakeSTT):
    """The transcription is the format and the sound of the audio file.

    The sound is represented by its frequency and its maximum.

    """

    def transcribe(self, filename):
        with wave.open(filename, "rb") as audio:
            rate = audio.getframerate()
            width = audio.getsampwidth()
            nb = audio.getnframes()
            samples = struct.unpack("<{:d}h".format(nb), audio.readframes(nb))

        # The sign of a sine changes twice for each period
        changes = 0
        for i in range(1, nb):
            if (samples[i - 1] < 0) != (samples[i] < 0):
                changes += 1
        frequency = round(float(changes) * rate / (2. * nb))

        return "{:d} {:d} {:d} {:d}".format(rate, width, frequency, round(max(samples), -3))

# ---------------------------------------------------------------------------


@unittest.skipUnless(cfg.feature_installed("stt"), "The feature stt is not installed.")
class TestAudioFormat(unittest.TestCase):
    """The sound of the IPUs is the one of the audio file, whatever its format."""

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_speechtotext_")
        trs = sppasTranscription("trs")
        tier = trs.create_tier("IPUs")
        tier.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
            sppasLabel(sppasTag("ipu_1")))
        self.ipus = os.path.join(self.folder, "audio-ipus.xra")
        sppasTrsRW(self.ipus).write(trs)

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def write_sine(self, rate, width):
        """Write a sine of 200 Hz during 1 second, and return its filename.

        The amplitude is the half of the maximum.

        :param rate: (int) Frame rate of the audio file
        :param width: (int) Number of bytes of a sample
        :return: (str)

        """
        frames = bytearray()
        for i in range(rate):
            value = 0.5 * math.sin(2. * math.pi * 200. * float(i) / float(rate))
            if width == 1:
                # The samples of 8 bits are unsigned
                frames.append(128 + int(value * 127.))
            else:
                maximum = pow(2, 8 * width - 1) - 1
                frames.extend(int(value * maximum).to_bytes(width, "little", signed=True))

        filename = os.path.join(self.folder, "audio_{:d}_{:d}.wav".format(rate, width))
        with wave.open(filename, "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(width)
            audio.setframerate(rate)
            audio.writeframes(bytes(frames))
        return filename

    # -----------------------------------------------------------------------

    def test_format(self):
        """The sound is converted to 16000 Hz, 16 bits.

        The original frame rate is in the metadata.

        """
        for rate in (8000, 16000, 44100, 48000):
            for width in (1, 2, 3, 4):
                filename = self.write_sine(rate, width)
                with patch("sppas.src.annotations.SpeechToText.sppasstt.WhisperSTT", FakeFrequencySTT):
                    annotation = sppasSpeechToText()
                    annotation.load_resources()
                    trs = annotation.run([filename, self.ipus])
                with self.subTest(rate=rate, width=width):
                    self.assertEqual("16000 2 200 16000", trs[0][0].get_best_tag().get_content())
                    self.assertEqual(str(rate), trs.get_meta("media_sample_rate"))

# ---------------------------------------------------------------------------


class FakeOptionsSTT(FakeSTT):
    """The transcription is the name of the model and the prompt."""

    def transcribe(self, filename):
        return "{:s} {:s}".format(self.model, str(self.prompt))

# ---------------------------------------------------------------------------


class FakeErrorSTT(FakeSTT):
    """The transcription fails. The folder of the last audio file is stored."""

    folder = None

    def transcribe(self, filename):
        FakeErrorSTT.folder = os.path.dirname(filename)
        raise RuntimeError("Whisper failed to transcribe audio.")

# ---------------------------------------------------------------------------


@unittest.skipUnless(cfg.feature_installed("stt"), "The feature stt is not installed.")
class TestTranscription(unittest.TestCase):
    """The transcription of the IPUs of a file, with an audio of 3 seconds."""

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_speechtotext_")
        self.audio = self.path_of("audio.wav")
        self.output = self.path_of("audio-stt.xra")
        with wave.open(self.audio, "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(16000)
            audio.writeframes(bytes(3 * 2 * 16000))

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def path_of(self, name):
        """Return the name of a file of the temporary folder."""
        return os.path.join(self.folder, name)

    # -----------------------------------------------------------------------

    def write_ipus(self, *texts):
        """Write a file with intervals of 1 second, and return its name.

        :param texts: (str) Label of each interval, or None for an interval without label
        :return: (str)

        """
        trs = sppasTranscription("trs")
        tier = trs.create_tier("IPUs")
        for i, text in enumerate(texts):
            labels = list()
            if text is not None:
                labels.append(sppasLabel(sppasTag(text)))
            tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1)))), labels)
        filename = self.path_of("audio-ipus.xra")
        sppasTrsRW(filename).write(trs)
        return filename

    # -----------------------------------------------------------------------

    def transcribe(self, ipus, fake=FakeSTT):
        """Return the labels of the result, saved into a file (list of list of str)."""
        with patch("sppas.src.annotations.SpeechToText.sppasstt.WhisperSTT", fake):
            annotation = sppasSpeechToText()
            annotation.load_resources()
            annotation.run([self.audio, ipus], self.output)
        return self.read_output()

    # -----------------------------------------------------------------------

    def read_output(self):
        """Return the labels of the output file (list of list of str)."""
        tier = sppasTrsRW(self.output).read().find("SpeechToText")
        contents = list()
        for ann in tier:
            contents.append([label.get_best().get_content() for label in ann.get_labels()])
        return contents

    # -----------------------------------------------------------------------

    def test_interval_without_label(self):
        """An interval without label is not an IPU: it is not transcribed."""
        result = self.transcribe(self.write_ipus("ipu_1", None, "#"))
        self.assertEqual([["hello"], [], ["#"]], result)

    # -----------------------------------------------------------------------

    def test_ipu_after_the_end(self):
        """An IPU after the end of the audio is not transcribed."""
        result = self.transcribe(self.write_ipus("ipu_1", "#", "ipu_2", "ipu_3", "ipu_4"))
        self.assertEqual([["hello"], ["#"], ["hello"], [], []], result)

    # -----------------------------------------------------------------------

    def test_without_ipu(self):
        """No file is created if there is no IPU to transcribe."""
        for texts in (("#", "#"), (None, None), ("#", None)):
            with self.assertRaises(EmptyOutputError):
                self.transcribe(self.write_ipus(*texts))
            self.assertFalse(os.path.exists(self.output))

    # -----------------------------------------------------------------------

    def test_upper_case_extension(self):
        """The extension of the file with the IPUs can be in upper case."""
        filename = self.path_of("other-ipus.XRA")
        os.rename(self.write_ipus("ipu_1"), filename)
        self.assertEqual([["hello"]], self.transcribe(filename))

    # -----------------------------------------------------------------------

    def test_working_folder(self):
        """The temporary folder is deleted, even if Whisper fails."""
        with self.assertRaises(RuntimeError):
            self.transcribe(self.write_ipus("ipu_1"), FakeErrorSTT)
        self.assertIsNotNone(FakeErrorSTT.folder)
        self.assertFalse(os.path.exists(FakeErrorSTT.folder))

    # -----------------------------------------------------------------------

    def test_prompt(self):
        """The prompt is used, if it is fixed before or after the model is loaded."""
        ipus = self.write_ipus("ipu_1")
        with patch("sppas.src.annotations.SpeechToText.sppasstt.WhisperSTT", FakeOptionsSTT):
            annotation = sppasSpeechToText()
            annotation.set_prompt("before")
            annotation.load_resources()
            trs = annotation.run([self.audio, ipus])
            self.assertEqual("base before", trs[0][0].get_best_tag().get_content())

            annotation.set_prompt("after")
            trs = annotation.run([self.audio, ipus])
            self.assertEqual("base after", trs[0][0].get_best_tag().get_content())

    # -----------------------------------------------------------------------

    def test_options_of_the_manager(self):
        """The options are the ones of the parameters, with the manager."""
        self.write_ipus("ipu_1")
        parameters = sppasParam(["speechtotext.json"])
        parameters.activate_step(0)
        parameters.add_to_workspace(self.folder)
        parameters.set_option_value(0, "modelname", "small")
        parameters.set_option_value(0, "prompt", "words")
        manager = sppasAnnotationsManager()
        manager.join()
        with patch("sppas.src.annotations.SpeechToText.sppasstt.WhisperSTT", FakeOptionsSTT):
            manager.annotate(parameters)
        self.assertEqual([["small words"]], self.read_output())

    # -----------------------------------------------------------------------

    def test_options_of_the_program(self):
        """The options are the ones of the command, to annotate a single file."""
        arguments = ["stt.py", "-i", self.audio, "-s", self.write_ipus("ipu_1"), "-o", self.output,
                     "--modelname", "small", "--prompt", "words"]
        with patch("sppas.src.annotations.SpeechToText.sppasstt.WhisperSTT", FakeOptionsSTT):
            with patch.object(sys, "argv", arguments):
                stt.stt()
        self.assertEqual([["small words"]], self.read_output())


# ---------------------------------------------------------------------------


@unittest.skipUnless(cfg.feature_installed("stt"), "The feature stt is not installed.")
class TestWhisperSTTonIPUs(unittest.TestCase):
    """The input files of the segmentation into IPUs, followed by their transcription."""

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_speechtotext_")
        with patch("sppas.src.annotations.SpeechToText.transcribe_ipus.WhisperSTT", FakeSTT):
            self.stt = WhisperSTTonIPUs()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def write_audio(self, name):
        """Write an audio file of 1 second, and return its name."""
        filename = os.path.join(self.folder, name)
        with wave.open(filename, "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(16000)
            audio.writeframes(bytes(2 * 16000))
        return filename

    # -----------------------------------------------------------------------

    def test_extension_of_the_audio(self):
        """The extension can be in lower case or in upper case."""
        for name in ("audio.wav", "other.WAV"):
            channel, tier = self.stt.get_inputs([self.write_audio(name)])
            self.assertEqual(1., channel.get_duration())
            self.assertIsNone(tier)

    # -----------------------------------------------------------------------

    def test_extension_of_the_transcription(self):
        """The transcription is used if its extension is in upper case."""
        trs = sppasTranscription("trs")
        tier = trs.create_tier("OrthoTranscription")
        tier.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
            sppasLabel(sppasTag("bonjour")))
        filename = os.path.join(self.folder, "audio.xra")
        sppasTrsRW(filename).write(trs)
        upper = os.path.join(self.folder, "other.XRA")
        os.rename(filename, upper)

        result = self.stt.ipussegments([self.write_audio("other.WAV"), upper])
        self.assertEqual("bonjour", result[0].get_best_tag().get_content())

    # -----------------------------------------------------------------------

    def test_without_audio(self):
        """The error is the one of a missing audio file."""
        with self.assertRaises(NoChannelInputError):
            self.stt.ipussegments([])


if __name__ == "__main__":
    unittest.main()
