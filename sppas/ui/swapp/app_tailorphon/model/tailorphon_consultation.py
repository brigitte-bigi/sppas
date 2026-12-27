"""
:filename: sppas.ui.swapp.app_tailorphon.model.tailorphon_consultation.py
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
import csv
import logging
import os

from sppas.core.config import paths
from sppas.core.config import separators
from sppas.core.config import sg
from sppas.core.coreutils import sppasKeyError
from sppas.src.analysis import sppasDictPronStats
from sppas.ui import _

from ...services.process import swappProcessProgress

from ..types.tailorphon_columns import swappColumns
from ..types.tailorphon_criteria import swappCriteria
from ..types.tailorphon_phoneme import swappPhoneme
from ..types.tailorphon_syllables import swappSyllables
from ..types.tailorphon_toolargefile import swappTooLargeFile
from ..types.tailorphon_units import swappUnits
from ..types.tailorphon_unknowntoken import swappUnknownToken

from .tailorphon_csv import swappCSVWriter
from .tailorphon_filters import swappPronunciationFilters
from .tailorphon_folder import swappModelFolder
from .tailorphon_syllabifier import swappLanguageSyllabifier

# ---------------------------------------------------------------------------

MSG_SYLLABIFYING = _("Syllabifying the dictionary")
MSG_NOT_SYLLABIFIED = _("The dictionary could not be syllabified.")

# ---------------------------------------------------------------------------


class swappModelConsultation:
    """The domain Consultation: the treatments T03 to T12, T33 and T34.

    The syllables of a pronunciation are those Syllabifier gives, and what is
    searched or counted in the dictionary is what sppasDictPronStats finds.

    Every treatment works on the dictionary of the page, and a search changes
    nothing in it.

    """

    # Where the syllabification stands once every pronunciation is syllabified: writing them is far shorter.
    __SYLLABIFIED_PERCENT = 90

    def __init__(self, folder: swappModelFolder):
        """Create the domain Consultation.

        :param folder: (swappModelFolder) The access to the folder of the session

        """
        self.__folder = folder

    # -----------------------------------------------------------------------

    def look_up(self, token: str) -> list:
        """Look up a token.

        :param token: (str) The token to look up
        :raises: IOError: The dictionary cannot be read
        :return: (list of tuple) The token and one of its pronunciations each, empty if it is not in the dictionary

        """
        if token not in self.__folder.read_dictionary():
            return list()

        return self.__get_stats().get_pronunciations(token)

    # -----------------------------------------------------------------------

    def extract(self, criteria: swappCriteria) -> list:
        """Extract the tokens that have at least one pronunciation which meets criteria.

        :param criteria: (swappCriteria) The criteria
        :raises: IOError: The dictionary or its syllables cannot be read
        :raises: sppasKeyError: A criterion can't be compared, or it bears on syllables the dictionary does not have
        :raises: sppasValueError: A regular expression is not valid, or SPPAS has no more the rules which were applied
        :return: (list of tuple) A token and one of its pronunciations each, with all the pronunciations of the token

        """
        _rows = self.__get_stats().get_tokens()
        _syllables = dict()
        if criteria.bears_on(swappColumns.SYLLABLES) is True:
            _syllables = dict(zip(_rows, self.__get_syllables(_rows, swappUnits.SYLLABLES)))

        _filters = swappPronunciationFilters(self.__folder.read_dictionary(), _syllables)
        _extracted = set(_token for _token, _pronunciation in _filters.match(criteria))

        return [_row for _row in _rows if _row[0] in _extracted]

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
        return swappLanguageSyllabifier.get_langlist()

    # -----------------------------------------------------------------------

    @staticmethod
    def can_syllabify() -> bool:
        """Return True if SPPAS syllabifies at least one language (bool)."""
        return len(swappModelConsultation.get_syll_langlist()) > 0

    # -----------------------------------------------------------------------

    def is_syllabified(self) -> bool:
        """Return True if every pronunciation has its syllables.

        A pronunciation which was added or changed since the dictionary was
        syllabified has none.

        :return: (bool) False if they do not, or if they can't be read

        """
        try:
            _syllables = self.__folder.read_syllables()
            if len(_syllables.get_language()) == 0:
                return False
            return all(_syllables.has(_token, _pronunciation)
                       for _token, _pronunciation in self.__get_stats().get_tokens())
        except Exception as e:
            logging.error("The syllables of the dictionary could not be read: {}".format(e))

        return False

    # -----------------------------------------------------------------------

    @staticmethod
    def get_syllabifying_message() -> str:
        """Return what is said while the dictionary is syllabified (str)."""
        return MSG_SYLLABIFYING

    # -----------------------------------------------------------------------

    def syllabify(self, language: str, progress: swappProcessProgress) -> None:
        """Syllabify the dictionary, with the rules of a language.

        The user chooses the language: it can be another one than the language
        the dictionary is written for. The syllables take the place of those
        the dictionary had. A pronunciation has no syllable when none of its
        phonemes is a vowel. It is done in a process of swapp: when it fails,
        the text of the progress says it, and the syllables stay as they were.

        :param language: (str) The code of the language, one of get_syll_langlist()
        :param progress: (swappProcessProgress) The progress of the process of the syllabification
        :raises: sppasValueError: SPPAS does not syllabify the language
        :raises: IOError: The dictionary cannot be read, or its syllables cannot be written

        """
        progress.set_header(MSG_SYLLABIFYING)
        try:
            self.__folder.write_syllables(self.__annotate(language, progress))
        except swappTooLargeFile as e:
            progress.update(message=str(e))
            raise
        except Exception:
            progress.update(message=MSG_NOT_SYLLABIFIED)
            raise

    # -----------------------------------------------------------------------

    def get_syllabified(self, tokens: list) -> list:
        """Return the pronunciations of tokens with their syllables, as syllabify() wrote them.

        A pronunciation which was added or changed since the dictionary was
        syllabified has none.

        :param tokens: (list of str) Tokens of the dictionary
        :raises: IOError: The dictionary or its syllables cannot be read
        :raises: sppasKeyError: The dictionary has not been syllabified
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :return: (list of tuple) A token, its pronunciation, its syllables, their classes and their structures each

        """
        _syllables = self.__read_syllables()
        _syllabifier = swappLanguageSyllabifier(_syllables.get_language())
        _stats = self.__get_stats()
        _rows = list()
        for _entry in tokens:
            for _token, _pronunciation in _stats.get_pronunciations(_entry):
                _boundaries = _syllables.get(_entry, _pronunciation)
                _row = [_token, _pronunciation]
                for _unit in (swappUnits.SYLLABLES, swappUnits.CLASSES, swappUnits.STRUCTURES):
                    _row.append(separators.syllables.join(
                        _syllabifier.write(_pronunciation, _boundaries, _unit)))
                _rows.append(tuple(_row))

        return _rows

    # -----------------------------------------------------------------------

    @staticmethod
    def get_phonemes() -> list:
        """Return the phonemes SPPAS provides, with their representations and their phonetic features.

        :return: (list of swappPhoneme) Empty if they are missing

        """
        _filename = os.path.join(paths.resources, "phonemes.csv")
        if os.path.isfile(_filename) is False:
            return list()

        try:
            with open(_filename, "r", encoding=sg.__encoding__, newline="") as _fd:
                return [swappPhoneme(_row) for _row in csv.DictReader(_fd, delimiter=swappCSVWriter.DELIMITER)]
        except (OSError, ValueError, csv.Error) as e:
            logging.error("The phonemes could not be read: {}".format(e))
            return list()

    # -----------------------------------------------------------------------

    @staticmethod
    def get_units() -> list:
        """Return the units of the n-grams of a distribution (list of str)."""
        return swappUnits().get_names()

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
        :param unit: (str) The unit of the n-grams, one of swappUnits
        :raises: sppasValueError: n is less than 1, or the unit is unknown
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :raises: sppasKeyError: A pronunciation has not been syllabified
        :return: (list of tuple) An n-gram and its number of occurrences each

        """
        _stats = self.__get_stats()
        if swappUnits().requires_syllables(unit) is False:
            return _stats.get_phonemes_distribution(n)

        return sppasDictPronStats.get_syllables_distribution(self.__get_syllables(_stats.get_tokens(), unit), n)

    # -----------------------------------------------------------------------

    def export_result(self, columns: tuple, rows: list, path: str, name: str) -> str:
        """Write a result as CSV, whole, or not at all.

        Locally, it is written in the file whose path and name are given.
        Online, it is put in the folder of the session, to be downloaded.

        :param columns: (tuple of str) The names of the columns
        :param rows: (list of tuple) One string per column each
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: swappExistingFile: Locally, this file already exists
        :raises: OSError: The file cannot be written
        :return: (str) Name of the written file, with its path

        """
        return swappCSVWriter(columns).write(rows, self.__folder, path, name)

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

        :return: (list of tuple) A pronunciation and one of its entries each, grouped by pronunciation

        """
        return self.__get_stats().get_homophones()

    # -----------------------------------------------------------------------

    def get_nb_minimal_pairs(self) -> int:
        """Count the minimal pairs, and hold none.

        :raises: IOError: The dictionary cannot be read
        :return: (int)

        """
        return sum(1 for _pair in self.__get_stats().iter_minimal_pairs())

    # -----------------------------------------------------------------------

    def get_minimal_pairs(self) -> list:
        """Find the minimal pairs.

        Two tokens are a minimal pair when a single phoneme is replaced by
        another one between a pronunciation of the first and a pronunciation
        of the second. They are given once, with all their pronunciations
        which differ so.

        :return: (list of tuple) A token, its pronunciations, another token and its pronunciations each

        """
        return self.__get_stats().get_minimal_pairs()

    # -----------------------------------------------------------------------

    def get_minimal_pairs_size(self, columns: tuple) -> int:
        """Return the size of the CSV file which would have all the minimal pairs, and hold none.

        :param columns: (tuple of str) The names of the columns
        :raises: IOError: The dictionary cannot be read
        :return: (int) The size, in bytes

        """
        return swappCSVWriter(columns).get_size(self.__get_stats().iter_minimal_pairs())

    # -----------------------------------------------------------------------

    def export_minimal_pairs(self, columns: tuple, path: str, name: str) -> str:
        """Write all the minimal pairs as CSV, one after the other, without holding them, or none of them.

        :param columns: (tuple of str) The names of the columns
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: swappExistingFile: Locally, this file already exists
        :raises: OSError: The dictionary cannot be read, or the file cannot be written
        :return: (str) Name of the written file, with its path

        """
        return swappCSVWriter(columns).write(self.__get_stats().iter_minimal_pairs(), self.__folder, path, name)

    # -----------------------------------------------------------------------

    def get_orthographic_neighbors(self, token: str) -> list:
        """Find the orthographic neighbors of a token.

        They are the tokens which differ from it only by the substitution of a
        single letter. The dictionary may not contain the token.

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
        :raises: swappUnknownToken: The dictionary does not contain the token
        :return: (list of tuple) A neighbor and one of its pronunciations each

        """
        if token not in self.__folder.read_dictionary():
            raise swappUnknownToken(token)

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
        """Return what searches and counts in the dictionary of the page (sppasDictPronStats)."""
        return sppasDictPronStats(self.__folder.read_dictionary())

    # -----------------------------------------------------------------------

    def __read_syllables(self) -> swappSyllables:
        """Return the syllables of the dictionary.

        :raises: IOError: They cannot be read
        :raises: sppasKeyError: The dictionary has not been syllabified
        :return: (swappSyllables)

        """
        _syllables = self.__folder.read_syllables()
        if len(_syllables.get_language()) == 0:
            raise sppasKeyError("syllables", "")

        return _syllables

    # -----------------------------------------------------------------------

    def __get_syllables(self, rows: list, unit: str) -> list:
        """Return the syllables of each pronunciation, written in a unit.

        :param rows: (list of tuple) A token and one of its pronunciations each
        :param unit: (str) SYLLABLES, CLASSES or STRUCTURES of swappUnits
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :raises: sppasKeyError: A pronunciation has not been syllabified
        :return: (list of list) The syllables of a pronunciation each

        """
        _syllables = self.__read_syllables()
        _syllabifier = swappLanguageSyllabifier(_syllables.get_language())
        _written = list()
        for _token, _pronunciation in rows:
            if _syllables.has(_token, _pronunciation) is False:
                raise sppasKeyError("syllables", _token)
            _written.append(_syllabifier.write(_pronunciation, _syllables.get(_token, _pronunciation), unit))

        return _written

    # -----------------------------------------------------------------------

    def __annotate(self, language: str, progress: swappProcessProgress) -> swappSyllables:
        """Return the syllables of each pronunciation of the dictionary.

        :param language: (str) The language whose rules are applied
        :param progress: (swappProcessProgress) The progress, which is set each time its percent goes up
        :raises: IOError: The dictionary cannot be read
        :raises: sppasValueError: SPPAS does not syllabify the language
        :return: (swappSyllables)

        """
        _syllabifier = swappLanguageSyllabifier(language)
        _syllables = swappSyllables(language)
        _dictionary = self.__folder.read_dictionary()
        _stats = self.__get_stats()
        _percent = 0
        for _i, _entry in enumerate(_dictionary, 1):
            for _token, _pronunciation in _stats.get_pronunciations(_entry):
                _syllables.add(_entry, _pronunciation, _syllabifier.syllabify(_pronunciation))
            _reached = swappModelConsultation.__SYLLABIFIED_PERCENT * _i // len(_dictionary)
            if _reached > _percent:
                _percent = _reached
                progress.update(_percent)

        return _syllables
