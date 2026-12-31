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
import tempfile
import unittest
import wave
from unittest.mock import patch

from sppas.core.config import cfg
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.manager import sppasAnnotationsManager
from sppas.src.annotations.param import sppasParam

# ---------------------------------------------------------------------------


class FakeSTT:
    """Replace Whisper: no model is loaded and the transcription is always the same."""

    def __init__(self, model=None, language=None):
        self.name = "Fake"
        self.enabled = True
        self.language = "und"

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


if __name__ == "__main__":
    unittest.main()
