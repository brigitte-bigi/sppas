"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_modification.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Modification of the Tailorphon application.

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
from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import sppasKeyError
from sppas.src.resources import sppasDictPron
from sppas.ui import _

from .tailorphon_folder import swappModelFolder

# ---------------------------------------------------------------------------

# The number of removed tokens the history keeps.
HISTORY_SIZE = 500

# What the file of a dictionary cannot hold in a token: they end it, or start the number of a variant.
NOT_IN_A_TOKEN = ("(", "[", "]")

MSG_EMPTY_TOKEN = _("A token is expected.")
MSG_WRONG_TOKEN = _("A token cannot contain \"{:s}\".")
MSG_KNOWN_TOKEN = _("The dictionary already contains \"{:s}\".")
MSG_EMPTY_PRONUNCIATION = _("A pronunciation is expected: a sequence of phonemes.")
MSG_WRONG_PRONUNCIATION = _("A pronunciation cannot contain \"{:s}\".")
MSG_KNOWN_PRONUNCIATION = _("\"{:s}\" already has the pronunciation \"{:s}\".")
MSG_NO_PRONUNCIATION = _("\"{:s}\" does not have the pronunciation \"{:s}\".")

# ---------------------------------------------------------------------------


class swappRefusedModification(ValueError):
    """The dictionary cannot be changed as the user asked; its text says why."""

# ---------------------------------------------------------------------------


class swappHistory:
    """What the folder of the session holds of the removals.

    Each removed token is kept in its rank, with its pronunciations as they
    were before the removal, so that the user can restore it. The history
    keeps no more removed tokens than its size.

    """

    def __init__(self):
        """Create a history with no removed token in it."""
        self.__removed = list()
        self.__size = HISTORY_SIZE

    # -----------------------------------------------------------------------

    def put(self, token: str, pronunciations: list) -> None:
        """Add a removed token, with its pronunciations before the removal.

        The oldest removed token is forgotten when the history is full.

        :param token: (str) The removed token
        :param pronunciations: (list of str) Its pronunciations, as they were before the removal

        """
        self.__removed.append((token, list(pronunciations)))
        if len(self.__removed) > self.__size:
            self.__removed.pop(0)

    # -----------------------------------------------------------------------

    def take(self, rank: int) -> tuple:
        """Give a removed token back, and take it out of the history.

        It is named by its rank, since the same token can be there twice. The
        rank of the oldest one is 1.

        :param rank: (int) The rank of the removed token to give back
        :raises: IndexRangeException: No removed token is at this rank
        :return: (tuple) The token, and the list of its pronunciations before the removal

        """
        if rank < 1 or rank > len(self.__removed):
            raise IndexRangeException(rank, 1, len(self.__removed))

        return self.__removed.pop(rank - 1)

    # -----------------------------------------------------------------------

    def get_removed(self) -> list:
        """Return the removed tokens, in their rank.

        :return: (list of tuple) A token, and the list of its pronunciations before the removal, each

        """
        return list(self.__removed)

# ---------------------------------------------------------------------------


