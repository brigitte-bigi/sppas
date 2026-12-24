"""
:filename: tests.plugins.test_audioseg.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the plugin AudioSegmenter.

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
import subprocess
import sys
import tempfile
import unittest
import wave

from sppas.core.config import paths
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.videodata import sppasVideoReader

from tests.videodata.test_video import create_video

# ---------------------------------------------------------------------------


class TestAudioSegmenter(unittest.TestCase):
    """The plugin is launched like the plugins manager does."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.output = os.path.join(self.temp, "audio-IPUs")
        self.audio = os.path.join(self.temp, "audio.wav")
        with wave.open(self.audio, "wb") as fp:
            fp.setnchannels(1)
            fp.setsampwidth(2)
            fp.setframerate(16000)
            fp.writeframes(bytes(2 * 16000 * 3))

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def run_plugin(self, contents, *options):
        """Segment the audio with intervals of 1 second, and return what is printed."""
        trs = sppasTranscription("test")
        tier = trs.create_tier("IPUs")
        for i, content in enumerate(contents):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1)))),
                                   sppasLabel(sppasTag(content)))
        sppasTrsRW(os.path.join(self.temp, "audio-ipus.xra")).write(trs)

        script = os.path.join(paths.plugins, "audioseg-3.4", "audioseg.py")
        result = subprocess.run([sys.executable, script, "-i", self.audio, "-t", "IPUs", "-p", "ipus",
                                 "-e", ".xra"] + list(options),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(0, result.returncode, result.stderr)
        return result.stdout

    # -----------------------------------------------------------------------

    def test_no_track(self):
        """The directory is removed if there is no track."""
        printed = self.run_plugin(["#", "#"])
        self.assertIn("No track extracted", printed)
        self.assertFalse(os.path.exists(self.output))
        # so the plugin can be launched again
        self.run_plugin(["#", "#"])
        self.assertEqual(["audio-ipus.xra", "audio.wav"], sorted(os.listdir(self.temp)))

    # -----------------------------------------------------------------------

    def test_tracks(self):
        printed = self.run_plugin(["#", "bonjour", "salut"])
        self.assertIn("2 tracks were extracted", printed)
        self.assertEqual(["0001_bonjour.wav", "0001_bonjour.xra", "0002_salut.wav", "0002_salut.xra"],
                         sorted(os.listdir(self.output)))

    # -----------------------------------------------------------------------

    def test_video(self):
        create_video(os.path.join(self.temp, "audio.mp4"), nb=75)
        self.run_plugin(["#", "bonjour"], "--video")
        reader = sppasVideoReader()
        reader.open(os.path.join(self.output, "0001_bonjour.mp4"))
        self.assertEqual((160, 90), reader.get_size())
        self.assertGreaterEqual(reader.get_nframes(), 25)
        reader.close()

    # -----------------------------------------------------------------------

    def test_video_too_short(self):
        """The files of the track are kept, even if there is no video for it."""
        create_video(os.path.join(self.temp, "audio.mp4"), nb=10)
        printed = self.run_plugin(["#", "bonjour"], "--video")
        self.assertIn("video seek failed", printed)
        self.assertIn("1 tracks were extracted", printed)
        self.assertEqual(["0001_bonjour.wav", "0001_bonjour.xra"], sorted(os.listdir(self.output)))

    # -----------------------------------------------------------------------

    def test_numbers_of_tracks(self):
        """Each track has its own number, even if there is no video for some of them."""
        create_video(os.path.join(self.temp, "audio.mp4"), nb=10)
        printed = self.run_plugin(["bonjour", "salut", "merci"], "--video")
        self.assertEqual(2, printed.count("video seek failed"))
        self.assertIn("3 tracks were extracted", printed)
        self.assertEqual(["0001_bonjour.mp4", "0001_bonjour.wav", "0001_bonjour.xra",
                          "0002_salut.wav", "0002_salut.xra", "0003_merci.wav", "0003_merci.xra"],
                         sorted(os.listdir(self.output)))
        for number, name in (("0001", "bonjour"), ("0002", "salut"), ("0003", "merci")):
            trs = sppasTrsRW(os.path.join(self.output, number + "_" + name + ".xra")).read()
            self.assertEqual("IPUs-" + number, trs[0].get_name())
