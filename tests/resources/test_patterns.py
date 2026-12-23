# -*- coding: utf8 -*-
"""
:filename: tests.resources.test_patterns.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Tests of pattern matching.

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

import contextlib
import io
import unittest

from sppas.src.resources.patterns import sppasPatterns
from sppas.src.resources.resourcesexc import GapRangeError
from sppas.src.resources.resourcesexc import NgramRangeError
from sppas.src.resources.resourcesexc import ScoreRangeError

# ---------------------------------------------------------------------------


class TestsppasPatterns(unittest.TestCase):

    def setUp(self):
        self._patterns = sppasPatterns()

    def test_set_score(self):
        self.assertEqual(self._patterns.get_score(), 1.)
        self._patterns.set_score(0.9)
        self.assertEqual(self._patterns.get_score(), 0.9)
        with self.assertRaises(ValueError):
            self._patterns.set_score(-1.)
            self._patterns.set_score(2.)

    def test_set_ngram(self):
        self.assertEqual(self._patterns.get_ngram(), 3)
        self._patterns.set_ngram(2)
        self.assertEqual(self._patterns.get_ngram(), 2)
        with self.assertRaises(ValueError):
            self._patterns.set_score(0)
            self._patterns.set_score(5)

    def test_set_gap(self):
        self.assertEqual(self._patterns.get_gap(), 2)
        self._patterns.set_gap(1)
        self.assertEqual(self._patterns.get_gap(), 1)
        with self.assertRaises(ValueError):
            self._patterns.set_gap(-1)
            self._patterns.set_gap(5)

    def test_ngram_alignments(self):
        ref = ["w0", "w1", "w2", "w3", "w4", "w5", "w6", "w7", "w8", "w9", "w10", "w11", "w12"]
        hyp = [("w0", 0.8), ("w1", 1), ("w2", 0.7), ("wX", 0.9), ("w3", 1), ("w5", 0.4), ("w6", 0.95), ("wX", 1), ("w9", 1)]

        self._patterns.set_ngram(3)
        self._patterns.set_gap(1)
        self.assertEqual([(0, 0), (1, 1), (2, 2)], self._patterns.ngram_alignments(ref, hyp))

        self._patterns.set_ngram(2)
        self._patterns.set_gap(1)
        self.assertEqual([(0, 0), (1, 1), (2, 2), (5, 5), (6, 6)], self._patterns.ngram_alignments(ref, hyp))

        self._patterns.set_ngram(1)
        self._patterns.set_score(0.9)

        self._patterns.set_gap(0)
        self.assertEqual([(1, 1), (6, 6)], self._patterns.ngram_alignments(ref, hyp))
        self._patterns.set_gap(1)
        self.assertEqual([(1, 1), (3, 4), (6, 6), (9, 8)], self._patterns.ngram_alignments(ref, hyp))
        self._patterns.set_gap(2)
        self.assertEqual([(1, 1), (3, 4), (6, 6), (9, 8)], self._patterns.ngram_alignments(ref, hyp))

        self._patterns.set_score(0.5)
        self._patterns.set_gap(1)
        self.assertEqual([(0,0), (1,1), (2,2), (3,4), (6,6), (9,8)], self._patterns.ngram_alignments(ref, hyp))

    def test_ngram_alignments_repeats(self):
        ref = ["喀", "早晨", "係", "係", "係", "喀", "我"]
        hyp = [("兩", 0.207), ("兩", 0.369), ("兩", 0.536), ("係", 0.165), ("係", 0.201), ("係", 0.193), ("係", 0.172), ("係", 0.182)]

        self._patterns.set_gap(2)
        self._patterns.set_ngram(3)
        # print self._patterns.ngram_alignments(ref,hyp)
        self._patterns.set_ngram(2)
        # print self._patterns.ngram_alignments(ref,hyp)

    def test_ngram_matches(self):
        ref = ["wa", "wb", "w0", "wa", "wX", "w0", "w1", "w2", "w3", "w4", "w5", "w6", "w7",  "w8", "w9", "w10", "w11", "w12", "wX", "wX"]
        hyp = [("w0", 0.8), ("w1", 1), ("w2", 0.7), ("wX", 0.9), ("w3", 1), ("w5", 0.4), ("w6", 0.95), ("wX", 1), ("w9", 1)]

        self.assertEqual([(5, 0), (6, 1), (7, 2)], self._patterns.ngram_matches(ref, hyp))

    # -----------------------------------------------------------------------

    def test_the_ranges(self):
        """The limits are accepted; a value out of the range is refused, and the former one is kept."""
        for setter, getter, accepted, refused, error in (
                (self._patterns.set_ngram, self._patterns.get_ngram, (1, "2", 7), (0, -1, 8), NgramRangeError),
                (self._patterns.set_gap, self._patterns.get_gap, (0, "1", 3), (-1, 4), GapRangeError),
                (self._patterns.set_score, self._patterns.get_score, (0, "0.5", 1), (-0.1, 1.1), ScoreRangeError)):
            for value in accepted:
                setter(value)
                self.assertEqual(float(value), getter())
            for value in refused:
                with self.assertRaises(error):
                    setter(value)
                self.assertEqual(float(accepted[-1]), getter())
            with self.assertRaises(ValueError):
                setter("a")

    # -----------------------------------------------------------------------

    @staticmethod
    def scored(tokens, score=1.):
        """Return the hypothesis whose tokens are the characters of a string, with the same score."""
        return [(token, score) for token in tokens]

    # -----------------------------------------------------------------------

    def align(self, ngram, gap, ref, hyp):
        """Return the alignments of two strings, whose tokens are the characters."""
        self._patterns.set_ngram(ngram)
        self._patterns.set_gap(gap)
        with contextlib.redirect_stdout(io.StringIO()):
            return self._patterns.ngram_alignments(list(ref), TestsppasPatterns.scored(hyp))

    # -----------------------------------------------------------------------

    def test_matches(self):
        """An n-gram which is once in the reference matches, and one which is there several times does not."""
        for ngram, ref, hyp, expected in (
                (1, "abc", "cxa", [(0, 2), (2, 0)]),
                (1, "abca", "ab", [(1, 1)]),
                (1, "ab", "aab", [(0, 0), (0, 1), (1, 2)]),
                (2, "xabcy", "abcz", [(1, 0), (2, 1), (3, 2)]),
                (2, "ababc", "abc", [(3, 1), (4, 2)]),
                (3, "ab", "ab", []),
                (1, "", "a", []),
                (1, "a", "", [])):
            self._patterns.set_ngram(ngram)
            self.assertEqual(expected, self._patterns.ngram_matches(list(ref), TestsppasPatterns.scored(hyp)))

    # -----------------------------------------------------------------------

    def test_the_score_of_a_match(self):
        """It has to be the minimum one at least with 1-grams, and it is ignored with the other ones."""
        hyp = [("a", 0.4), ("b", 0.5), ("c", 0.6)]
        self._patterns.set_score(0.5)
        self._patterns.set_ngram(1)
        self.assertEqual([(1, 1), (2, 2)], self._patterns.ngram_matches(list("abc"), hyp))
        self._patterns.set_ngram(2)
        self.assertEqual([(0, 0), (1, 1), (2, 2)], self._patterns.ngram_matches(list("abc"), hyp))

    # -----------------------------------------------------------------------

    def test_align_the_same_tokens(self):
        """Each one is aligned with itself."""
        for ngram in (1, 2, 3):
            for gap in (1, 2, 3):
                self.assertEqual([(i, i) for i in range(5)], self.align(ngram, gap, "abcde", "abcde"))
        self.assertEqual([], self.align(1, 1, "", ""))
        self.assertEqual([], self.align(1, 1, "abc", ""))
        self.assertEqual([], self.align(1, 1, "", "abc"))
        self.assertEqual([], self.align(3, 1, "ab", "ab"))

    # -----------------------------------------------------------------------

    def test_align_the_same_tokens_without_gap(self):
        """The last one is aligned too."""
        for ngram in (1, 2, 3):
            self.assertEqual([(i, i) for i in range(5)], self.align(ngram, 0, "abcde", "abcde"))

    # -----------------------------------------------------------------------

    def test_align_insertions(self):
        """The tokens after the ones which are added are aligned, if the gap allows it."""
        self.assertEqual([(0, 0), (1, 1), (2, 3), (3, 4), (4, 5)], self.align(1, 1, "abcde", "abxcde"))
        self.assertEqual([(0, 0), (1, 1), (2, 2), (3, 3), (4, 6), (5, 7), (6, 8), (7, 9)],
                         self.align(1, 2, "abcdefgh", "abcdxyefgh"))
        self.assertEqual([(0, 0), (1, 1), (2, 2)], self.align(1, 1, "abcdefghijkl", "abcxxxxxghijkl"))
        self.assertEqual([(0, 0), (1, 4), (2, 5), (3, 6), (4, 7)], self.align(1, 3, "abcde", "axxxbcde"))

        # An n-gram with the token which is added is not in the reference.
        self.assertEqual([(0, 0), (1, 1), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)],
                         self.align(2, 2, "abcdefgh", "abxcdefgh"))
        self.assertEqual([(0, 0), (1, 1), (2, 2), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)],
                         self.align(3, 2, "abcdefgh", "abcxdefgh"))

    # -----------------------------------------------------------------------

    def test_align_after_an_insertion_at_the_beginning(self):
        """The first token of the reference is aligned too."""
        self.assertEqual([(0, 1), (1, 2), (2, 3)], self.align(1, 2, "abc", "xabc"))

    # -----------------------------------------------------------------------

    def test_align_with_several_n_grams_missing(self):
        """The tokens after the ones which are missing are aligned, if the gap allows it."""
        self.assertEqual([(2, 0), (3, 1), (4, 2), (5, 3)], self.align(1, 3, "abcdef", "cdef"))
        self.assertEqual([(0, 0), (1, 1), (3, 2), (4, 3), (5, 4), (6, 5), (7, 6)],
                         self.align(2, 2, "abcdefgh", "abdefgh"))
        self.assertEqual([(3, 2), (4, 3), (5, 4), (6, 5), (7, 6)], self.align(3, 2, "abcdefgh", "abdefgh"))
        self.assertEqual([(0, 0), (1, 1), (2, 2), (4, 3), (5, 4), (6, 5), (7, 6), (8, 7)],
                         self.align(3, 2, "abcdefghi", "abcefghi"))

    # -----------------------------------------------------------------------

    def test_the_distance_of_an_alignment(self):
        """Two tokens are not aligned if there are more than twice the gap between their positions."""
        self.assertEqual([(0, 0), (1, 1), (2, 3), (3, 4), (4, 5), (5, 7), (6, 8), (7, 9), (8, 11)],
                         self.align(1, 1, "abcdefghijklmnop", "abxcdexfghxijklmnop"))

    # -----------------------------------------------------------------------

    def test_the_distance_by_default(self):
        """It is twice the gap a new instance has."""
        self._patterns.set_ngram(1)
        with contextlib.redirect_stdout(io.StringIO()):
            alignments = self._patterns.ngram_alignments(
                list("abcdefghijklmnopqrstuvwxyz"), TestsppasPatterns.scored("abefghklmnpqrstuvwxyz"))
        self.assertEqual([(0, 0), (1, 1), (4, 2), (5, 3), (6, 4), (7, 5), (10, 6), (11, 7), (12, 8), (13, 9), (15, 10)],
                         alignments)

    # -----------------------------------------------------------------------

    def test_align_a_token_once(self):
        """A token of the hypothesis is aligned with only one of the reference, the nearest one."""
        self.assertEqual([(0, 0), (2, 1), (3, 2), (4, 3)], self.align(1, 2, "aabcd", "abcd"))
        self.assertEqual([(1, 0)], self.align(1, 1, "ab", "b"))
        self.assertEqual([(1, 0)], self.align(1, 2, "xbyb", "b"))
        self.assertEqual([(3, 4)], self.align(1, 2, "cbdba", "qqqqb"))

    # -----------------------------------------------------------------------

    def test_align_deletions(self):
        """The tokens after the ones which are missing are aligned, until the last one."""
        self.assertEqual([(0, 0), (2, 1), (3, 2), (4, 3)], self.align(1, 1, "abcde", "acde"))

    # -----------------------------------------------------------------------

    def test_align_after_the_end_of_the_reference(self):
        """The tokens of the end of the hypothesis are aligned if the gap allows it, or they are ignored."""
        self.assertEqual([(0, 2)], self.align(1, 2, "a", "xya"))
        self.assertEqual([(0, 0), (1, 4)], self.align(1, 3, "ab", "axxxb"))
        for gap in range(4):
            self.assertEqual([(0, 0), (1, 1)], self.align(1, gap, "ab", "abxxxxxx"))

    # -----------------------------------------------------------------------

    def test_nothing_is_printed(self):
        """The alignments are returned, and nothing else is said."""
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self._patterns.ngram_alignments(list("abc"), TestsppasPatterns.scored("abc"))
        self.assertEqual("", printed.getvalue())

    # -----------------------------------------------------------------------

    def test_dp_matching(self):
        """It is not implemented."""
        with self.assertRaises(NotImplementedError):
            self._patterns.dp_matching(list("abc"), TestsppasPatterns.scored("abc"))
