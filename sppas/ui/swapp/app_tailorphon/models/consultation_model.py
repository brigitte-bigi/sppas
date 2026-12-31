"""
:filename: sppas.ui.swapp.app_tailorphon.models.consultation_model.py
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
from collections.abc import Iterator
import csv
import logging
import os

from sppas.core.config import paths
from sppas.core.config import separators
from sppas.core.config import sg
from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis import sppasDictPronStats
from sppas.src.resources import sppasDictPron

from sppas.ui.swapp.services.process import swappProcessProgress

from ..tailorphon_exc import swappRefusedAction

from .columns import tailorphon_columns
from .criteria import swappCriteria
from .folder_model import swappFolderModel
from .pronunciation_filters import swappPronunciationFilters
from .saving_model import swappSavingModel
from .syllabification_model import swappSyllabificationModel
from .syllables import swappSyllables

# ---------------------------------------------------------------------------


class swappConsultationModel:
    """Everything which is asked to the dictionary and which does not change it.

    This class answers the questions of the user on the open dictionary:

        - look up a token, or extract the tokens which meet criteria, and write
          them in a dictionary;
        - find the homophones, the minimal pairs, and the orthographic or the
          pronunciation neighbors of a token;
        - compute the distribution of the n-grams of phonemes or of syllables;
        - syllabify the dictionary, and show the syllables.

    It does not compute the searches itself: they are the ones of
    sppasDictPronStats. The syllables are the ones swappSyllabificationModel
    gives, and the criteria are applied by swappPronunciationFilters.

    The entries of the dictionary stay as they are. The syllables are written in
    a file of their own, in the folder of the session. They are related to the
    pronunciation they were made for: a pronunciation which is added or changed
    afterward has none, until the dictionary is syllabified again.

    """

    def __init__(self, folder: swappFolderModel):
        """Create the domain Consultation.

        :param folder: (swappFolderModel) The access to the folder of the session
        :raises: sppasTypeError: The given folder is not a swappFolderModel

        """
        if isinstance(folder, swappFolderModel) is False:
            raise sppasTypeError(folder, "swappFolderModel")

        self.__folder = folder

    # -----------------------------------------------------------------------

    def look_up(self, token: str) -> list:
        """Look up a token.

        :param token: (str) The token to look up
        :raises: sppasIOError: The dictionary cannot be read
        :return: (list of tuple) The token and one of its pronunciations each, empty if it is not in the dictionary

        """
        # An unknown token is not an error: nothing is found.
        if token not in self.__folder.read_dictionary():
            return list()

        return self.__get_stats().get_pronunciations(token)

    # -----------------------------------------------------------------------

    def extract(self, criteria: swappCriteria, all_pronunciations: bool = False) -> sppasDictPron:
        """Extract the tokens that have at least one pronunciation which meets criteria.

        :param criteria: (swappCriteria) The criteria
        :param all_pronunciations: (bool) Keep all the pronunciations of these tokens, and not only the ones which
            meet the criteria
        :raises: sppasIOError: The dictionary or its syllables cannot be read
        :raises: sppasKeyError: A criterion can't be compared, or it bears on syllables the dictionary does not have
        :raises: sppasValueError: A regular expression is not valid, or SPPAS has no more the rules which were applied
        :return: (sppasDictPron) The extracted tokens, with the pronunciations which are kept

        """
        # The syllables are read only if a criterion requires them: the dictionary may not have been
        # syllabified.
        _syllables = dict()

        if criteria.bears_on(tailorphon_columns.syllables) is True:
            _rows = self.__get_stats().get_tokens()
            _written = self.__get_syllables(_rows, "syllables")
            _syllables = dict(zip(_rows, _written))

        _filters = swappPronunciationFilters(self.__folder.read_dictionary(), _syllables)

        return _filters.match(criteria, all_pronunciations)

    # -----------------------------------------------------------------------

    def export_tokens(self, tokens: list, path: str, name: str) -> str:
        """Write the extracted tokens in a dictionary, for the user.

        :param tokens: (list of tuple) A token and one of its pronunciations each, as extract() kept them
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: swappTooLargeFile: Online, the file is larger than the server accepts
        :raises: sppasIOError: The file cannot be written
        :return: (str) Name of the written file, with its path

        """
        _extracted = sppasDictPron()
        for _token, _pronunciation in tokens:
            _extracted.add_pron(_token, _pronunciation)

        _filename = os.path.abspath(os.path.join(path, name))
        _saving = swappSavingModel(self.__folder)

        return _saving.write_file(_extracted, _filename)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_syll_langlist() -> list:
        """Return the languages SPPAS syllabifies.

        They are the languages the syllabification has rules for: none until
        the Setup app of SPPAS has been run.

        :return: (list of str) The codes of the languages

        """
        return swappSyllabificationModel.get_langlist()

    # -----------------------------------------------------------------------

    @staticmethod
    def can_syllabify() -> bool:
        """Return True if SPPAS syllabifies at least one language (bool)."""
        return len(swappConsultationModel.get_syll_langlist()) > 0

    # -----------------------------------------------------------------------

    def is_syllabified(self) -> bool:
        """Return True if every pronunciation has its syllables.

        A pronunciation which was added or changed since the dictionary was
        syllabified has none.

        :return: (bool) False if they do not, or if they can't be read

        """
        try:
            _syllables = self.__folder.read_syllables()

            # No language means that the dictionary was never syllabified.
            if len(_syllables.get_language()) == 0:
                return False

            for _token, _pronunciation in self.__get_stats().get_tokens():
                if _syllables.has(_token, _pronunciation) is False:
                    return False

            return True

        # The syllables can be computed again: if their file can't be read, the page is shown without
        # them.
        except sppasIOError as e:
            logging.error("The syllables of the dictionary could not be read: {}".format(e))

        return False

    # -----------------------------------------------------------------------

    def syllabify(self, language: str, progress: swappProcessProgress) -> None:
        """Syllabify the dictionary, with the rules of a language.

        The user chooses the language: it can be another one than the language
        the dictionary is written for. The syllables take the place of those
        the dictionary had. A pronunciation has no syllable when none of its
        phonemes is a vowel. It is done in a process of swapp: when it fails,
        the syllables stay as they were.

        :param language: (str) The code of the language, one of get_syll_langlist()
        :param progress: (swappProcessProgress) The progress of the process of the syllabification
        :raises: sppasValueError: SPPAS does not syllabify the language
        :raises: swappTooLargeFile: The syllables are too large
        :raises: sppasIOError: The dictionary cannot be read, or its syllables cannot be written

        """
        self.__folder.write_syllables(self.__annotate(language, progress))

    # -----------------------------------------------------------------------

    def get_syllabified(self, tokens: list) -> list:
        """Return the pronunciations of tokens with their syllables, as syllabify() wrote them.

        A pronunciation which was added or changed since the dictionary was
        syllabified has none.

        :param tokens: (list of str) Tokens of the dictionary
        :raises: sppasIOError: The dictionary or its syllables cannot be read
        :raises: sppasKeyError: The dictionary has not been syllabified
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :return: (list of tuple) A token, its pronunciation, its syllables, their classes and their structures each

        """
        _syllables = self.__read_syllables()

        # The boundaries of the syllables are in the file, but not their classes: they depend on the
        # rules, which are the ones of the language the dictionary was syllabified with.
        _syllabifier = swappSyllabificationModel(_syllables.get_language())
        _stats = self.__get_stats()
        _rows = list()
        for _entry in tokens:
            for _token, _pronunciation in _stats.get_pronunciations(_entry):
                _boundaries = _syllables.get(_entry, _pronunciation)
                _row = [_token, _pronunciation]

                # One column of the table is written for each unit.
                for _unit in ("syllables", "syllable classes", "syllable structures"):
                    _written = _syllabifier.write(_pronunciation, _boundaries, _unit)
                    _row.append(separators.syllables.join(_written))

                _rows.append(tuple(_row))

        return _rows

    # -----------------------------------------------------------------------

    @staticmethod
    def get_phonemes() -> list:
        """Return the phonemes SPPAS provides, with their representations and their phonetic features.

        :return: (list of dict) What is said of each phoneme, by the name of the column, empty if they are missing

        """
        _filename = os.path.join(paths.resources, "phonemes.csv")
        if os.path.isfile(_filename) is False:
            return list()

        try:
            with open(_filename, "r", encoding=sg.__encoding__, newline="") as _fd:
                return list(csv.DictReader(_fd, delimiter=";"))
        except (OSError, ValueError, csv.Error) as e:
            logging.error("The phonemes could not be read: {}".format(e))
            return list()

    # -----------------------------------------------------------------------

    def get_units(self) -> list:
        """Return the units of the n-grams a distribution can be computed over.

        The syllables, their classes and their structures require that the
        dictionary has been syllabified.

        :return: (list of str)

        """
        if self.is_syllabified() is True:
            return swappConsultationModel.__get_all_units()

        return ["phonemes"]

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
        :param unit: (str) The unit of the n-grams
        :raises: sppasValueError: n is less than 1, or the unit is unknown
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :raises: sppasKeyError: A pronunciation has not been syllabified
        :return: (list of tuple) An n-gram and its number of occurrences each

        """
        _stats = self.__get_stats()

        # An unknown unit is verified first: it is an error, whether the dictionary is syllabified or not.
        if unit not in swappConsultationModel.__get_all_units():
            raise sppasValueError("unit", unit)

        if unit == "phonemes":
            return _stats.get_phonemes_distribution(n)

        _syllables = self.__get_syllables(_stats.get_tokens(), unit)

        return sppasDictPronStats.get_syllables_distribution(_syllables, n)

    # -----------------------------------------------------------------------

    def get_dictionary_phonemes(self) -> list:
        """Return the phonemes of the pronunciations of the dictionary.

        They are the keys the page offers to write a pronunciation.

        :return: (list of str) In alphabetical order, each one once

        """
        _phonemes = set()
        for _token, _pronunciation in self.__get_stats().get_tokens():
            _phonemes.update(_pronunciation.split(separators.phonemes))

        # An entry with no pronunciation gives an empty string, which is not a phoneme.
        _phonemes.discard("")

        # In X-SAMPA, a letter and its uppercase are two phonemes: they are placed side by side.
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

        :raises: sppasIOError: The dictionary cannot be read
        :return: (int)

        """
        return sum(1 for _pair in self.iter_minimal_pairs())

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

    def iter_minimal_pairs(self) -> Iterator:
        """Give the minimal pairs one after the other, and hold none.

        :raises: sppasIOError: The dictionary cannot be read
        :return: (iterator of tuple) A token, its pronunciations, another token and its pronunciations each

        """
        return self.__get_stats().iter_minimal_pairs()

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
        :raises: swappRefusedAction: The dictionary does not contain the token
        :return: (list of tuple) A neighbor and one of its pronunciations each

        """
        if token not in self.__folder.read_dictionary():
            raise swappRefusedAction("unknown_token", token)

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

    @staticmethod
    def __get_all_units() -> list:
        """Return the units of the n-grams, whether the dictionary has its syllables or not (list of str)."""
        return ["phonemes", "syllables", "syllable classes", "syllable structures"]

    # -----------------------------------------------------------------------

    def __get_stats(self) -> sppasDictPronStats:
        """Return what searches and counts in the dictionary of the page (sppasDictPronStats)."""
        return sppasDictPronStats(self.__folder.read_dictionary())

    # -----------------------------------------------------------------------

    def __read_syllables(self) -> swappSyllables:
        """Return the syllables of the dictionary.

        :raises: sppasIOError: They cannot be read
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
        :param unit: (str) The syllables, the syllable classes or the syllable structures
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :raises: sppasKeyError: A pronunciation has not been syllabified
        :return: (list of list) The syllables of a pronunciation each

        """
        _syllables = self.__read_syllables()
        _syllabifier = swappSyllabificationModel(_syllables.get_language())
        _written = list()
        for _token, _pronunciation in rows:
            # A pronunciation without its syllables would be missing in what is counted or compared: it is an
            # error, and it is not skipped.
            if _syllables.has(_token, _pronunciation) is False:
                raise sppasKeyError("syllables", _token)

            _boundaries = _syllables.get(_token, _pronunciation)
            _syllabified = _syllabifier.write(_pronunciation, _boundaries, unit)
            _written.append(_syllabified)

        return _written

    # -----------------------------------------------------------------------

    def __annotate(self, language: str, progress: swappProcessProgress) -> swappSyllables:
        """Return the syllables of each pronunciation of the dictionary.

        :param language: (str) The language whose rules are applied
        :param progress: (swappProcessProgress) The progress, which is set each time its percent goes up
        :raises: sppasIOError: The dictionary cannot be read
        :raises: sppasValueError: SPPAS does not syllabify the language
        :return: (swappSyllables)

        """
        _syllabifier = swappSyllabificationModel(language)
        _syllables = swappSyllables(language)
        _dictionary = self.__folder.read_dictionary()
        _stats = self.__get_stats()
        _percent = 0
        for _i, _entry in enumerate(_dictionary, 1):
            for _token, _pronunciation in _stats.get_pronunciations(_entry):
                _syllables.add(_entry, _pronunciation, _syllabifier.syllabify(_pronunciation))

            # Writing the syllables is far shorter than finding them.
            _reached = 90 * _i // len(_dictionary)

            # The progress is a file: it is written only when its percent goes up, and not for each token.
            if _reached > _percent:
                _percent = _reached
                progress.update(_percent)

        return _syllables
