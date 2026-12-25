# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_autils.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the extensions of the files of the annotations.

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
import unittest.mock
import wave

from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.autils import sppasFiles
from sppas.src.annotations.SpeechToText import transcribe_ipus

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
ANNOT_FORMATS = ("ANNOT", "ANNOT_ANNOT", "ANNOT_MEASURE", "ANNOT_TABLE")

# ---------------------------------------------------------------------------


class TestExtensions(unittest.TestCase):
    """The extensions of the files the annotations read, and write."""

    def test_outformat(self):
        """An annotated file is created only with a format which can be written."""
        _writers = ["." + e for e in sppasTrsRW.extensions_out()]
        self.assertEqual(_writers, sppasFiles.get_outformat_extensions("ANNOT"))
        for _format in ANNOT_FORMATS:
            _extensions = sppasFiles.get_outformat_extensions(_format)
            self.assertIn(sppasFiles.get_default_extension(_format), _extensions)
            for _extension in _extensions:
                self.assertIn(_extension, _writers)

    # -----------------------------------------------------------------------

    def test_informat(self):
        """An annotated file is expected only with a format which can be read."""
        _readers = ["." + e for e in sppasTrsRW.extensions_in()]
        self.assertEqual(_readers, sppasFiles.get_informat_extensions("ANNOT"))
        for _format in ANNOT_FORMATS:
            for _extension in sppasFiles.get_informat_extensions(_format):
                self.assertIn(_extension, _readers)

    # -----------------------------------------------------------------------

    def test_unknown(self):
        """An unknown format has no extension."""
        self.assertEqual("", sppasFiles.get_default_extension("UNKNOWN"))
        self.assertEqual([], sppasFiles.get_informat_extensions("UNKNOWN"))
        self.assertEqual([], sppasFiles.get_outformat_extensions("UNKNOWN"))

# ---------------------------------------------------------------------------


class TestSpeechToTextInputs(unittest.TestCase):
    """The annotated file which is given to the transcription of the speech."""

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_autils_")

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_format_without_writer(self):
        """A file with a format which can be read, but not written, is an input."""
        _audio = os.path.join(self.folder, "audio.wav")
        with wave.open(_audio, "wb") as fp:
            fp.setnchannels(1)
            fp.setsampwidth(2)
            fp.setframerate(16000)
            fp.writeframes(bytes(3200))
        with unittest.mock.patch.object(transcribe_ipus, "WhisperSTT"):
            _stt = transcribe_ipus.WhisperSTTonIPUs()
        _channel, _tier = _stt.get_inputs([_audio, os.path.join(DATA, "sample-demo.trs")])
        self.assertIsNotNone(_channel)
        self.assertIsNotNone(_tier)
        self.assertGreater(len(_tier), 0)


if __name__ == "__main__":
    unittest.main()
