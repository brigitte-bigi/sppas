# -*- coding: utf8 -*-
"""
:filename: tests.annotations.test_selfrepet.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Self-Repetitions automatic annotation.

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

    Copyright (C) 2011-2021  Brigitte Bigi, CNRS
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

import unittest
import os

from sppas.core.config import paths
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.src.anndata.aio.aioutils import serialize_labels
from sppas.src.resources import sppasVocabulary

from sppas.src.annotations.SelfRepet.datastructs import DataRepetition
from sppas.src.annotations.SelfRepet.datastructs import Entry
from sppas.src.annotations.SelfRepet.datastructs import DataSpeaker
from sppas.src.annotations.SelfRepet.rules import SelfRules
from sppas.src.annotations.SelfRepet.detectrepet import SelfRepetition
from sppas.src.annotations.SelfRepet.sppasrepet import sppasSelfRepet

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------


STOP_LIST = ["ah", "aller", "alors", "après", "avec", "avoir", "bon", "ce",
             "comme", "c'est", "dans", "de", "de+le", "dire", "donc", "eeh",
             "eh", "en", "en_fait", "et", "etc", "euh", "hein", "heu", "hum",
             "hm", "il", "le", "lui", "là", "mais", "meuh", "mh", "mhmh",
             "mmh", "moi", "mon", "ne", "non", "null", "on", "ou", "ouais",
             "oui", "où", "pas", "peu", "pf", "pff", "plus", "pour", "quand",
             "que", "qui", "quoi", "se", "si", "sur", "tout", "très", "un",
             "voilà", "voir", "y", "à", "ça", "être"]

STOP_LIST_FRA = os.path.join(paths.resources, "vocab", "fra.stp")

# ---------------------------------------------------------------------------


class TestDataRepetition(unittest.TestCase):
    """Class to store one repetition (the source and the echos)."""

    def test_init(self):
        # normal situation: init with a source
        r = DataRepetition(1, 2)
        self.assertEqual(r.get_source(), (1, 2))
        self.assertEqual(len(r.get_echos()), 0)

        # normal situation: init with a source and an echo
        r = DataRepetition(1, 2, 3, 4)
        self.assertEqual((1, 2), r.get_source())
        self.assertEqual([(3, 4)], r.get_echos())

        # no negative values
        with self.assertRaises(ValueError):
            DataRepetition(-1, 2)
        with self.assertRaises(ValueError):
            DataRepetition(1, -1)

    # -----------------------------------------------------------------------

    def test_add_echo(self):
        # normal situation, everything is correct
        r = DataRepetition(1, 2)
        r.add_echo(3, 4)
        self.assertEqual(r.get_source(), (1, 2))
        self.assertEqual(r.get_echos(), [(3, 4)])

        # no negative values
        with self.assertRaises(ValueError):
            r.add_echo(-3, 4)

        # do not add an echo if no was source defined
        r = DataRepetition(None, 2)
        with self.assertRaises(Exception):
            r.add_echo(3, 4)

    # -----------------------------------------------------------------------

    def test_set_source(self):
        # normal situation, everything is correct
        r = DataRepetition(1, 2)
        r.add_echo(3, 4)
        self.assertEqual(r.get_source(), (1, 2))
        self.assertEqual(r.get_echos(), [(3, 4)])

        # set a new source: it invalidates the existing echos
        r.set_source(2, 3)
        self.assertEqual(r.get_source(), (2, 3))
        self.assertEqual(r.get_echos(), [])

# ---------------------------------------------------------------------------


class TestEntry(unittest.TestCase):
    """Class to store a formatted unicode entry."""

    def test_get_set(self):
        e = Entry(None)
        self.assertEqual(0, len(e.get()))
        e = Entry("\t-")
        self.assertEqual(0, len(e.get()))

        e = Entry('token')
        e.set("toto")
        self.assertEqual("toto", e.get())

# ---------------------------------------------------------------------------


class TestDataSpeaker(unittest.TestCase):

    def test_init(self):
        d = DataSpeaker([])
        self.assertEqual(len(d), 0)

    # -----------------------------------------------------------------------

    def test_entries(self):
        d = DataSpeaker(["tok1", "tok2"])
        self.assertEqual(len(d), 2)
        self.assertEqual(d[0], "tok1")
        self.assertEqual(d[1], "tok2")
        d = DataSpeaker(["    é  tok1 \t "])
        self.assertEqual(d[0], "é tok1")

    # -----------------------------------------------------------------------

    def test_get_next_word(self):
        d = DataSpeaker(["tok1", "tok2"])
        self.assertEqual(d.get_next_word(0), 1)
        self.assertEqual(d.get_next_word(1), -1)
        d = DataSpeaker(["tok1", "*", "tok2"])
        self.assertEqual(d.get_next_word(0), 2)
        self.assertEqual(d.get_next_word(1), 2)

        with self.assertRaises(ValueError):
            d.get_next_word(-1)
        with self.assertRaises(ValueError):
            d.get_next_word(3)

    # -----------------------------------------------------------------------

    def test_is_word(self):
        d = DataSpeaker(["tok1", "euh", "*", "\t"])
        self.assertTrue(d.is_word(0))
        self.assertTrue(d.is_word(1))
        self.assertFalse(d.is_word(2))
        self.assertFalse(d.is_word(3))

    # -----------------------------------------------------------------------

    def test_is_token_repeated(self):
        d = DataSpeaker(["tok1", "tok2", "tok1"])
        self.assertEqual(d.is_word_repeated(0, 1, d), 2)
        self.assertEqual(d.is_word_repeated(1, 2, d), -1)

# ---------------------------------------------------------------------------


class TestSelfRules(unittest.TestCase):

    def test_is_relevant(self):
        # without stop-words
        r = SelfRules()
        self.assertTrue(r.is_relevant(0, DataSpeaker(["word"])))
        self.assertFalse(r.is_relevant(0, DataSpeaker(["*"])))

        # with stop-words
        r = SelfRules(["toto"])
        self.assertTrue(r.is_relevant(0, DataSpeaker(["word"])))
        self.assertFalse(r.is_relevant(0, DataSpeaker(["#"])))
        self.assertFalse(r.is_relevant(0, DataSpeaker(["toto"])))

        # with stop-words in a vocabulary
        stops = sppasVocabulary()
        stops.add("toto")
        r = SelfRules(stops)
        self.assertTrue(r.is_relevant(0, DataSpeaker(["word"])))
        self.assertFalse(r.is_relevant(0, DataSpeaker(["toto"])))

    def test_count_relevant(self):
        # without stop-words
        r = SelfRules()
        self.assertEqual(0, r.count_relevant_tokens(0, 0, DataSpeaker(["#"])))
        self.assertEqual(1, r.count_relevant_tokens(0, 0, DataSpeaker(["word"])))
        self.assertEqual(1, r.count_relevant_tokens(0, 1, DataSpeaker(["word", "#"])))
        self.assertEqual(0, r.count_relevant_tokens(0, 0, DataSpeaker(["*", "word"])))

        # with stop-words
        r = SelfRules(["toto"])
        self.assertEqual(1, r.count_relevant_tokens(0, 2, DataSpeaker(["word", "#", "toto"])))
        self.assertEqual(0, r.count_relevant_tokens(0, 1, DataSpeaker(["#", "toto", "word"])))

        r = SelfRules(['euh'])
        d = DataSpeaker(["tok1", "euh", "tok1", "*"])
        self.assertEqual(2, r.count_relevant_tokens(0, 3, d))

    def test_rule_one_token(self):
        # no list of stop words
        r = SelfRules()
        d = DataSpeaker(["tok1", "tok2", "tok1"])
        self.assertTrue(r.rule_one_token(0, d))
        self.assertFalse(r.rule_one_token(1, d))
        r = SelfRules()
        d = DataSpeaker(["tok1", "*", "tok1", "*"])
        self.assertTrue(r.rule_one_token(0, d))
        self.assertFalse(r.rule_one_token(1, d))

        # with a list of stop words
        r = SelfRules(['euh'])
        d = DataSpeaker(["tok1", "euh", "tok1", "euh"])
        self.assertTrue(r.rule_one_token(0, d))
        self.assertFalse(r.rule_one_token(1, d))

        r = SelfRules(["toto"])
        self.assertFalse(r.rule_one_token(0, DataSpeaker(["#"])))
        self.assertFalse(r.rule_one_token(0, DataSpeaker(["toto"])))
        self.assertFalse(r.rule_one_token(0, DataSpeaker(["word"])))
        self.assertFalse(r.rule_one_token(0, DataSpeaker(["#", "#"])))
        self.assertFalse(r.rule_one_token(0, DataSpeaker(["toto", "toto"])))
        self.assertTrue(r.rule_one_token(0, DataSpeaker(["word", "word"])))

    def test_rule_syntagme(self):
        r = SelfRules(['euh'])
        d = DataSpeaker(["tok1", "euh", "tok1", "*"])
        self.assertTrue(r.rule_syntagme(0, 3, d))

# ---------------------------------------------------------------------------


class TestSelfRepetition(unittest.TestCase):

    def test_longest(self):
        r = SelfRepetition(['euh'])
        d1 = DataSpeaker(["tok1", "tok2", "tok1"])
        self.assertEqual(r.get_longest(0, d1), 0)   # tok1 is repeated
        self.assertEqual(r.get_longest(1, d1), -1)  # tok2 is not repeated
        d1 = DataSpeaker(["tok1", "tok2", "tok2"])
        self.assertEqual(r.get_longest(0, d1), -1)  # tok1 is repeated
        self.assertEqual(r.get_longest(1, d1), 1)   # tok2 is repeated
        d1 = DataSpeaker(["tok1", "tok2", "tok2", "tok2", "euh", "tok1", "euh"])
        self.assertEqual(r.get_longest(0, d1), 2)   # tok1 & tok2 & tok2 are repeated
        self.assertEqual(r.get_longest(1, d1), 2)   # tok2 & tok2 are repeated
        self.assertEqual(r.get_longest(2, d1), 2)   # tok2 is repeated
        self.assertEqual(r.get_longest(3, d1), -1)  # tok2 is not repeated
        self.assertEqual(r.get_longest(4, d1), 4)   # euh is repeated
        self.assertEqual(r.get_longest(5, d1), -1)  # tok1 is not repeated
        d1 = DataSpeaker(["tok1", "*", "tok2", "tok1"])
        self.assertEqual(r.get_longest(0, d1), 0)   # tok1 is repeated

    def test_select(self):
        r = SelfRepetition(['euh'])
        d1 = DataSpeaker(["tok1", "tok2", "tok1"])
        self.assertIsNone(r.get_source())
        self.assertEqual(r.select(0, 0, d1), 1)  # tok1 is stored
        self.assertEqual(r.get_source(), (0, 0))

        r = SelfRepetition(['euh'])
        d1 = DataSpeaker(["tok1", "tok2", "tok2", "tok2", "euh", "tok1", "euh"])
        n = r.get_longest(0, d1)  # n=2
        self.assertEqual(r.select(0, n, d1), 3)   # "tok1 tok2 tok2" is a source
        self.assertEqual(r.get_source(), (0, 2))
        n = r.get_longest(4, d1)  # n=4
        self.assertEqual(r.select(4, n, d1), 5)   # "euh" is not accepted as source
        self.assertEqual(r.get_source(), (0, 2))

        r = SelfRepetition(['euh'])
        d1 = DataSpeaker(["tok1", "euh", "euh", "euh", "tok2", "euh", "*", "tok1"])
        n = r.get_longest(0, d1)  # n=3
        self.assertEqual(r.select(0, n, d1), 4)  # "tok1 euh euh euh" is a source
        self.assertEqual(r.get_source(), (0, 3))

        r = SelfRepetition(['euh'])
        d1 = DataSpeaker(["tok1", "euh", "euh", "euh", "tok2", "euh"])
        n = r.get_longest(1, d1)  # n=3
        self.assertEqual(r.select(1, n, d1), 4)  # "euh euh euh" is not accepted as source
        self.assertIsNone(r.get_source())

    def test_find_echos(self):
        pass
        # TODO

    def test_detect_sr(self):
        d = DataSpeaker(["tok1", "tok2", "tok2", "tok2", "euh", "tok1", "euh"])
        r = SelfRepetition(['euh'])
        r.detect(d)
        self.assertEqual(r.get_source(), (0, 2))
        self.assertEqual(len(r.get_echos()), 2)
        self.assertTrue((3, 3) in r.get_echos())
        self.assertTrue((5, 5) in r.get_echos())

        d = DataSpeaker(["sur", "la", "bouffe", "#", "après", "etc", "la", "etc", "#", "etc", "bouffe", "etc"])
        r = SelfRepetition(STOP_LIST)
        r.detect(d, limit=3)
        self.assertEqual(r.get_source(), (1, 2))

# ---------------------------------------------------------------------------


class TestsppasSelfRepet(unittest.TestCase):

    def test_set_options(self):
        s = sppasSelfRepet()
        with self.assertRaises(ValueError):
            s.set_span(0)
        with self.assertRaises(ValueError):
            s.set_span(30)
        with self.assertRaises(ValueError):
            s.set_alpha(-2)
        with self.assertRaises(ValueError):
            s.set_alpha(10)

# ---------------------------------------------------------------------------


class TestSelfRepetResources(FolderTestCase):
    """The stop-words and the replacements of the words, read from the files of a language."""

    def setUp(self):
        super(TestSelfRepetResources, self).setUp()
        self.write("le\neuh\n", "fra.stp")
        self.write("mangeais manger\nyeux œil\n", "fra.lem")
        self.write("chat\n", "ita.stp")
        self.write("yeux 2 voir\nyeux 10 œil\nchat 3 chaton\n", "ita.lem")
        self.repet = sppasSelfRepet()
        self.tier = sppasTier("tokens")
        for i, token in enumerate(("le", "chat", "mangeais", "yeux", "#")):
            self.tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1)))),
                sppasLabel(sppasTag(token)))

    # -----------------------------------------------------------------------

    def words(self):
        """Return the words which are compared to find the repetitions (list of str)."""
        return [serialize_labels(ann.get_labels()) for ann in self.repet.make_word_strain(self.tier)]

    # -----------------------------------------------------------------------

    def stops(self):
        """Return if each token is a stop-word; there is no answer for a silence (list of bool)."""
        return [ann.get_best_tag().get_typed_content() for ann in self.repet.make_stop_words(self.tier)]

    # -----------------------------------------------------------------------

    def test_load_resources(self):
        """The resources of a language replace the ones of the previous language."""
        self.repet.load_resources(self.path_of("fra.vocab"), "fra")
        self.assertEqual(["le", "chat", "manger", "œil", "#"], self.words())
        self.assertEqual([True, False, False, False], self.stops())

        self.repet.load_resources(self.path_of("ita.vocab"), "ita")
        self.assertEqual(["le", "chaton", "mangeais", "œil", "#"], self.words())
        self.assertEqual([False, True, False, False], self.stops())

    # -----------------------------------------------------------------------

    def test_load_resources_without_files(self):
        """The lists are empty, there is no error."""
        self.repet.load_resources(self.path_of("fra.vocab"), "fra")
        self.repet.load_resources(self.path_of("missing.vocab"), "und")
        self.assertEqual(["le", "chat", "mangeais", "yeux", "#"], self.words())
        self.assertEqual([False, False, False, False], self.stops())
