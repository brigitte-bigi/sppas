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

from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.src.annotations.StopWords.sppasstpwds import sppasStopWords
from sppas.src.annotations.StopWords.stpwds import StopWords

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------


class StopWordsTestCase(FolderTestCase):
    """A tier with 8 different tokens, in which only "le" is frequent."""

    def setUp(self):
        super(StopWordsTestCase, self).setUp()
        self.tier = sppasTier("tokens")
        for i, text in enumerate(("le chat euh", "le chien #", "le rat noir", "le", "un loup")):
            self.tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1)))),
                [sppasLabel(sppasTag(token)) for token in text.split()])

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