class swappModelModification:
    """The domain Modification: the treatments T13 to T20.

    What is removed goes into the history, and comes back from it. A filler
    is an entry of the dictionary like any other one.

    """

    def __init__(self, folder: swappModelFolder):
        """Create the domain Modification.

        :param folder: (swappModelFolder) The access to the folder of the session

        """
        self.__folder = folder

    # -----------------------------------------------------------------------

    def add_token(self, token: str, pronunciations: list) -> list:
        """Add a token, with one or more pronunciations.

        A pronunciation which is empty, or which is given again, is ignored,
        but one at least is not.

        :param token: (str) The token to add
        :param pronunciations: (list of str) Its pronunciations
        :raises: swappRefusedModification: The dictionary already contains the token, or it cannot be written
        :raises: IOError: The dictionary cannot be read or written
        :return: (list of str) The pronunciations which were ignored: an empty string, or the one given again

        """
        _spelling = swappModelModification.__get_spelling(token)
        _sequences = list()
        _ignored = list()
        for _pronunciation in pronunciations:
            if len(_pronunciation.replace(separators.phonemes, " ").strip()) == 0:
                _ignored.append("")
                continue
            _sequence = swappModelModification.__get_sequence(_pronunciation)
            if _sequence in _sequences:
                _ignored.append(_sequence)
            else:
                _sequences.append(_sequence)
        if len(_sequences) == 0:
            raise swappRefusedModification(MSG_EMPTY_PRONUNCIATION)

        _dictionary = self.__folder.read_dictionary()
        if _spelling in _dictionary:
            raise swappRefusedModification(MSG_KNOWN_TOKEN.format(_spelling))

        for _sequence in _sequences:
            _dictionary.add_pron(_spelling, _sequence)
        self.__write(_dictionary)

        return _ignored

    # -----------------------------------------------------------------------

    def remove_token(self, token: str) -> None:
        """Remove a token, which goes into the history with its pronunciations.

        :param token: (str) The token to remove
        :raises: sppasKeyError: The dictionary does not contain the token
        :raises: IOError: The dictionary or the history cannot be read or written

        """
        _dictionary, _variants = self.__read_with(token)
        _history = self.__read_history()
        _history.put(sppasDictPron.format_token(token), _variants)
        _dictionary.remove(token)
        self.__folder.write_removal(_dictionary, _history)

    # -----------------------------------------------------------------------

    def remove_tokens(self, criteria) -> None:
        """Remove the tokens that meet criteria.

        :param criteria: The criteria
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def add_pronunciation(self, token: str, pronunciation: str) -> None:
        """Add a pronunciation to a token.

        :param token: (str) The token
        :param pronunciation: (str) The pronunciation to add
        :raises: sppasKeyError: The dictionary does not contain the token
        :raises: swappRefusedModification: The token already has the pronunciation, or it cannot be written
        :raises: IOError: The dictionary cannot be read or written

        """
        _dictionary, _variants = self.__read_with(token)
        _dictionary.add_pron(token, swappModelModification.__get_new_sequence(token, _variants, pronunciation))
        self.__write(_dictionary)

    # -----------------------------------------------------------------------

    def change_pronunciation(self, token: str, pronunciation: str, new: str) -> tuple:
        """Change a pronunciation of a token.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations
        :param new: (str) The new pronunciation
        :raises: sppasKeyError: The dictionary does not contain the token
        :raises: swappRefusedModification: The token does not have the pronunciation, or already has the new one
        :raises: IOError: The dictionary cannot be read or written
        :return: (tuple) The token, the pronunciation and the new one, as the dictionary holds them

        """
        _dictionary, _variants = self.__read_with(token)
        _former = swappModelModification.__get_variant(token, _variants, pronunciation)
        _sequence = swappModelModification.__get_new_sequence(token, _variants, new)
        _dictionary.replace_pron(token, _former, _sequence)
        self.__write(_dictionary)

        return sppasDictPron.format_token(token), _former, _sequence

    # -----------------------------------------------------------------------

    def remove_pronunciation(self, token: str, pronunciation: str) -> None:
        """Remove a pronunciation of a token.

        The token goes into the history, with its pronunciations as they were.
        It is removed from the dictionary when it loses its last one.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations
        :raises: sppasKeyError: The dictionary does not contain the token
        :raises: swappRefusedModification: The token does not have the pronunciation
        :raises: IOError: The dictionary or the history cannot be read or written

        """
        _dictionary, _variants = self.__read_with(token)
        _former = swappModelModification.__get_variant(token, _variants, pronunciation)
        _history = self.__read_history()
        _history.put(sppasDictPron.format_token(token), _variants)
        _dictionary.remove_pron(token, _former)
        self.__folder.write_removal(_dictionary, _history)

    # -----------------------------------------------------------------------

    def remove_pronunciations(self, criteria) -> None:
        """Remove the pronunciations that meet criteria.

        :param criteria: The criteria
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def restore(self, rank: int) -> list:
        """Restore a removed token of the history, as it was before the removal.

        Its pronunciations replace those the dictionary has for it, if any.

        :param rank: (int) The rank of the token in the history; the one of the oldest is 1
        :raises: IndexRangeException: No removed token is at this rank
        :raises: IOError: The dictionary or the history cannot be read or written
        :return: (list of str) The tokens which changed: the restored one

        """
        _history = self.__read_history()
        _token, _pronunciations = _history.take(rank)
        _dictionary = self.__folder.read_dictionary()
        if _token in _dictionary:
            _dictionary.remove(_token)
        for _pronunciation in _pronunciations:
            _dictionary.add_pron(_token, _pronunciation)
        self.__folder.write_removal(_dictionary, _history)

        return [_token]

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __read_history(self) -> swappHistory:
        """Return the history of the folder of the session (swappHistory)."""
        _history = swappHistory()
        for _token, _pronunciations in self.__folder.read_history():
            _history.put(_token, _pronunciations)

        return _history

    # -----------------------------------------------------------------------

    def __read_with(self, token: str) -> tuple:
        """Return the dictionary of the page, which contains a token.

        :param token: (str) The token
        :raises: sppasKeyError: The dictionary does not contain the token
        :raises: swappRefusedModification: The given token is empty
        :return: (tuple) The dictionary, and the list of the pronunciations of the token

        """
        if len(sppasDictPron.format_token(token)) == 0:
            raise swappRefusedModification(MSG_EMPTY_TOKEN)

        _dictionary = self.__folder.read_dictionary()
        if (token in _dictionary) is False:
            raise sppasKeyError("dictionary", token)

        return _dictionary, _dictionary.get(token).split(separators.variants)

    # -----------------------------------------------------------------------

    def __write(self, dictionary: sppasDictPron) -> None:
        """Write the dictionary of the page, which is no more the one of its file.

        :param dictionary: (sppasDictPron) The dictionary
        :raises: IOError: The dictionary cannot be written

        """
        _filename, _saved, _language, _code = self.__folder.read_state()
        self.__folder.write_dictionary(dictionary, _filename, False, _language, _code)

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_spelling(token: str) -> str:
        """Return a new token, as the dictionary holds it.

        :param token: (str) The token, as the user wrote it
        :raises: swappRefusedModification: It is empty, or the file of a dictionary cannot hold it
        :return: (str)

        """
        _spelling = sppasDictPron.format_token(token)
        if len(_spelling) == 0:
            raise swappRefusedModification(MSG_EMPTY_TOKEN)
        for _character in NOT_IN_A_TOKEN:
            if _character in _spelling:
                raise swappRefusedModification(MSG_WRONG_TOKEN.format(_character))

        return _spelling

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_sequence(pronunciation: str) -> str:
        """Return a pronunciation the user wrote, as the dictionary holds it.

        The user separates the phonemes by "-" or by whitespace. A phoneme
        contains none of the separators of SPPAS.

        :param pronunciation: (str) The pronunciation, as the user wrote it
        :raises: swappRefusedModification: It has no phoneme, or it contains what separates two syllables or
            two pronunciations
        :return: (str)

        """
        for _separator in (separators.syllables, separators.variants):
            if _separator in pronunciation:
                raise swappRefusedModification(MSG_WRONG_PRONUNCIATION.format(_separator))

        _phonemes = pronunciation.replace(separators.phonemes, " ").split()
        if len(_phonemes) == 0:
            raise swappRefusedModification(MSG_EMPTY_PRONUNCIATION)

        return separators.phonemes.join(_phonemes)

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_new_sequence(token: str, variants: list, pronunciation: str) -> str:
        """Return a pronunciation the user wrote, which the token does not have.

        :param token: (str) The token
        :param variants: (list of str) The pronunciations of the token
        :param pronunciation: (str) The pronunciation, as the user wrote it
        :raises: swappRefusedModification: The token has it, or it cannot be written
        :return: (str) The pronunciation, as the dictionary holds it

        """
        _sequence = swappModelModification.__get_sequence(pronunciation)
        if _sequence in variants:
            raise swappRefusedModification(
                MSG_KNOWN_PRONUNCIATION.format(sppasDictPron.format_token(token), _sequence))

        return _sequence

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_variant(token: str, variants: list, pronunciation: str) -> str:
        """Return the pronunciation of a token the user chose.

        :param token: (str) The token
        :param variants: (list of str) The pronunciations of the token
        :param pronunciation: (str) The one the user chose
        :raises: swappRefusedModification: The token does not have it, or none is chosen
        :return: (str)

        """
        if len(pronunciation) == 0:
            raise swappRefusedModification(MSG_EMPTY_PRONUNCIATION)
        if (pronunciation in variants) is False:
            raise swappRefusedModification(
                MSG_NO_PRONUNCIATION.format(sppasDictPron.format_token(token), pronunciation))

        return pronunciation
