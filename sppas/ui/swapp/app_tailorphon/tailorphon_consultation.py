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
from sppas.core.config import symbols
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.src.annotations import sppasParam
from sppas.src.annotations.Syll import Syllabifier
from sppas.src.resources import sppasDictPron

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

    The syllables of a pronunciation are those Syllabifier gives.

    Every treatment works on what is visible of the dictionary. The token
    which is looked up, and the neighbors of a token, become what is visible.
    The distributions, the homophones and the minimal pairs are results, and
    not a part of the dictionary: they do not change what is visible. The
    fillers are entries of the dictionary, but they are not tokens: nothing
    is searched for among them.

    """

    def __init__(self, folder: swappModelFolder):
        """Create the domain Consultation.

        :param folder: (swappModelFolder) The access to the folder of the session

        """
        self.__folder = folder

    # -----------------------------------------------------------------------

    def look_up(self, token: str) -> list:
        """Look up a token.

        What is visible stays as it is when the dictionary does not contain
        the token.

        :param token: (str) The token to look up
        :return: (list of tuple) The token and one of its pronunciations each, empty if it is not in the dictionary

        """
        _dictionary = self.__folder.read_visible()
        if (token in _dictionary) is False:
            return list()

        _found = swappModelConsultation.__get_pronunciations(_dictionary, token)
        self.__make_visible(_found)

        return _found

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
        _dictionary = self.__folder.read_visible()
        _syllabified = dict()
        _rows = list()
        for _entry in _dictionary:
            _syllabified[_entry] = dict()
            for _token, _pronunciation in swappModelConsultation.__get_pronunciations(_dictionary, _entry):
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

    def get_distribution(self, n: int, unit: str) -> list:
        """Compute a distribution.

        The most frequent n-grams are the first ones. Those which occur as
        many times as each other are in the order of the dictionary.

        A unit other than the phoneme requires that everything visible has
        been syllabified: the number of occurrences would be wrong otherwise.
        The classes and the structures are given by the rules which were
        applied.

        :param n: (int) The n of the n-grams
        :param unit: (str) The unit of the n-grams, one of UNITS
        :raises: sppasValueError: n is less than 1, or the unit is unknown
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :raises: sppasKeyError: A visible pronunciation has not been syllabified
        :return: (list of tuple) An n-gram and its number of occurrences each

        """
        if n < 1:
            raise sppasValueError("n", n)
        if (unit in UNITS) is False:
            raise sppasValueError("unit", unit)

        _tokens = swappModelConsultation.__get_tokens(self.__folder.read_visible())
        if unit == UNIT_PHONEMES:
            _separator = separators.phonemes
            _sequences = list()
            for _token, _pronunciation in _tokens:
                _sequences.append(_pronunciation.split(separators.phonemes))
        else:
            _separator = separators.syllables
            _sequences = self.__get_syllables(_tokens, unit)

        _occurrences = dict()
        for _sequence in _sequences:
            for _i in range(len(_sequence) - n + 1):
                _ngram = _separator.join(_sequence[_i:_i + n])
                _occurrences[_ngram] = _occurrences.get(_ngram, 0) + 1

        return sorted(_occurrences.items(), key=lambda _item: _item[1], reverse=True)

    # -----------------------------------------------------------------------

    def export_distribution(self, distribution) -> None:
        """Export a distribution.

        :param distribution: The distribution
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def get_homophones(self) -> list:
        """Find the homophones: the tokens which share a pronunciation.

        :return: (list of tuple) A pronunciation and one of its tokens each, grouped by pronunciation

        """
        _tokens = dict()
        for _token, _pronunciation in swappModelConsultation.__get_tokens(self.__folder.read_visible()):
            if (_pronunciation in _tokens) is False:
                _tokens[_pronunciation] = list()
            _tokens[_pronunciation].append(_token)

        _homophones = list()
        for _pronunciation in _tokens:
            if len(_tokens[_pronunciation]) > 1:
                for _token in _tokens[_pronunciation]:
                    _homophones.append((_pronunciation, _token))

        return _homophones

    # -----------------------------------------------------------------------

    def get_minimal_pairs(self) -> list:
        """Find the minimal pairs.

        Two tokens are a minimal pair when a single phoneme is replaced by
        another one between a pronunciation of the first and a pronunciation
        of the second. The pronunciations which are the same once the phoneme
        at a given rank is masked are gathered, then compared: comparing each
        pronunciation with all the others would be far too long.

        :return: (list of tuple) A token, its pronunciation, another token and its pronunciation each

        """
        _entries = swappModelConsultation.__get_tokens(self.__folder.read_visible())
        _gathered = dict()
        for _i, (_token, _pronunciation) in enumerate(_entries):
            for _masked in swappModelConsultation.__get_masked(_pronunciation):
                if (_masked in _gathered) is False:
                    _gathered[_masked] = list()
                _gathered[_masked].append(_i)

        _pairs = list()
        for _i, (_token, _pronunciation) in enumerate(_entries):
            _others = list()
            for _masked in swappModelConsultation.__get_masked(_pronunciation):
                for _j in _gathered[_masked]:
                    _other, _other_pronunciation = _entries[_j]
                    if _j > _i and _other != _token and _other_pronunciation != _pronunciation:
                        _others.append(_j)
            for _j in sorted(_others):
                _pairs.append(_entries[_i] + _entries[_j])

        return _pairs

    # -----------------------------------------------------------------------

    def get_orthographic_neighbors(self, token: str) -> list:
        """Find the orthographic neighbors of a token.

        They differ from the token only by the substitution of a single
        letter. The dictionary may not contain the token.

        :param token: (str) The token
        :return: (list of tuple) A neighbor and one of its pronunciations each

        """
        _spelling = sppasDictPron.format_token(token)
        _found = list()
        for _token, _pronunciation in swappModelConsultation.__get_tokens(self.__folder.read_visible()):
            if swappModelConsultation.__is_one_substitution(_spelling, _token) is True:
                _found.append((_token, _pronunciation))
        self.__make_visible(_found)

        return _found

    # -----------------------------------------------------------------------

    def get_pronunciation_neighbors(self, token: str) -> list:
        """Find the pronunciation neighbors of a token.

        They form a minimal pair with the token, and are given with all their
        pronunciations.

        :param token: (str) The token
        :raises: sppasKeyError: The dictionary does not contain the token
        :return: (list of tuple) A neighbor and one of its pronunciations each

        """
        _dictionary = self.__folder.read_visible()
        if (token in _dictionary) is False:
            raise sppasKeyError("dictionary", token)

        _spelling = sppasDictPron.format_token(token)
        _own = list()
        for _token, _pronunciation in swappModelConsultation.__get_pronunciations(_dictionary, token):
            _own.append(_pronunciation.split(separators.phonemes))

        _neighbors = list()
        for _token, _pronunciation in swappModelConsultation.__get_tokens(_dictionary):
            if _token == _spelling or _token in _neighbors:
                continue
            _phonemes = _pronunciation.split(separators.phonemes)
            for _own_phonemes in _own:
                if swappModelConsultation.__is_one_substitution(_own_phonemes, _phonemes) is True:
                    _neighbors.append(_token)
                    break

        _found = list()
        for _neighbor in _neighbors:
            _found.extend(swappModelConsultation.__get_pronunciations(_dictionary, _neighbor))
        self.__make_visible(_found)

        return _found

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

    def show_all(self) -> sppasDictPron:
        """Make the whole dictionary visible again.

        :return: (sppasDictPron) The whole dictionary

        """
        _dictionary = self.__folder.read_dictionary()
        self.__folder.write_visible(_dictionary)

        return _dictionary

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __make_visible(self, pronunciations: list) -> None:
        """Make the given tokens, with the given pronunciations, the visible ones.

        :param pronunciations: (list of tuple) A token and one of its pronunciations each

        """
        _visible = sppasDictPron()
        for _token, _pronunciation in pronunciations:
            _visible.add_pron(_token, _pronunciation)
        self.__folder.write_visible(_visible)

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

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_pronunciations(dictionary: sppasDictPron, token: str) -> list:
        """Return the pronunciations of a token the dictionary contains.

        :param dictionary: (sppasDictPron) The dictionary
        :param token: (str) The token
        :return: (list of tuple) The token and one of its pronunciations each

        """
        _spelling = sppasDictPron.format_token(token)
        _pronunciations = list()
        for _pronunciation in dictionary.get(token).split(separators.variants):
            _pronunciations.append((_spelling, _pronunciation))

        return _pronunciations

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_tokens(dictionary: sppasDictPron) -> list:
        """Return the tokens of a dictionary, and not its fillers.

        :param dictionary: (sppasDictPron) The dictionary
        :return: (list of tuple) A token and one of its pronunciations each

        """
        _tokens = list()
        for _entry in dictionary:
            if (_entry in symbols.ortho) is False:
                _tokens.extend(swappModelConsultation.__get_pronunciations(dictionary, _entry))

        return _tokens

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_masked(pronunciation: str) -> list:
        """Return a pronunciation with each of its phonemes masked in turn.

        The mask is the separator of the variants, which no phoneme is.

        :param pronunciation: (str) The pronunciation
        :return: (list of str) As many as there are phonemes

        """
        _phonemes = pronunciation.split(separators.phonemes)
        _all_masked = list()
        for _i in range(len(_phonemes)):
            _masked = _phonemes[:_i] + [separators.variants] + _phonemes[_i + 1:]
            _all_masked.append(separators.phonemes.join(_masked))

        return _all_masked

    # -----------------------------------------------------------------------

    @staticmethod
    def __is_one_substitution(first, second) -> bool:
        """Return True if a single element is replaced between two sequences.

        :param first: (str|list) The letters of a token, or the phonemes of a pronunciation
        :param second: (str|list) The letters of another token, or the phonemes of another pronunciation
        :return: (bool) False when one is longer than the other

        """
        if len(first) != len(second):
            return False

        _replaced = 0
        for _i in range(len(first)):
            if first[_i] != second[_i]:
                _replaced += 1

        return _replaced == 1
