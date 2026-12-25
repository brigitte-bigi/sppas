# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_diagnosis.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the diagnosis of the files to annotate.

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

from __future__ import annotations
import os
import shutil
import tempfile
import unittest
import unittest.mock
import wave

from sppas.core.config import annots
from sppas.core.config import cfg
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.baseannot import sppasBaseAnnotation
from sppas.src.annotations.diagnosis import sppasDiagnosis
from sppas.src.annotations.report import sppasAnnReport

# ---------------------------------------------------------------------------


class DiagnosisCase(unittest.TestCase):
    """A folder for the files of the tests."""

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_diagnosis_")

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def path(self, name: str) -> str:
        """Return the name of a file of the folder, with its path."""
        return os.path.join(self.folder, name)

    # -----------------------------------------------------------------------

    def write(self, name: str, content: bytes) -> str:
        """Write a file in the folder, and return its name."""
        with open(self.path(name), "wb") as fp:
            fp.write(content)
        return self.path(name)

    # -----------------------------------------------------------------------

    def write_audio(self, name: str, channels: int = 1, sampwidth: int = 2, framerate: int = 16000) -> str:
        """Write an audio file of 0.1 second, and return its name."""
        with wave.open(self.path(name), "wb") as fp:
            fp.setnchannels(channels)
            fp.setsampwidth(sampwidth)
            fp.setframerate(framerate)
            fp.writeframes(bytes(channels * sampwidth * (framerate // 10)))
        return self.path(name)

    # -----------------------------------------------------------------------

    def write_trs(self, name: str) -> str:
        """Write an annotated file, and return its name."""
        _trs = sppasTranscription("trs")
        _tier = _trs.create_tier("transcription")
        _tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
                                sppasLabel(sppasTag("\u00e9t\u00e9")))
        sppasTrsRW(self.path(name)).write(_trs)
        return self.path(name)

    # -----------------------------------------------------------------------

    def assert_status(self, expected: int, filename: str) -> str:
        """Check the status of the diagnosis of a file, and return its message."""
        _status, _message = sppasDiagnosis.check_file(filename)
        self.assertEqual(expected, _status, "{:s}: {:s}".format(filename, _message))
        self.assertGreater(len(_message), 0)
        return _message

# ---------------------------------------------------------------------------


class TestCheckFile(DiagnosisCase):
    """The files which are not diagnosed from their content."""

    def test_missing(self):
        """A file which does not exist is an error."""
        self.assert_status(annots.error, self.path("missing.wav"))

    # -----------------------------------------------------------------------

    def test_unknown_extension(self):
        """A file with an unknown extension is an error."""
        _message = self.assert_status(annots.error, self.write("file.unknown", b"content"))
        self.assertIn(".unknown", _message)

# ---------------------------------------------------------------------------


class TestAudio(DiagnosisCase):
    """The diagnosis of an audio file."""

    def test_valid(self):
        """One channel, 16 bits and 16000 Hz is what is expected."""
        self.assert_status(annots.ok, self.write_audio("audio.wav"))

    # -----------------------------------------------------------------------

    def test_warning(self):
        """More than what is expected, or a name to change, is a warning."""
        self.assert_status(annots.warning, self.write_audio("audio.wav", framerate=44100))
        self.assert_status(annots.warning, self.write_audio("audio.wav", sampwidth=4))
        self.assert_status(annots.warning, self.write_audio("an audio.wav"))
        self.assert_status(annots.warning, self.write_audio("audio-\u00e9.wav"))

    # -----------------------------------------------------------------------

    def test_error(self):
        """Two channels, or less than what is expected, is an error."""
        self.assert_status(annots.error, self.write_audio("audio.wav", channels=2))
        self.assert_status(annots.error, self.write_audio("audio.wav", sampwidth=1))
        self.assert_status(annots.error, self.write_audio("audio.wav", framerate=8000))
        self.assert_status(annots.error, self.write("audio.wav", b"not an audio"))

    # -----------------------------------------------------------------------

    def test_error_and_name(self):
        """An error is still an error, whatever the name of the file is."""
        _expected = self.assert_status(annots.error, self.write_audio("audio.wav", channels=2))
        for _name in ("an audio.wav", "audio-\u00e9.wav", "an audio-\u00e9.wav"):
            _message = self.assert_status(annots.error, self.write_audio(_name, channels=2))
            self.assertTrue(_message.startswith(_expected), _message)
            self.assertGreater(len(_message), len(_expected))
            self.assert_status(annots.error, self.write_audio(_name, sampwidth=1))
            self.assert_status(annots.error, self.write_audio(_name, framerate=8000))

# ---------------------------------------------------------------------------


class TestAnnotated(DiagnosisCase):
    """The diagnosis of an annotated file."""

    def test_valid(self):
        """An annotated file is valid."""
        for _name in ("trs.xra", "trs.TextGrid", "trs.eaf", "trs.txt", "trs.csv", "trs.mrk"):
            self.assert_status(annots.ok, self.write_trs(_name))

    # -----------------------------------------------------------------------

    def test_name(self):
        """A name to change is a warning."""
        self.assert_status(annots.warning, self.write_trs("a trs.xra"))
        self.assert_status(annots.warning, self.write_trs("trs-\u00e9.xra"))

# ---------------------------------------------------------------------------


@unittest.skipUnless(cfg.feature_installed("video"), "The feature video is not enabled")
class TestImageVideo(DiagnosisCase):
    """The diagnosis of an image and of a video."""

    def write_image(self, name: str) -> str:
        """Write an image, and return its name."""
        from sppas.src.imgdata import sppasImage
        sppasImage(0).blank_image(w=64, h=48).write(self.path(name))
        return self.path(name)

    # -----------------------------------------------------------------------

    def write_video(self, name: str) -> str:
        """Write a video of 30 images, and return its name."""
        from sppas.src.imgdata import sppasImage
        from sppas.src.videodata import sppasVideoWriter
        _writer = sppasVideoWriter()
        _writer.set_size(64, 48)
        _writer.set_fps(25)
        _writer.open(self.path(name))
        for _ in range(30):
            _writer.write(sppasImage(0).blank_image(w=64, h=48))
        _writer.close()
        return self.path(name)

    # -----------------------------------------------------------------------

    def test_image(self):
        """An image is valid if opencv can open it."""
        for _name in ("image.jpg", "image.png"):
            self.assert_status(annots.ok, self.write_image(_name))
        self.assert_status(annots.error, self.write("wrong.jpg", b"not an image"))
        self.assert_status(annots.error, self.write("empty.png", b""))

    # -----------------------------------------------------------------------

    def test_image_is_not_decoded(self):
        """The image is not read by the diagnosis: the annotation does it."""
        import cv2
        _filename = self.write_image("image.png")
        with unittest.mock.patch.object(cv2, "imread") as _imread:
            self.assert_status(annots.ok, _filename)
        _imread.assert_not_called()

    # -----------------------------------------------------------------------

    def test_video(self):
        """A video is valid if it can be opened."""
        self.assert_status(annots.ok, self.write_video("video.mp4"))
        self.assert_status(annots.error, self.write("wrong.mp4", b"not a video"))
        self.assert_status(annots.error, self.write("empty.mp4", b""))

# ---------------------------------------------------------------------------


class AnnotationOfTest(sppasBaseAnnotation):
    """An annotation which creates no file."""

    def run(self, input_files: list, output: str | None = None, **kwargs) -> list:
        """Return an empty list: nothing is created."""
        return list()

# ---------------------------------------------------------------------------


class TestReport(DiagnosisCase):
    """The diagnosis which is written in the report of an annotation."""

    def test_batch_processing(self):
        """The report has the diagnosis of each file to annotate."""
        _stereo = self.write_audio("a stereo.wav", channels=2)
        _wrong = self.write("wrong.xra", b"not an xml file")
        _valid = self.write_trs("valid.xra")
        _report = sppasAnnReport()
        _report.create(self.path("report.txt"))
        AnnotationOfTest("rms.json", _report).batch_processing([(_stereo, _wrong), _valid])
        _report.close()

        with open(self.path("report.txt"), encoding="utf-8") as fp:
            _content = fp.read()
        for _filename in (_stereo, _wrong, _valid):
            _message = sppasDiagnosis.check_file(_filename)[1]
            self.assertIn(os.path.basename(_filename) + ": " + _message, _content)


if __name__ == "__main__":
    unittest.main()
