# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.resources.patterns.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Pattern matching.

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
import math

from .resourcesexc import NgramRangeError
from .resourcesexc import GapRangeError
from .resourcesexc import ScoreRangeError

# ----------------------------------------------------------------------------


class sppasPatterns(object):
    """Pattern matching.

    Pattern matching aims at checking a given sequence of tokens for the
    presence of the constituents of some pattern. In contrast to pattern
    recognition, the match usually has to be exact.

    Several pattern matching algorithms are implemented in this class.
    They allow to find an hypothesis pattern in a reference.

    """

    MAX_GAP = 4
    MAX_NGRAM = 8

    # ------------------------------------------------------------------------

    def __init__(self):
        """Create a new Pattern instance."""
        self._ngram = 3
        self._score = 1.
        self._gap = 2
        self._interstice = self._gap * 2

    # ------------------------------------------------------------------------
    # Getters
    # ------------------------------------------------------------------------

    def get_score(self) -> float:
        """Return the score value.

        :return: (float)

        """
        return self._score

    def get_ngram(self) -> int:
        """Return the n value for n-grams.

        :return: (int)

        """
        return self._ngram

    def get_gap(self) -> int:
        """Return the gap value.

        :return: (int)

        """
        return self._gap

    # ------------------------------------------------------------------------
    # Setters
    # ------------------------------------------------------------------------

    def set_ngram(self, n: int) -> None:
        """Fix the value of n of the n-grams.

        :param n: (int) Value of n (0<n<MAX_NGRAM)
        :raises: NgramRangeError: n is out of the range

        """
        n = int(n)
        if 0 < n < sppasPatterns.MAX_NGRAM:
            self._ngram = n
        else:
            raise NgramRangeError(sppasPatterns.MAX_NGRAM, n)

    # ------------------------------------------------------------------------

    def set_gap(self, g: int) -> None:
        """Fix the value of the gap.

        :param g: (int) Value of the gap (0<=g<MAX_GAP)
        :raises: GapRangeError: The gap is out of the range

        """
        g = int(g)
        if 0 <= g < sppasPatterns.MAX_GAP:
            self._gap = g
            self._interstice = 2*g
        else:
            raise GapRangeError(sppasPatterns.MAX_GAP, g)

    # ------------------------------------------------------------------------

    def set_score(self, s: float) -> None:
        """Fix the value of the score.

        :param s: (float) Value of the score (0<=s<=1)
        :raises: ScoreRangeError: The score is out of the range

        """
        s = float(s)
        if 0. <= s <= 1.:
            self._score = s
        else:
            raise ScoreRangeError(s)

    # ------------------------------------------------------------------------
    # Matching search methods
    # ------------------------------------------------------------------------

    def ngram_matches(self, ref: list, hyp: list) -> list:
        """Return the n-gram matches between ref and hyp.

        Search for common n-gram sequences of hyp in ref.
        The scores are supposed to range in [0;1] values.

        :param ref: (list of tokens) List of references
        :param hyp: (list of tuples) List of hypothesis with their scores
        :return: (list of tuples) List of matching indexes (i_ref, i_hyp)

        """
        _matches = list()
        (nman, nasr) = self._create_ngrams(ref, hyp)

        prev_idxm = 0

        for idxa in range(len(nasr)):

            match_idxa = list()
            for idxm in range(prev_idxm, len(nman)):
                if nasr[idxa] == nman[idxm]:
                    match_idxa.append(idxm)

            # if we found more than one match, then ignore!
            # (it can be caused by self-repetitions for example,
            # or ORs if there are more than one speaker in the audiofile)
            if len(match_idxa) == 1:
                idxm = match_idxa[0]
                for i in range(self._ngram):
                    _matches.append((idxm+i, idxa+i))

        return sorted(list(set(_matches)))

    # ------------------------------------------------------------------------

    def ngram_alignments(self, ref: list, hyp: list) -> list:
        r"""Return the n-gram alignment of ref and hyp.

        The algorithm is based on the finding of matching n-grams, in the
        range of a given gap. If 1-gram, keep only hypothesis items with a
        high confidence score. A gap of search has to be fixed.
        An interstice value ensure the gap between an item in the ref and
        in the hyp won't be too far.
        The scores are supposed to range in [0;1] values.

        :example:

        ref:  w0  w1  w2  w3  w4  w5  w6  w7  w8  w9  w10  w11  w12
               |   |   |   |       |   |          |
               |   |   |    \      |   |         /
               |   |   |      \    |   |        /
        hyp:  w0  w1  w2  wX  w3  w5  w6  wX  w9

        Returned matches:

            - if n=3: [ (0,0), (1,1), (2,2) ]
            - if n=2: [(0, 0), (1, 1), (2, 2), (5, 5), (6, 6)]
            - if n=1, it depends on the scores in hyp and the value of the gap.

        :param ref: (list of tokens) List of references
        :param hyp: (list of tuples) List of hypothesis with their scores
        :return: (list of tuples) List of alignments indexes (i_ref,i_hyp)

        """
        alignment = []

        (nman, nasr) = self._create_ngrams(ref, hyp)

        lastidxa = len(nasr)
        lastidxm = len(nman)

        idxa = 0
        idxm = 0

        # After the end of the reference, an item can still be in the range of the gap
        while idxa < lastidxa and idxm < (lastidxm+self._gap):

            found = False

            # matching
            if idxm < lastidxm and nasr[idxa] == nman[idxm]:
                for i in range(self._ngram):
                    alignment.append((idxm+i, idxa+i))
                found = True

            # matching, supposing deletions in hyp
            if idxm < lastidxm:
                for gap in range(self._gap):
                    if not found and idxm < (lastidxm-gap-1):
                        if nasr[idxa] == nman[idxm+gap+1]:
                            idxm = idxm + gap + 1
                            for i in range(self._ngram):
                                alignment.append((idxm+i, idxa+i))
                            found = True

            # matching, supposing insertions in hyp
            if idxm > 0:
                for gap in range(self._gap):
                    if not found and 0 <= (idxm-gap-1) < lastidxm:
                        if nasr[idxa] == nman[idxm-gap-1]:
                            idxm = idxm - gap - 1
                            for i in range(self._ngram):
                                alignment.append((idxm+i, idxa+i))
                            found = True

            idxa += 1
            idxm += 1

            # in case that idx in ref and idx in hyp are too far away...
            interstice = math.fabs(idxm - idxa)
            if interstice > self._interstice:
                vmax = max(idxa, idxm)
                idxa = vmax
                idxm = vmax

        return sorted(list(set(alignment)))

    # ------------------------------------------------------------------------

    def dp_matching(self, ref: list, hyp: list) -> None:
        """Dynamic Programming alignment of ref and hyp.

        The DP alignment algorithm performs a global minimization of a
        Levenshtein distance function which weights the cost of correct words,
        insertions, deletions and substitutions as 0, 3, 3 and 4 respectively.

        See:
            | TIME WARPS, STRING EDITS, AND MACROMOLECULES:
            | THE THEORY AND PRACTICE OF SEQUENCE COMPARISON,
            | by Sankoff and Kruskal, ISBN 0-201-07809-0

        :param ref: (list of tokens) List of references
        :param hyp: (list of tuples) List of hypothesis with their scores
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # ------------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------------

    def _create_ngrams(self, ref: list, hyp: list) -> tuple:
        """Create ngrams of the reference and the hypothesis.

        :param ref: (list of tokens) List of references
        :param hyp: (list of tuples) List of hypothesis with their scores
        :return: (tuple) The n-grams of the reference (list) and the ones of the hypothesis (list)

        """
        # create n-gram sequences of the reference
        nman = list(zip(*[ref[i:] for i in range(self._ngram)]))

        # create n-gram sequences of the hypothesis
        # if ngram=1, keep only items with a high confidence score
        if self._ngram > 1:
            tab = [token for (token, score) in hyp]
            nasr = list(zip(*[tab[i:] for i in range(self._ngram)]))
        else:
            nasr = []
            for (token, score) in hyp:
                if score >= self._score:
                    nasr.append((token,))
                else:
                    nasr.append(("<>",))

        return nman, nasr
