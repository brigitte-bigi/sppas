# -*- coding: utf8 -*-
"""
:filename: tests.annotations.test_speechseg.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Speech Segmentation automatic annotation.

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

import glob
import json
import math
import os
import struct
import tempfile
import unittest
import wave
from unittest.mock import patch

from sppas.core.config import paths
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations import sppasAlign
from sppas.src.annotations import sppasSpeechSeg
from sppas.src.annotations.RMS import IntervalsRMS
from sppas.src.structs import sppasOption
from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------


class TestSpeechSeg(FolderTestCase):
    """The speech segmentation with the basic aligner and a small dictionary."""

    def setUp(self):
        super(TestSpeechSeg, self).setUp()
        self.framerate = 16000

        resources = self.path_of("resources")
        os.makedirs(os.path.join(resources, "vocab"))
        os.makedirs(os.path.join(resources, "dict"))
        os.makedirs(os.path.join(resources, "models", "models-fra"))
        self.write("le\nchat\nnoir\n", os.path.join("resources", "vocab", "fra.vocab"))
        self.write("le [le] l @\nchat [chat] S a\nnoir [noir] n w a R\n",
                   os.path.join("resources", "dict", "fra.dict"))

        # The temporary folders of the annotation are created in the one of the test
        self.workdir = self.path_of("work")
        os.mkdir(self.workdir)

        # Without any acoustic model, only the basic aligner can be used
        original = sppasAlign.load_resources

        def load_resources(align, *args, **kwargs):
            original(align, *args, **kwargs)
            align.set_aligner("basic")

        self.addCleanup(setattr, paths, "resources", paths.resources)
        paths.resources = resources
        for patcher in (patch.object(tempfile, "tempdir", self.workdir),
                        patch.object(sppasAlign, "load_resources", load_resources)):
            patcher.start()
            self.addCleanup(patcher.stop)

        self.seg = sppasSpeechSeg()
        self.seg.load_resources("fra")

    # -----------------------------------------------------------------------

    def write_audio(self, name, amplitudes):
        """Write an audio file, and return its name.

        :param name: (str) Name of the file
        :param amplitudes: (list of int) Amplitude of the signal, for each half second
        :return: (str)

        """
        nb = self.framerate // 2
        frames = bytearray()
        for i in range(len(amplitudes) * nb):
            frames += struct.pack("<h", int(amplitudes[i // nb] * math.sin(i * 0.3)))
        with open(self.path_of(name), "wb") as fd:
            with wave.open(fd, "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(self.framerate)
                audio.writeframes(bytes(frames))
        return self.path_of(name)

    # -----------------------------------------------------------------------

    def write_ipus(self, name, ipus):
        """Write a file with the transcribed IPUs, and return its name.

        :param name: (str) Name of the file
        :param ipus: (list) Begin, end and text of each IPU
        :return: (str)

        """
        trs = sppasTranscription("trs")
        tier = trs.create_tier("Transcription")
        for begin, end, text in ipus:
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                                   sppasLabel(sppasTag(text)))
        sppasTrsRW(self.path_of(name)).write(trs)
        return self.path_of(name)

    # -----------------------------------------------------------------------

    def write_inputs(self, name="speaker", audio_ext=".wav", annot_ext=".xra"):
        """Write the audio and the transcription of 3 words, and return their names."""
        audio = self.write_audio(name + audio_ext, [100, 100, 3000, 5000, 9000, 9000, 100, 100])
        ipus = self.write_ipus(name + annot_ext, [(0., 1., "#"), (1., 3., "le chat noir"), (3., 4., "#")])
        return [audio, ipus]

    # -----------------------------------------------------------------------

    @staticmethod
    def contents(tier):
        """Return the content of the first label of each annotation (list)."""
        return [ann.get_labels()[0].get_best().get_typed_content() for ann in tier]

    # -----------------------------------------------------------------------

    def test_configuration_file(self):
        """The name of the configuration file is the one of the folder, including its case."""
        with patch("sppas.src.annotations.SpeechSeg.sppasspeechseg.sppasBaseAnnotation.__init__",
                   side_effect=InterruptedError) as init:
            with self.assertRaises(InterruptedError):
                sppasSpeechSeg()
        self.assertIn(init.call_args[0][0], os.listdir(paths.etc))

    # -----------------------------------------------------------------------

    def test_run(self):
        """The result is a file, or a transcription if there is no output name."""
        phonemes = ["sil", "l", "@", "S", "a", "n", "w", "a", "R", "sil"]
        output = self.path_of("speaker-sppasseg.xra")
        self.assertEqual([output], self.seg.run(self.write_inputs(), output))
        for trs in (sppasTrsRW(output).read(), self.seg.run(self.write_inputs())):
            self.assertEqual(phonemes, self.contents(trs.find("PhonAlign")))
            self.assertEqual(["#", "le", "chat", "noir", "#"], self.contents(trs.find("TokensAlign")))

    # -----------------------------------------------------------------------

    def test_json_of_several_files(self):
        """The result of a file does not contain the one of the previous file."""
        self.seg.set_output_json(True)
        first = self.seg.run(self.write_inputs())
        self.assertEqual(["le", "chat", "noir"], [word[0] for word in first["words"].values()])

        audio = self.write_audio("other.wav", [3000] * 4)
        ipus = self.write_ipus("other.xra", [(0., 0.5, "#"), (0.5, 2., "chat")])
        output = self.path_of("other-sppasseg")
        self.assertEqual([output + ".json"], self.seg.run([audio, ipus], output))
        second = json.loads(self.read("other-sppasseg.json"))
        self.assertEqual(["chat"], [word[0] for word in second["words"].values()])
        self.assertEqual(["sil", "S", "a"], [phoneme[0] for phoneme in second["phonemes"].values()])
        self.assertEqual(3, len(first["words"]))

    # -----------------------------------------------------------------------

    def test_option_predictsil(self):
        """The option adds a silence at the end of each token, except the last one."""
        option = sppasOption("predictsil")
        option.set_type("bool")
        option.set_value("True")

        received = list()
        original = sppasAlign.convert

        def convert(align, tier_phon, *args):
            received.append([tag.get_content() for label in tier_phon[1].get_labels() for tag, score in label])
            return original(align, tier_phon, *args)

        with patch.object(sppasAlign, "convert", convert):
            self.seg.run(self.write_inputs())
            self.seg.fix_options([option])
            self.seg.run(self.write_inputs())
        self.assertEqual(["l-@", "S-a", "n-w-a-R"], received[0])
        self.assertEqual(["l-@", "l-@-sil", "S-a", "S-a-sil", "n-w-a-R"], received[1])

    # -----------------------------------------------------------------------

    def test_intensity(self):
        """The intensity increases with the RMS, and the highest RMS is not kept."""
        audio = self.write_audio("quiet.wav", [100] * 32)
        ipus = self.write_ipus("quiet.xra", [(0., 16., " ".join(["chat"] * 8))])

        # The 3 first ones are lower than the average minus the standard deviation
        values = [100., 1500., 2500.] + [5000., 5100., 5200.] * 4 + [9000.]
        calls = list()
        for value in values:
            calls.extend([value, value])
        with patch.object(IntervalsRMS, "get_rms", side_effect=calls):
            trs = self.seg.run([audio, ipus])
        intensities = self.contents(trs.find("Intensity"))
        self.assertEqual(16, len(intensities))
        self.assertEqual([1, 2, 3], intensities[:3])
        self.assertEqual(9, intensities[-1])

    # -----------------------------------------------------------------------

    def test_working_folder(self):
        """The temporary folder is deleted, whether the alignment fails or not."""
        self.seg.run(self.write_inputs())
        self.assertEqual([], glob.glob(os.path.join(self.workdir, "*")))

        with patch.object(sppasAlign, "convert", side_effect=ValueError("no alignment")):
            with self.assertRaises(ValueError):
                self.seg.run(self.write_inputs())
        self.assertEqual([], glob.glob(os.path.join(self.workdir, "*")))

    # -----------------------------------------------------------------------

    def test_extensions_of_inputs(self):
        """All the expected extensions are accepted, whatever their case."""
        for audio_ext, annot_ext in ((".WAV", ".xra"), (".wave", ".TextGrid"), (".wav", ".textgrid")):
            with self.subTest(audio=audio_ext, annot=annot_ext):
                trs = self.seg.run(self.write_inputs("ext", audio_ext, annot_ext))
                self.assertEqual(["#", "le", "chat", "noir", "#"], self.contents(trs.find("TokensAlign")))

    # -----------------------------------------------------------------------

    def test_json_filename(self):
        """Only the extension of the output name is changed."""
        for output, expected in (("rec.v2-sppasseg", "rec.v2-sppasseg.json"),
                                 ("rec-sppasseg", "rec-sppasseg.json"),
                                 ("my.xra.files/rec.xra", "my.xra.files/rec.json"),
                                 ("rec.TextGrid", "rec.json"),
                                 ("rec.json", "rec.json")):
            self.assertEqual(expected, self.seg.fix_out_file_json_ext(output))

        self.seg.set_output_json(True)
        self.assertEqual([self.path_of("rec.v2-sppasseg.json")],
                         self.seg.run_for_batch_processing(self.write_inputs("rec.v2")))
