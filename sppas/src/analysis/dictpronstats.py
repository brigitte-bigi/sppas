# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.analysis.dictpronstats.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Statistics and searches on the pronunciations of a dictionary.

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
from collections.abc import Iterator

from sppas.core.config import separators
from sppas.core.config import symbols
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.src.calculus.infotheory.utilit import symbols_to_items
from sppas.src.resources import sppasDictPron

# ----------------------------------------------------------------------------

# How many times as many phonemes as characters a suspicious pronunciation has.
FEWER = "fewer"
MORE = "more"
FAR_MORE = "far_more"

DEFAULT_THRESHOLDS = {FEWER: 0.5, MORE: 1.4, FAR_MORE: 1.8}

# ----------------------------------------------------------------------------


class sppasDictPronStats:
    """Estimate statistics and search among the pronunciations of a dictionary.

    The dictionary is never changed. A filler is an entry like any other one:
    it is found among the homophones and the orthographic neighbors. What
    represents it is not a phoneme: it is neither in a distribution, nor in a
    minimal pair, nor in a suspicious pronunciation.

    :example:
    >>> dictionary = sppasDictPron()
    >>> dictionary.add_pron("bol", "b-O-l")
    >>> dictionary.add_pron("vol", "v-O-l")
    >>> stats = sppasDictPronStats(dictionary)
    >>> stats.get_minimal_pairs()
    [('bol', 'b-O-l', 'vol', 'v-O-l')]
    >>> stats.get_phonemes_distribution(2)
    [('O-l', 2), ('b-O', 1), ('v-O', 1)]

    """

    def __init__(self, dictionary: sppasDictPron):
        """Create the statistics of a dictionary.

        :param dictionary: (sppasDictPron) The pronunciation dictionary

        """
        self.__dictionary = dictionary

    # ------------------------------------------------------------------
    # Pronunciations
    # ------------------------------------------------------------------

    def get_pronunciations(self, token: str) -> list:
        """Return the pronunciations of an entry of the dictionary.

        :param token: (str) The token, or the name of a filler
        :raises: sppasKeyError: The dictionary does not contain the token
        :return: (list of tuple) The token and one of its pronunciations each

        """
        if (token in self.__dictionary) is False:
            raise sppasKeyError("dictionary", token)

        spelling = sppasDictPron.format_token(token)
        pronunciations = list()
        for pronunciation in self.__dictionary.get(token).split(separators.variants):
            pronunciations.append((spelling, pronunciation))

        return pronunciations

    # ------------------------------------------------------------------

    def get_tokens(self) -> list:
        """Return the tokens of the dictionary, and not its fillers.

        :return: (list of tuple) A token and one of its pronunciations each

        """
        tokens = list()
        for entry, pronunciation in self.__get_entries():
            if (entry in symbols.ortho) is False:
                tokens.append((entry, pronunciation))

        return tokens

    # ------------------------------------------------------------------
    # Distributions
    # ------------------------------------------------------------------

    def get_phonemes_distribution(self, n: int) -> list:
        """Estimate the distribution of the n-grams of phonemes.

        The most frequent n-grams are the first ones. Those which occur as
        many times as each other are in the order of the dictionary.

        :param n: (int) The n of the n-grams
        :raises: sppasValueError: n is less than 1
        :return: (list of tuple) An n-gram and its number of occurrences each

        """
        sequences = list()
        for token, pronunciation in self.get_tokens():
            sequences.append(pronunciation.split(separators.phonemes))

        return sppasDictPronStats.__get_distribution(sequences, n, separators.phonemes)

    # ------------------------------------------------------------------

    @staticmethod
    def get_syllables_distribution(syllables: list, n: int) -> list:
        """Estimate the distribution of the n-grams of syllables.

        A dictionary has no syllables: they are given, and they can also be
        written with their classes or with their structures. The n-grams are
        in the same order as the ones of phonemes.

        :param syllables: (list of list of str) The syllables of a pronunciation each
        :param n: (int) The n of the n-grams
        :raises: sppasValueError: n is less than 1
        :return: (list of tuple) An n-gram and its number of occurrences each

        """
        return sppasDictPronStats.__get_distribution(syllables, n, separators.syllables)

    # ------------------------------------------------------------------
    # Searches
    # ------------------------------------------------------------------

    def get_homophones(self) -> list:
        """Find the homophones: the entries which share a pronunciation.

        :return: (list of tuple) A pronunciation and one of its entries each, grouped by pronunciation

        """
        entries = dict()
        for entry, pronunciation in self.__get_entries():
            if (pronunciation in entries) is False:
                entries[pronunciation] = list()
            entries[pronunciation].append(entry)

        homophones = list()
        for pronunciation in entries:
            if len(entries[pronunciation]) > 1:
                for entry in entries[pronunciation]:
                    homophones.append((pronunciation, entry))

        return homophones

    # ------------------------------------------------------------------

    def get_minimal_pairs(self) -> list:
        """Find the minimal pairs.

        :return: (list of tuple) The minimal pairs, as iter_minimal_pairs() gives them

        """
        return list(self.iter_minimal_pairs())

    # ------------------------------------------------------------------

    def iter_minimal_pairs(self) -> Iterator:
        """Find the minimal pairs, one after the other, without holding them all.

        Two tokens are a minimal pair when a single phoneme is replaced by
        another one between a pronunciation of the first and a pronunciation
        of the second. They are given once, whatever the number of their
        pronunciations which differ so: all of these are given, each one once,
        in the order of the dictionary.

        The pronunciations which are the same once the phoneme at a given rank
        is masked are gathered, then compared: comparing each pronunciation
        with all the others would be far too long.

        :return: (iterator of tuple) A token, its pronunciations, another token and its pronunciations each, the
            pronunciations of a token being in one string, with the separator of the variants

        """
        entries = self.get_tokens()
        gathered = dict()
        for i, (token, pronunciation) in enumerate(entries):
            for masked in sppasDictPronStats.__get_masked(pronunciation):
                if (masked in gathered) is False:
                    gathered[masked] = list()
                gathered[masked].append(i)

        # The entries of a token follow each other.
        first = 0
        while first < len(entries):
            token = entries[first][0]
            following = first
            differing = dict()
            while following < len(entries) and entries[following][0] == token:
                for masked in sppasDictPronStats.__get_masked(entries[following][1]):
                    for j in gathered[masked]:
                        other, other_pronunciation = entries[j]
                        if j > following and other != token and other_pronunciation != entries[following][1]:
                            if (other in differing) is False:
                                differing[other] = (set(), set())
                            differing[other][0].add(following)
                            differing[other][1].add(j)
                following += 1

            for other in sorted(differing, key=lambda name: min(differing[name][1])):
                own, others = differing[other]
                yield (token, sppasDictPronStats.__join_pronunciations(entries, own),
                       other, sppasDictPronStats.__join_pronunciations(entries, others))
            first = following

    # ------------------------------------------------------------------

    def get_orthographic_neighbors(self, token: str) -> list:
        """Find the orthographic neighbors of a token.

        They are the entries which differ from the token only by the
        substitution of a single letter. The dictionary may not contain the
        token.

        :param token: (str) The token, or the name of a filler
        :return: (list of tuple) A neighbor and one of its pronunciations each

        """
        spelling = sppasDictPron.format_token(token)
        found = list()
        for other, pronunciation in self.__get_entries():
            if sppasDictPronStats.__is_one_substitution(spelling, other) is True:
                found.append((other, pronunciation))

        return found

    # ------------------------------------------------------------------

    def get_pronunciation_neighbors(self, token: str) -> list:
        """Find the pronunciation neighbors of a token.

        They form a minimal pair with the token, and are given with all their
        pronunciations. A filler has none.

        :param token: (str) The token, or the name of a filler
        :raises: sppasKeyError: The dictionary does not contain the token
        :return: (list of tuple) A neighbor and one of its pronunciations each

        """
        spelling = sppasDictPron.format_token(token)
        own = list()
        for entry, pronunciation in self.get_pronunciations(token):
            own.append(pronunciation.split(separators.phonemes))

        if spelling in symbols.ortho:
            return list()

        neighbors = list()
        for other, pronunciation in self.get_tokens():
            if other == spelling or other in neighbors:
                continue
            phonemes = pronunciation.split(separators.phonemes)
            for own_phonemes in own:
                if sppasDictPronStats.__is_one_substitution(own_phonemes, phonemes) is True:
                    neighbors.append(other)
                    break

        found = list()
        for neighbor in neighbors:
            found.extend(self.get_pronunciations(neighbor))

        return found

    # ------------------------------------------------------------------
    # Suspicious pronunciations
    # ------------------------------------------------------------------

    @staticmethod
    def get_default_thresholds() -> dict:
        """Return the thresholds a pronunciation is suspicious with by default.

        :return: (dict) The values of FEWER, MORE and FAR_MORE

        """
        return dict(DEFAULT_THRESHOLDS)

    # ------------------------------------------------------------------

    def get_suspicious_pronunciations(self, thresholds: dict) -> list:
        """Find the suspicious pronunciations, according to the thresholds.

        :param thresholds: (dict) The values of FEWER, MORE and FAR_MORE, as in DEFAULT_THRESHOLDS
        :return: (list of tuple) A token, its pronunciation, its number of phonemes, the number of characters
            of the token, and the threshold which is exceeded each

        """
        suspicious = list()
        for token, pronunciation in self.get_tokens():
            phonemes = len(pronunciation.split(separators.phonemes))
            exceeded = sppasDictPronStats.__get_exceeded(phonemes / len(token), thresholds)
            if len(exceeded) > 0:
                suspicious.append((token, pronunciation, phonemes, len(token), exceeded))

        return suspicious

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    def __get_entries(self) -> list:
        """Return the entries of the dictionary: its tokens and its fillers.

        :return: (list of tuple) An entry and one of its pronunciations each

        """
        entries = list()
        for entry in self.__dictionary:
            entries.extend(self.get_pronunciations(entry))

        return entries

    # ------------------------------------------------------------------

    @staticmethod
    def __get_distribution(sequences: list, n: int, separator: str) -> list:
        """Return the n-grams of sequences, the most frequent ones first.

        :param sequences: (list of list of str) The phonemes or the syllables of a pronunciation each
        :param n: (int) The n of the n-grams
        :param separator: (str) What separates two phonemes or two syllables of an n-gram
        :raises: sppasValueError: n is less than 1
        :return: (list of tuple) An n-gram and its number of occurrences each

        """
        if n < 1:
            raise sppasValueError("n", n)

        occurrences = dict()
        for sequence in sequences:
            items = symbols_to_items(sequence, n)
            for item in items:
                ngram = separator.join(item)
                occurrences[ngram] = occurrences.get(ngram, 0) + items[item]

        return sorted(occurrences.items(), key=lambda occurrence: occurrence[1], reverse=True)

    # ------------------------------------------------------------------

    @staticmethod
    def __join_pronunciations(entries: list, ranks: set) -> str:
        """Return the pronunciations of entries in one string.

        They are in the order of the dictionary.

        :param entries: (list of tuple) A token and one of its pronunciations each
        :param ranks: (set of int) The ranks of the entries whose pronunciation is given
        :return: (str) The pronunciations, with the separator of the variants

        """
        pronunciations = list()
        for i in sorted(ranks):
            pronunciations.append(entries[i][1])

        return separators.variants.join(pronunciations)

    # ------------------------------------------------------------------

    @staticmethod
    def __get_masked(pronunciation: str) -> list:
        """Return a pronunciation with each of its phonemes masked in turn.

        The mask is the separator of the variants, which no phoneme is.

        :param pronunciation: (str) The pronunciation
        :return: (list of str) As many as there are phonemes

        """
        phonemes = pronunciation.split(separators.phonemes)
        all_masked = list()
        for i in range(len(phonemes)):
            masked = phonemes[:i] + [separators.variants] + phonemes[i + 1:]
            all_masked.append(separators.phonemes.join(masked))

        return all_masked

    # ------------------------------------------------------------------

    @staticmethod
    def __is_one_substitution(first: str | list, second: str | list) -> bool:
        """Return True if a single element is replaced between two sequences.

        :param first: (str|list) The letters of a token, or the phonemes of a pronunciation
        :param second: (str|list) The letters of another token, or the phonemes of another pronunciation
        :return: (bool) False when one is longer than the other

        """
        if len(first) != len(second):
            return False

        replaced = 0
        for i in range(len(first)):
            if first[i] != second[i]:
                replaced += 1

        return replaced == 1

    # ------------------------------------------------------------------

    @staticmethod
    def __get_exceeded(ratio: float, thresholds: dict) -> str:
        """Return the threshold a ratio exceeds.

        :param ratio: (float) The number of phonemes divided by the number of characters
        :param thresholds: (dict) The values of FEWER, MORE and FAR_MORE
        :return: (str) FEWER, MORE or FAR_MORE, empty if none is exceeded

        """
        if ratio < thresholds[FEWER]:
            return FEWER
        if ratio > thresholds[FAR_MORE]:
            return FAR_MORE
        if ratio > thresholds[MORE]:
            return MORE

        return ""
