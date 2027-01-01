# -*- coding: utf8 -*-
"""
:filename: tests.annotations.test_stopwords.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test of the lists of stop-words.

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

import os
import shutil

from sppas.core.coreutils import IOExtensionError
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.annotationsexc import EmptyInputError
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.annotationsexc import TooSmallInputError
from sppas.src.annotations.StopWords.sppasstpwds import sppasStopWords
from sppas.src.annotations.StopWords.stpwds import StopWords

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------


class StopWordsTestCase(FolderTestCase):
    """A tier with 8 different tokens, in which only "le" is frequent."""

    def setUp(self):
        super(StopWordsTestCase, self).setUp()
        self.tier = self.create_tier("le chat euh", "le chien #", "le rat noir", "le", "un loup")

    # -----------------------------------------------------------------------

    @staticmethod
    def create_tier(*texts):
        """Return a tier with an annotation for each text, and a label for each token."""
        tier = sppasTier("TokensAlign")
        for i, text in enumerate(texts):
            tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1)))),
                [sppasLabel(sppasTag(token)) for token in text.split()])

        return tier

# ---------------------------------------------------------------------------


class TestStopWords(StopWordsTestCase):
    """The list of stop-words."""

    def test_load(self):
        """The words of a file are added to the list, or they replace it."""
        french = self.write("le\neuh\n", "fra.stp")
        stops = StopWords()
        stops.load(french)
        stops.load(self.write("the\n", "eng.stp"))
        self.assertEqual(["euh", "le", "the"], sorted(stops))
        stops.load(french, merge=False)
        self.assertEqual(["euh", "le"], sorted(stops))

    # -----------------------------------------------------------------------

    def test_copy(self):
        """The copy has the same words and the same alpha, and the list does not change with it."""
        stops = StopWords()
        stops.add("euh")
        stops.set_alpha(2.)
        copied = stops.copy()
        self.assertEqual(["euh"], sorted(copied))
        self.assertEqual(2., copied.get_alpha())
        copied.add("le")
        self.assertEqual(["euh"], sorted(stops))

    # -----------------------------------------------------------------------

    def test_copy_a_case_sensitive_list(self):
        """The case of the words is kept, and the one of the words added to the copy too."""
        stops = StopWords(case_sensitive=True)
        stops.add("Le")
        stops.add("le")
        copied = stops.copy()
        self.assertEqual(["Le", "le"], sorted(copied))
        self.assertTrue(copied.add("LE"))
        self.assertEqual(["LE", "Le", "le"], sorted(copied.copy()))

    # -----------------------------------------------------------------------

    def test_evaluate(self):
        """The frequent tokens of a tier are added; a silence is not a token."""
        stops = StopWords()
        stops.add("euh")
        self.assertEqual(1, stops.evaluate(self.tier))
        self.assertEqual(["euh", "le"], sorted(stops))
        self.assertEqual(8, stops.get_v())
        self.assertEqual(0.25, stops.get_threshold())

        self.assertEqual(1, stops.evaluate(self.tier, merge=False))
        self.assertEqual(["le"], sorted(stops))

    # -----------------------------------------------------------------------

    def test_evaluate_published_speaker(self):
        """A word of the speaker AB of the publication is a stop-word if it occurs more than 15 times.

        The speaker AB has a vocabulary of 874 words, and 6642 occurrences.

        """
        texts = ["fifteen " * 15, "sixteen " * 16, "frequent " * 5740]
        texts.extend(["word{:d}".format(i) for i in range(871)])
        stops = StopWords()
        stops.evaluate(self.create_tier(*texts))
        self.assertEqual(874, stops.get_v())
        self.assertEqual(["frequent", "sixteen"], sorted(stops))

    # -----------------------------------------------------------------------

    def test_evaluate_ignores_the_case(self):
        """The occurrences of a token are counted together, except if the list is case-sensitive."""
        tier = self.create_tier("Le chat", "le chien", "LE rat", "un loup")
        stops = StopWords()
        self.assertEqual(1, stops.evaluate(tier))
        self.assertEqual(["le"], sorted(stops))
        self.assertEqual(6, stops.get_v())

        stops = StopWords(case_sensitive=True)
        self.assertEqual(0, stops.evaluate(tier))
        self.assertEqual(8, stops.get_v())

    # -----------------------------------------------------------------------

    def test_evaluate_ignores_the_empty_labels(self):
        """An empty label is not a token."""
        for ann in self.tier:
            ann.append_label(sppasLabel(sppasTag("")))
        stops = StopWords()
        self.assertEqual(1, stops.evaluate(self.tier))
        self.assertEqual(["le"], sorted(stops))
        self.assertEqual(8, stops.get_v())

    # -----------------------------------------------------------------------

    def test_evaluate_ignores_the_symbols(self):
        """A symbol of an orthographic transcription is not a token."""
        for symbol in ("#", "+", "@", "*", "dummy"):
            for ann in self.tier:
                ann.append_label(sppasLabel(sppasTag(symbol)))
        stops = StopWords()
        self.assertEqual(1, stops.evaluate(self.tier))
        self.assertEqual(["le"], sorted(stops))
        self.assertEqual(8, stops.get_v())

        # They have no result
        result = sppasStopWords().make_stp_tier(self.tier)
        self.assertEqual([3, 2, 3, 1, 2], [len(ann.get_labels()) for ann in result])

    # -----------------------------------------------------------------------

    def test_evaluate_symbols_of_phonemes(self):
        """The symbols which are specific to the phonemes are tokens: they are English words."""
        tier = self.create_tier("the", "laugh", "the", "noise", "the", "sil", "the", "sp")
        stops = StopWords()
        self.assertEqual(1, stops.evaluate(tier))
        self.assertEqual(["the"], sorted(stops))
        self.assertEqual(5, stops.get_v())

        result = sppasStopWords().make_stp_tier(tier)
        self.assertEqual([1] * 8, [len(ann.get_labels()) for ann in result])

    # -----------------------------------------------------------------------

    def test_evaluate_number_of_tokens(self):
        """The minimum is a number of tokens, and it is not required if alpha is 0."""
        stops = StopWords()
        self.assertEqual(1, stops.evaluate(self.create_tier("le chat le chien le rat un loup")))

        with self.assertRaises(TooSmallInputError):
            stops.evaluate(self.create_tier("le", "chat", "le", "chien", "#"))

        stops.set_alpha(0.)
        self.assertEqual(0, stops.evaluate(self.create_tier("le", "chat", "le", "chien")))

    # -----------------------------------------------------------------------

    def test_evaluate_added_entries(self):
        """A token which is already in the list is not an added one."""
        stops = StopWords()
        stops.add("le")
        self.assertEqual(0, stops.evaluate(self.tier))
        self.assertEqual(["le"], sorted(stops))

    # -----------------------------------------------------------------------

    def test_evaluate_without_tokens(self):
        """There is no tier, no annotation, or no token."""
        stops = StopWords()
        with self.assertRaises(EmptyInputError):
            stops.evaluate(None)
        with self.assertRaises(EmptyInputError):
            stops.evaluate(self.create_tier())
        self.assertEqual(0, stops.evaluate(self.create_tier("#", "+", "", "#", "#", "#")))

# ---------------------------------------------------------------------------


class TestsppasStopWords(StopWordsTestCase):
    """The automatic annotation."""

    def stops(self, annotator):
        """Return the tokens the annotation indicates as stop-words (list of str)."""
        tokens = list()
        for ann in annotator.make_stp_tier(self.tier):
            for label in ann.get_labels():
                if label.get_best().get_typed_content() is True:
                    tokens.append(label.get_key())

        return tokens

    # -----------------------------------------------------------------------

    def test_make_stp_tier(self):
        """The stop-words are the ones of the file and the frequent tokens."""
        self.write("euh\nun\n", "fra.stp")
        annotator = sppasStopWords()
        annotator.load_resources(self.path_of("fra.vocab"))
        self.assertEqual(["le", "euh", "le", "le", "le", "un"], self.stops(annotator))

        # Without a file, there is no error and the previous list is not kept.
        annotator.load_resources(self.path_of("missing.vocab"))
        self.assertEqual(["le", "le", "le", "le"], self.stops(annotator))

    # -----------------------------------------------------------------------

    def write_tier(self, tier, name):
        """Write a file with the tier, and return its name."""
        trs = sppasTranscription("trs")
        trs.append(tier)
        sppasTrsRW(self.path_of(name)).write(trs)

        return self.path_of(name)

    # -----------------------------------------------------------------------

    def test_run(self):
        """The result is saved in a file; the extension of the input is in upper or lower case."""
        filename = self.write_tier(self.tier, "test-palign.xra")
        upper = self.path_of("UPPER-palign.XRA")
        shutil.copy(filename, upper)
        output = self.path_of("test-stops.xra")
        for name in (filename, upper):
            self.assertEqual([output], sppasStopWords().run([name], output))
            tier = sppasTrsRW(output).read().find("IsStopWord")
            tags = [[label.get_best().get_typed_content() for label in ann.get_labels()] for ann in tier]
            self.assertEqual([[True, False, False], [True, False], [True, False, False], [True], [False, False]], tags)

    # -----------------------------------------------------------------------

    def test_run_without_tokens(self):
        """No file is created if there is no token, whatever alpha."""
        filename = self.write_tier(self.create_tier("#", "+", "", "#", "#", "#"), "test-palign.xra")
        output = self.path_of("test-stops.xra")
        for alpha in (0., 0.5):
            annotator = sppasStopWords()
            annotator.set_alpha(alpha)
            with self.assertRaises(EmptyOutputError):
                annotator.run([filename], output)
            self.assertFalse(os.path.exists(output))

    # -----------------------------------------------------------------------

    def test_run_unknown_extension(self):
        """The error is the one of the extension."""
        with self.assertRaises(IOExtensionError):
            sppasStopWords().run([self.write("le chat", "test.unknown")])
