"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_consultation.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Consultation of the Tailorphon application.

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

from sppas.core.config import separators
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis import sppasDictPronStats
from sppas.src.annotations import sppasParam
from sppas.src.annotations.Syll import Syllabifier

from .tailorphon_folder import swappModelFolder

# ---------------------------------------------------------------------------

# The configuration of the annotation whose resources are the syllabification rules of SPPAS.
SYLLABIFICATION_CONFIG = "syllabify.json"

# The units of the n-grams of a distribution.
UNIT_PHONEMES = "phonemes"
UNIT_SYLLABLES = "syllables"
UNIT_SYLLABLE_CLASSES = "syllable classes"
UNIT_SYLLABLE_STRUCTURES = "syllable structures"

UNITS = (UNIT_PHONEMES, UNIT_SYLLABLES, UNIT_SYLLABLE_CLASSES, UNIT_SYLLABLE_STRUCTURES)

# ---------------------------------------------------------------------------


class swappModelConsultation:
    """The domain Consultation: the treatments T03 to T12, T33 and T34.

    The syllables of a pronunciation are those Syllabifier gives, and what is
    searched or counted in the dictionary is what sppasDictPronStats finds.

    Every treatment works on the dictionary of the page, and a search changes
    nothing in it. The fillers are entries of the dictionary, but they are not
    tokens: no treatment finds them, but look_up() when it is given their name.

    """

    def __init__(self, folder: swappModelFolder):
        """Create the domain Consultation.

        :param folder: (swappModelFolder) The access to the folder of the session

        """
        self.__folder = folder

    # -----------------------------------------------------------------------

    def look_up(self, token: str) -> list:
        """Look up a token.

        :param token: (str) The token to look up
        :return: (list of tuple) The token and one of its pronunciations each, empty if it is not in the dictionary

        """
        _dictionary = self.__folder.read_dictionary()
        if (token in _dictionary) is False:
            return list()

        return sppasDictPronStats(_dictionary).get_pronunciations(token)

    # -----------------------------------------------------------------------

    def extract(self, criteria) -> None:
        """Extract the tokens that meet criteria.

        :param criteria: The criteria
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def export_tokens(self, tokens) -> None:
        """Export the extracted tokens.

        :param tokens: The extracted tokens
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    @staticmethod
    def get_syll_langlist() -> list:
        """Return the languages SPPAS syllabifies.

        They are the languages the syllabification has rules for: none until
        the Setup app of SPPAS has been run.

        :return: (list of str) The codes of the languages

        """
        _parameters = sppasParam([SYLLABIFICATION_CONFIG])
        return _parameters.get_langlist(0)

    # -----------------------------------------------------------------------

    @staticmethod
    def can_syllabify() -> bool:
        """Return True if SPPAS syllabifies at least one language (bool)."""
        return len(swappModelConsultation.get_syll_langlist()) > 0

    # -----------------------------------------------------------------------

    def is_syllabified(self) -> bool:
        """Return True if every pronunciation has its syllables.

        A pronunciation which was added or changed since the dictionary was
        syllabified has none. The fillers are not tokens: they are not looked
        at, as in a distribution.

        :raises: IOError: The dictionary or its syllables cannot be read
        :return: (bool)

        """
        _syllabified, _language = self.__folder.read_syllables()
        if len(_language) == 0:
            return False

        for _token, _pronunciation in self.__get_stats().get_tokens():
            if (_pronunciation in _syllabified.get(_token, dict())) is False:
                return False

        return True

    # -----------------------------------------------------------------------

    def syllabify(self, language: str) -> list:
        """Syllabify the dictionary, with the rules of a language.

        The user chooses the language: it can be another one than the language
        the dictionary is written for. The syllables take the place of those
        the dictionary had. A pronunciation has no syllable when none of its
        phonemes is a vowel.

        :param language: (str) The code of the language, one of get_syll_langlist()
        :raises: sppasValueError: SPPAS does not syllabify the language
        :return: (list of tuple) A token, its pronunciation, its syllables, their classes and their structures each

        """
        _syllabifier = swappModelConsultation.__create_syllabifier(language)
        _dictionary = self.__folder.read_dictionary()
        _stats = sppasDictPronStats(_dictionary)
        _syllabified = dict()
        _rows = list()
        for _entry in _dictionary:
            _syllabified[_entry] = dict()
            for _token, _pronunciation in _stats.get_pronunciations(_entry):
                _boundaries = _syllabifier.annotate(_pronunciation.split(separators.phonemes))
                _syllabified[_entry][_pronunciation] = _boundaries
                _row = [_token, _pronunciation]
                for _unit in (UNIT_SYLLABLES, UNIT_SYLLABLE_CLASSES, UNIT_SYLLABLE_STRUCTURES):
                    _written = swappModelConsultation.__write_syllables(
                        _pronunciation, _boundaries, _unit, _syllabifier)
                    _row.append(separators.syllables.join(_written))
                _rows.append(tuple(_row))
        self.__folder.write_syllables(_syllabified, language)

        return _rows

    # -----------------------------------------------------------------------

    @staticmethod
    def get_units() -> list:
        """Return the units of the n-grams of a distribution (list of str)."""
        return list(UNITS)

    # -----------------------------------------------------------------------

    def get_distribution(self, n: int, unit: str) -> list:
        """Compute a distribution.

        The most frequent n-grams are the first ones. Those which occur as
        many times as each other are in the order of the dictionary.

        A unit other than the phoneme requires that every pronunciation has
        been syllabified: the number of occurrences would be wrong otherwise.
        The classes and the structures are given by the rules which were
        applied.

        :param n: (int) The n of the n-grams
        :param unit: (str) The unit of the n-grams, one of UNITS
        :raises: sppasValueError: n is less than 1, or the unit is unknown
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :raises: sppasKeyError: A pronunciation has not been syllabified
        :return: (list of tuple) An n-gram and its number of occurrences each

        """
        if (unit in UNITS) is False:
            raise sppasValueError("unit", unit)

        _stats = self.__get_stats()
        if unit == UNIT_PHONEMES:
            return _stats.get_phonemes_distribution(n)

        return sppasDictPronStats.get_syllables_distribution(self.__get_syllables(_stats.get_tokens(), unit), n)

    # -----------------------------------------------------------------------

    def export_distribution(self, distribution) -> None:
        """Export a distribution.

        :param distribution: The distribution
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def get_dictionary_phonemes(self) -> list:
        """Return the phonemes of the pronunciations of the dictionary.

        They are the keys the page offers to write a pronunciation.

        :return: (list of str) In alphabetical order, each one once

        """
        _phonemes = set()
        for _token, _pronunciation in self.__get_stats().get_tokens():
            _phonemes.update(_pronunciation.split(separators.phonemes))
        _phonemes.discard("")

        return sorted(_phonemes, key=lambda _phoneme: (_phoneme.lower(), _phoneme))

    # -----------------------------------------------------------------------

    def get_homophones(self) -> list:
        """Find the homophones: the tokens which share a pronunciation.

        :return: (list of tuple) A pronunciation and one of its tokens each, grouped by pronunciation

        """
        return self.__get_stats().get_homophones()

    # -----------------------------------------------------------------------

    def get_minimal_pairs(self) -> list:
        """Find the minimal pairs.

        Two tokens are a minimal pair when a single phoneme is replaced by
        another one between a pronunciation of the first and a pronunciation
        of the second.

        :return: (list of tuple) A token, its pronunciation, another token and its pronunciation each

        """
        return self.__get_stats().get_minimal_pairs()

    # -----------------------------------------------------------------------

    def get_orthographic_neighbors(self, token: str) -> list:
        """Find the orthographic neighbors of a token.

        They differ from the token only by the substitution of a single
        letter. The dictionary may not contain the token.

        :param token: (str) The token
        :return: (list of tuple) A neighbor and one of its pronunciations each

        """
        return self.__get_stats().get_orthographic_neighbors(token)

    # -----------------------------------------------------------------------

    def get_pronunciation_neighbors(self, token: str) -> list:
        """Find the pronunciation neighbors of a token.

        They form a minimal pair with the token, and are given with all their
        pronunciations.

        :param token: (str) The token
        :raises: sppasKeyError: The dictionary does not contain the token
        :return: (list of tuple) A neighbor and one of its pronunciations each

        """
        return self.__get_stats().get_pronunciation_neighbors(token)

    # -----------------------------------------------------------------------

    def rewrite(self, feature) -> None:
        """Show the pronunciations in a representation or by a phonetic feature.

        :param feature: The representations and the phonetic features
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def export_table(self, table) -> None:
        """Export the table to CSV, with the same rows and the same columns.

        The table holds the pronunciations written in the representations and
        by the phonetic features.

        :param table: The rows and the columns the page shows
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __get_stats(self) -> sppasDictPronStats:
        """Return what searches and counts in the dictionary of the page.

        :return: (sppasDictPronStats)

        """
        return sppasDictPronStats(self.__folder.read_dictionary())

    # -----------------------------------------------------------------------

    @staticmethod
    def __create_syllabifier(language: str) -> Syllabifier:
        """Return what syllabifies with the rules of a language.

        :param language: (str) The code of the language
        :raises: sppasValueError: SPPAS does not syllabify the language
        :return: (Syllabifier)

        """
        _parameters = sppasParam([SYLLABIFICATION_CONFIG])
        if (language in _parameters.get_langlist(0)) is False:
            raise sppasValueError("language", language)

        _parameters.set_lang(language, 0)
        return Syllabifier(_parameters.get_langresource(0)[0])

    # -----------------------------------------------------------------------

    def __get_syllables(self, tokens: list, unit: str) -> list:
        """Return the syllables of each pronunciation, written in a unit.

        :param tokens: (list of tuple) A token and one of its pronunciations each
        :param unit: (str) UNIT_SYLLABLES, UNIT_SYLLABLE_CLASSES or UNIT_SYLLABLE_STRUCTURES
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :raises: sppasKeyError: A pronunciation has not been syllabified
        :return: (list of list) The syllables of a pronunciation each

        """
        _syllabified, _language = self.__folder.read_syllables()
        if len(_language) == 0:
            raise sppasKeyError("syllables", unit)

        _syllabifier = swappModelConsultation.__create_syllabifier(_language)
        _sequences = list()
        for _token, _pronunciation in tokens:
            if (_pronunciation in _syllabified.get(_token, dict())) is False:
                raise sppasKeyError("syllables", _token)
            _boundaries = _syllabified[_token][_pronunciation]
            _written = swappModelConsultation.__write_syllables(_pronunciation, _boundaries, unit, _syllabifier)
            _sequences.append(_written)

        return _sequences

    # -----------------------------------------------------------------------

    @staticmethod
    def __write_syllables(pronunciation: str, boundaries: list, unit: str, syllabifier: Syllabifier) -> list:
        """Return the syllables of a pronunciation, written in a unit.

        :param pronunciation: (str) The pronunciation
        :param boundaries: (list) The indexes of the first and of the last phoneme of each syllable
        :param unit: (str) UNIT_SYLLABLES, UNIT_SYLLABLE_CLASSES or UNIT_SYLLABLE_STRUCTURES
        :param syllabifier: (Syllabifier) What syllabifies the language of the pronunciation
        :return: (list of str) One per syllable

        """
        _phonemes = pronunciation.split(separators.phonemes)
        _written = list()
        for _boundary in boundaries:
            _syllable = Syllabifier.phonetize_syllables(_phonemes, [_boundary])
            if unit == UNIT_SYLLABLE_CLASSES:
                _syllable = syllabifier.classes_phonetized(_syllable)
            elif unit == UNIT_SYLLABLE_STRUCTURES:
                _syllable = syllabifier.structures_phonetized(_syllable)
            _written.append(_syllable)

        return _written
