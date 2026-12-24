# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.analysis.test_dictpronstats.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the statistics of a pronunciation dictionary.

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

import unittest

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.src.resources import sppasDictPron

from sppas.src.analysis.dictpronstats import DEFAULT_THRESHOLDS
from sppas.src.analysis.dictpronstats import FAR_MORE
from sppas.src.analysis.dictpronstats import FEWER
from sppas.src.analysis.dictpronstats import MORE
from sppas.src.analysis.dictpronstats import sppasDictPronStats

# ---------------------------------------------------------------------------


class TestDictPronStats(unittest.TestCase):
    """Statistics and searches on the pronunciations of a dictionary."""

    # The entries SPPAS provides which are not tokens.
    FILLERS = (("#", "sil"), ("+", "sil"), ("*", "noise"), ("@", "laugh"), ("dummy", "dummy"))

    ENTRIES = (("bol", "b-O-l"), ("petit", "p-@-t-i"), ("petit", "p-t-i"), ("vil", "v-i-l"), ("vol", "v-O-l"))

    def setUp(self):
        self.dictionary = TestDictPronStats.create(self.FILLERS + self.ENTRIES)
        self.stats = sppasDictPronStats(self.dictionary)

    # -----------------------------------------------------------------------

    def tearDown(self):
        """No statistic and no search changes the dictionary."""
        expected = TestDictPronStats.create(self.FILLERS + self.ENTRIES)
        self.assertEqual([(entry, expected.get(entry)) for entry in expected],
                         [(entry, self.dictionary.get(entry)) for entry in self.dictionary])

    # -----------------------------------------------------------------------

    @staticmethod
    def create(entries: tuple) -> sppasDictPron:
        """Return the dictionary of the given entries.

        :param entries: (tuple) A token and one of its pronunciations each

        """
        dictionary = sppasDictPron()
        for token, pronunciation in entries:
            dictionary.add_pron(token, pronunciation)
        return dictionary

    # -----------------------------------------------------------------------

    def test_pronunciations(self):
        """Those of a token, whatever its case, or of a filler.

        The tokens are given without the fillers.

        """
        self.assertEqual([("petit", "p-@-t-i"), ("petit", "p-t-i")], self.stats.get_pronunciations(" Petit "))
        self.assertEqual([("dummy", "dummy")], self.stats.get_pronunciations("dummy"))
        with self.assertRaises(sppasKeyError):
            self.stats.get_pronunciations("petiit")
        self.assertEqual(list(self.ENTRIES), self.stats.get_tokens())

    # -----------------------------------------------------------------------

    def test_empty_dictionary(self):
        """Nothing is found."""
        stats = sppasDictPronStats(sppasDictPron())
        self.assertEqual(list(), stats.get_tokens())
        self.assertEqual(list(), stats.get_phonemes_distribution(1))
        self.assertEqual(list(), stats.get_homophones())
        self.assertEqual(list(), stats.get_minimal_pairs())
        self.assertEqual(list(), stats.get_orthographic_neighbors("vol"))
        self.assertEqual(list(), stats.get_suspicious_pronunciations(DEFAULT_THRESHOLDS))

    # -----------------------------------------------------------------------

    def test_phonemes_distribution(self):
        """The most frequent n-grams first, then in the order of the dictionary."""
        expected = [("O-l", 2), ("t-i", 2), ("b-O", 1), ("p-@", 1), ("@-t", 1), ("p-t", 1), ("v-i", 1), ("i-l", 1),
                    ("v-O", 1)]
        self.assertEqual(expected, self.stats.get_phonemes_distribution(2))
        self.assertEqual(("l", 3), self.stats.get_phonemes_distribution(1)[0])

        # A pronunciation of n phonemes has one n-gram, and a shorter one has none.
        self.assertEqual([("p-@-t-i", 1)], self.stats.get_phonemes_distribution(4))
        self.assertEqual(list(), self.stats.get_phonemes_distribution(5))

        # An n-gram can occur several times in a pronunciation.
        stats = sppasDictPronStats(TestDictPronStats.create((("papa", "p-a-p-a"),)))
        self.assertEqual([("p-a", 2), ("a-p", 1)], stats.get_phonemes_distribution(2))

        for n in (0, -1):
            with self.assertRaises(sppasValueError):
                self.stats.get_phonemes_distribution(n)

    # -----------------------------------------------------------------------

    def test_syllables_distribution(self):
        """The syllables are given, and separated as SPPAS does."""
        syllables = [["p-@", "t-i"], ["p-t-i"], list(), ["t-i", "p-@", "t-i"]]
        self.assertEqual([("t-i", 3), ("p-@", 2), ("p-t-i", 1)],
                         sppasDictPronStats.get_syllables_distribution(syllables, 1))
        self.assertEqual([("p-@.t-i", 2), ("t-i.p-@", 1)],
                         sppasDictPronStats.get_syllables_distribution(syllables, 2))
        self.assertEqual(list(), sppasDictPronStats.get_syllables_distribution(list(), 1))
        with self.assertRaises(sppasValueError):
            sppasDictPronStats.get_syllables_distribution(syllables, 0)

    # -----------------------------------------------------------------------

    def test_homophones(self):
        """They are grouped by pronunciation, the fillers too."""
        self.assertEqual([("sil", "#"), ("sil", "+")], self.stats.get_homophones())

        stats = sppasDictPronStats(TestDictPronStats.create(
            self.FILLERS + (("ver", "v-E-R"), ("vers", "v-E-R-s"), ("verre", "v-E-R"), ("vers", "v-E-R"),
                            ("os", "O-s"), ("eau", "o"), ("os", "o"))))
        self.assertEqual([("sil", "#"), ("sil", "+"), ("o", "eau"), ("o", "os"), ("v-E-R", "ver"),
                          ("v-E-R", "verre"), ("v-E-R", "vers")],
                         stats.get_homophones())

    # -----------------------------------------------------------------------

    def test_minimal_pairs(self):
        """Neither the variants of a token, nor a phoneme added or removed."""
        self.assertEqual([("bol", "b-O-l", "vol", "v-O-l"), ("vil", "v-i-l", "vol", "v-O-l")],
                         self.stats.get_minimal_pairs())

        stats = sppasDictPronStats(TestDictPronStats.create(
            (("les", "l-e"), ("les", "l-E"), ("l", "l"), ("lait", "l-E"), ("chat", "S-a"), ("achat", "a-S-a"),
             ("a", "a"))))
        self.assertEqual([("a", "a", "l", "l"), ("lait", "l-E", "les", "l-e")], stats.get_minimal_pairs())

        # A phoneme of several characters is one phoneme.
        stats = sppasDictPronStats(TestDictPronStats.create((("un", "9~"), ("on", "o~"), ("eau", "o"))))
        self.assertEqual(3, len(stats.get_minimal_pairs()))

    # -----------------------------------------------------------------------

    def test_a_minimal_pair_is_given_once(self):
        """With all the pronunciations which differ by a single phoneme.

        Each one is given once, as the dictionary has them.

        """
        stats = sppasDictPronStats(TestDictPronStats.create(
            (("les", "l-e"), ("les", "l-E"), ("des", "d-e"), ("des", "d-E"))))
        self.assertEqual([("des", "d-e|d-E", "les", "l-e|l-E")], stats.get_minimal_pairs())

        # A pronunciation which differs from none of the other token is left out: here, "l-e-z" and "p".
        stats = sppasDictPronStats(TestDictPronStats.create(
            (("les", "l-e-z"), ("les", "l-e"), ("mes", "m-e"), ("mes", "m-E"), ("mes", "p"))))
        self.assertEqual([("les", "l-e", "mes", "m-e")], stats.get_minimal_pairs())

        # One pronunciation can differ so from several ones, and at several ranks.
        stats = sppasDictPronStats(TestDictPronStats.create(
            (("ta", "t-a"), ("tu", "s-a"), ("tu", "t-u"), ("tu", "t-a"))))
        self.assertEqual([("ta", "t-a", "tu", "s-a|t-u")], stats.get_minimal_pairs())

    # -----------------------------------------------------------------------

    def test_minimal_pairs_one_after_the_other(self):
        """They are the ones of the list, in the same order, and none is held."""
        pairs = self.stats.iter_minimal_pairs()
        self.assertEqual(("bol", "b-O-l", "vol", "v-O-l"), next(pairs))
        self.assertEqual(("vil", "v-i-l", "vol", "v-O-l"), next(pairs))
        with self.assertRaises(StopIteration):
            next(pairs)
        self.assertEqual(self.stats.get_minimal_pairs(), list(self.stats.iter_minimal_pairs()))

    # -----------------------------------------------------------------------

    def test_orthographic_neighbors(self):
        """They are given with all their pronunciations.

        The dictionary may not contain the token.

        """
        self.assertEqual([("bol", "b-O-l"), ("vil", "v-i-l")], self.stats.get_orthographic_neighbors("Vol"))
        self.assertEqual([("petit", "p-@-t-i"), ("petit", "p-t-i")], self.stats.get_orthographic_neighbors("petiz"))
        self.assertEqual(list(), self.stats.get_orthographic_neighbors("vols"))

        # A filler is found, and its neighbors are looked up, as those of any other entry.
        self.assertEqual([("dummy", "dummy")], self.stats.get_orthographic_neighbors("mummy"))
        self.assertEqual([("*", "noise"), ("+", "sil"), ("@", "laugh")], self.stats.get_orthographic_neighbors("#"))

    # -----------------------------------------------------------------------

    def test_pronunciation_neighbors(self):
        """They are given with all their pronunciations.

        The dictionary has to contain the token.

        """
        self.assertEqual([("bol", "b-O-l"), ("vil", "v-i-l")], self.stats.get_pronunciation_neighbors("Vol"))
        self.assertEqual([("vol", "v-O-l")], self.stats.get_pronunciation_neighbors("bol"))
        with self.assertRaises(sppasKeyError):
            self.stats.get_pronunciation_neighbors("val")

        # What represents a filler is not a phoneme: "sil" is not one phoneme for another.
        stats = sppasDictPronStats(TestDictPronStats.create((("#", "sil"), ("a", "a"), ("eau", "o"))))
        self.assertEqual(list(), stats.get_pronunciation_neighbors("#"))
        self.assertEqual([("eau", "o")], stats.get_pronunciation_neighbors("a"))

        stats = sppasDictPronStats(TestDictPronStats.create(
            (("les", "l-e"), ("les", "l-E"), ("des", "d-e"), ("des", "d-E"), ("des", "d-e-z"))))
        self.assertEqual([("des", "d-e"), ("des", "d-E"), ("des", "d-e-z")],
                         stats.get_pronunciation_neighbors("les"))

    # -----------------------------------------------------------------------

    def test_default_thresholds(self):
        """They are given as a copy."""
        thresholds = sppasDictPronStats.get_default_thresholds()
        self.assertEqual({FEWER: 0.5, MORE: 1.4, FAR_MORE: 1.8}, thresholds)
        thresholds[FEWER] = 0.1
        self.assertEqual(0.5, sppasDictPronStats.get_default_thresholds()[FEWER])

    # -----------------------------------------------------------------------

    def test_suspicious_pronunciations(self):
        """The threshold is said.

        A pronunciation at a threshold is not suspicious, nor is a filler.

        """
        stats = sppasDictPronStats(TestDictPronStats.create(
            (("@", "a-b-c-d"), ("eaux", "o"), ("eaux", "o-z"), ("ok", "o-k-e"), ("ok", "o-k"), ("y", "i-g-R-E-k"),
             ("abcde", "a-b-c-d-e-f-g"), ("fghij", "a-b-c-d-e-f-g-h-i"))))
        expected = [
            ("eaux", "o", 1, 4, FEWER),
            ("fghij", "a-b-c-d-e-f-g-h-i", 9, 5, MORE),
            ("ok", "o-k-e", 3, 2, MORE),
            ("y", "i-g-R-E-k", 5, 1, FAR_MORE)
        ]
        self.assertEqual(expected, stats.get_suspicious_pronunciations(DEFAULT_THRESHOLDS))
        self.assertEqual([("y", "i-g-R-E-k", 5, 1, MORE)],
                         stats.get_suspicious_pronunciations({FEWER: 0.1, MORE: 2., FAR_MORE: 6.}))
