# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_language.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the language indicated in the result of the annotations.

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
import unittest
from unittest import mock

from sppas.core.config import cfg
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.Align.sppasalign import sppasAlign
from sppas.src.annotations.OtherRepet.sppasrepet import sppasOtherRepet
from sppas.src.annotations.Phon.sppasphon import sppasPhon
from sppas.src.annotations.SelfRepet.sppasrepet import sppasSelfRepet
from sppas.src.annotations.SpeechSeg.sppasspeechseg import sppasSpeechSeg
from sppas.src.annotations.SpkLexRep.sppaslexrep import sppasLexRep
from sppas.src.annotations.StopWords.sppasstpwds import sppasStopWords
from sppas.src.annotations.Syll.sppassyll import sppasSyll
from sppas.src.annotations.TextNorm.sppastextnorm import sppasTextNorm

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestLanguage(FolderTestCase):
    """The result of an annotation which requires a language indicates it."""

    def setUp(self):
        super(TestLanguage, self).setUp()

        # The resources of a language, without the ones of SPPAS
        for folder in ("vocab", "dict", "repl", "num", "models", os.path.join("models", "models-fra")):
            os.mkdir(self.path_of(folder))
        self.vocab = self.write("le\nchat\n", os.path.join("vocab", "fra.vocab"))
        self.stops = self.write("le\n", os.path.join("vocab", "fra.stp"))
        self.dict = self.write("le [] l @\nchat [] S a\n", os.path.join("dict", "fra.dict"))
        self.rules = self.write("PHONCLASS @ V\nPHONCLASS a V\nPHONCLASS l L\nPHONCLASS S F\n", "rules.txt")
        self.model = self.path_of(os.path.join("models", "models-fra"))

        self.audio = self.path_of("sample.wav")
        shutil.copy(os.path.join(DATA, "oriana1.wav"), self.audio)
        self.ortho = self.write_tier("ortho.xra", "Transcription", ["le chat"])
        self.tokens = self.write_tier("token.xra", "Tokens", ["le chat"])
        self.phones = self.write_tier("phon.xra", "Phones", ["l-@ S-a"])
        self.phonalign = self.write_tier("palign.xra", "PhonAlign", ["#", "l", "@", "S", "a", "#"])
        self.tokensalign = self.write_tier("talign.xra", "TokensAlign", ["#", "le", "chat", "#", "le", "chat", "#"])

        for module in ("TextNorm.sppastextnorm", "SpeechSeg.sppasspeechseg"):
            patcher = mock.patch("sppas.src.annotations." + module + ".paths", mock.Mock(resources=self.folder))
            patcher.start()
            self.addCleanup(patcher.stop)

    # -----------------------------------------------------------------------

    def write_tier(self, filename, name, contents):
        """Write a file with a tier: an annotation lasts 0.5 second.

        :param filename: (str) Name of the file to create
        :param name: (str) Name of the tier
        :param contents: (list of str) The labels of each annotation, separated by a whitespace
        :return: (str) Full name of the file

        """
        trs = sppasTranscription()
        tier = trs.create_tier(name=name)
        for i, content in enumerate(contents):
            location = sppasLocation(sppasInterval(sppasPoint(i * 0.5), sppasPoint((i + 1) * 0.5)))
            if name == "Transcription":
                labels = [sppasLabel(sppasTag(content))]
            else:
                labels = [sppasLabel(sppasTag(text)) for text in content.split()]
            tier.create_annotation(location, labels)
        sppasTrsRW(self.path_of(filename)).write(trs)

        return self.path_of(filename)

    # -----------------------------------------------------------------------

    def check_language(self, annotator, input_files, code, name):
        """Run the annotation and check the language in the file it created."""
        result = sppasTrsRW(annotator.run(input_files, self.path_of("result.xra"))[0]).read()
        self.assertEqual("iso639-3", result.get_meta("language_iso"))
        self.assertEqual(code, result.get_meta("language_code_0"))
        self.assertEqual(name, result.get_meta("language_name_0"))
        self.assertEqual("https://iso639-3.sil.org/code/" + code, result.get_meta("language_url_0"))

    # -----------------------------------------------------------------------

    def test_language_of_the_resources(self):
        """The language is the one given with the resources."""
        aligned = [self.tokensalign]
        for annotation, resource, input_files in (
                (sppasTextNorm, self.vocab, [self.ortho]),
                (sppasPhon, self.dict, [self.tokens]),
                (sppasAlign, self.model, [self.phones, self.tokens]),
                (sppasSyll, self.rules, [self.phonalign]),
                (sppasStopWords, self.stops, aligned),
                (sppasSelfRepet, self.stops, aligned),
                (sppasOtherRepet, self.stops, [aligned, aligned]),
                (sppasLexRep, self.stops, [aligned, aligned])):
            for lang, code, name in (("fra", "fra", "Français"), ("dut", "dut", "Undetermined"),
                                     ("und", "und", "Undetermined")):
                with self.subTest(annotation=annotation.__name__, lang=lang):
                    annotator = annotation()
                    annotator.load_resources(resource, lang=lang)
                    self.check_language(annotator, input_files, code, name)

    # -----------------------------------------------------------------------

    def test_without_language(self):
        """The language is undetermined if it is not given with the resources."""
        annotator = sppasStopWords()
        annotator.load_resources(self.stops)
        self.check_language(annotator, [self.tokensalign], "und", "Undetermined")

    # -----------------------------------------------------------------------

    def test_speech_segmentation(self):
        """The language of the speech segmentation is the one of its annotations."""
        annotator = sppasSpeechSeg()
        annotator.load_resources("fra")
        self.check_language(annotator, [self.audio, self.ortho], "fra", "Français")

    # -----------------------------------------------------------------------

    @unittest.skipUnless(cfg.feature_installed("stt"), "Speech-To-Text is not installed")
    def test_speech_to_text(self):
        """The language is indicated with its iso639-3 code, not the one of Whisper."""
        from sppas.src.annotations.SpeechToText.sppasstt import sppasSpeechToText
        from sppas.src.annotations.SpeechToText.whisperstt import WhisperSTT

        ipus = self.write_tier("ipus.xra", "IPUs", ["#", "ipu_1"])
        with mock.patch.object(WhisperSTT, "_load_model"), \
                mock.patch.object(WhisperSTT, "enabled", True), \
                mock.patch.object(WhisperSTT, "transcribe", return_value="le chat"):
            annotator = sppasSpeechToText()
            # Whisper has to detect a language it does not know
            for lang, code, name in (("fra", "fra", "Français"), ("nan", "und", "Undetermined"),
                                     ("und", "und", "Undetermined")):
                with self.subTest(lang=lang):
                    annotator.load_resources(lang=lang)
                    self.check_language(annotator, [self.audio, ipus], code, name)
