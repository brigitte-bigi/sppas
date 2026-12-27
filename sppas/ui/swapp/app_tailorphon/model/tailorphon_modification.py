"""
:filename: sppas.ui.swapp.app_tailorphon.model.tailorphon_modification.py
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
from sppas.src.analysis import sppasDictPronStats
from sppas.src.resources import sppasDictPron
from sppas.ui import _

from ..types.tailorphon_change import swappTokenChange
from ..types.tailorphon_refusedaction import swappRefusedAction
from ..types.tailorphon_unknowntoken import swappUnknownToken

from .tailorphon_folder import swappModelFolder

# ---------------------------------------------------------------------------

MSG_EMPTY_TOKEN = _("A token is expected.")
MSG_WRONG_TOKEN = _("A token cannot contain \"{:s}\".")
MSG_KNOWN_TOKEN = _("The dictionary already contains \"{:s}\".")
MSG_EMPTY_PRONUNCIATION = _("A pronunciation is expected: a sequence of phonemes.")
MSG_WRONG_PRONUNCIATION = _("A pronunciation cannot contain \"{:s}\".")
MSG_KNOWN_PRONUNCIATION = _("\"{:s}\" already has the pronunciation \"{:s}\".")
MSG_NO_PRONUNCIATION = _("\"{:s}\" does not have the pronunciation \"{:s}\".")
MSG_NOT_IN_HISTORY = _("This token is no longer among the removed ones.")

# ---------------------------------------------------------------------------


class swappModelModification:
    """The domain Modification: the treatments T13 to T20.

    What is removed goes into the history, and comes back from it.

    """

    # What the file of a dictionary cannot hold in a token: they end it, or start the number of a variant.
    __NOT_IN_A_TOKEN = ("(", "[", "]")

    def __init__(self, folder: swappModelFolder):
        """Create the domain Modification.

        :param folder: (swappModelFolder) The access to the folder of the session

        """
        self.__folder = folder

    # -----------------------------------------------------------------------

    def add_token(self, token: str, pronunciations: list) -> swappTokenChange:
        """Add a token, with one or more pronunciations.

        A pronunciation which is empty, or which is given again, is ignored,
        but one at least is not.

        :param token: (str) The token to add
        :param pronunciations: (list of str) Its pronunciations
        :raises: swappRefusedAction: The dictionary already contains the token, or it cannot be written
        :raises: IOError: The dictionary cannot be read or written
        :return: (swappTokenChange) The token, with the pronunciations which were ignored

        """
        _spelling = swappModelModification.__get_spelling(token)
        _sequences = list()
        _ignored = list()
        for _pronunciation in pronunciations:
            _sequence = swappModelModification.__get_sequence(_pronunciation)
            if len(_sequence) == 0 or _sequence in _sequences:
                _ignored.append(_sequence)
            else:
                _sequences.append(_sequence)
        if len(_sequences) == 0:
            raise swappRefusedAction(MSG_EMPTY_PRONUNCIATION)

        _dictionary = self.__folder.read_dictionary()
        if _spelling in _dictionary:
            raise swappRefusedAction(MSG_KNOWN_TOKEN.format(_spelling))

        for _sequence in _sequences:
            _dictionary.add_pron(_spelling, _sequence)
        self.__folder.write_change(_dictionary)

        return swappTokenChange(_spelling, ignored=tuple(_ignored))

    # -----------------------------------------------------------------------

    def remove_token(self, token: str) -> swappTokenChange:
        """Remove a token, which goes into the history with its pronunciations.

        :param token: (str) The token to remove
        :raises: swappRefusedAction: The dictionary does not contain the token, or it is empty
        :raises: IOError: The dictionary or the history cannot be read or written
        :return: (swappTokenChange)

        """
        _dictionary = self.__read_with(token)
        _history = self.__folder.read_history()
        _history.put(sppasDictPron.format_token(token), swappModelModification.__get_variants(_dictionary, token))
        _dictionary.remove(token)
        self.__folder.write_removal(_dictionary, _history)

        return swappTokenChange(sppasDictPron.format_token(token))

    # -----------------------------------------------------------------------

    def remove_tokens(self, criteria) -> None:
        """Remove the tokens that meet criteria.

        :param criteria: The criteria
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def add_pronunciation(self, token: str, pronunciation: str) -> swappTokenChange:
        """Add a pronunciation to a token.

        :param token: (str) The token
        :param pronunciation: (str) The pronunciation to add
        :raises: swappRefusedAction: The dictionary does not contain the token, the token already has the
            pronunciation, or it cannot be written
        :raises: IOError: The dictionary cannot be read or written
        :return: (swappTokenChange) The token, with the pronunciation which was added

        """
        _dictionary = self.__read_with(token)
        _sequence = swappModelModification.__get_new_sequence(_dictionary, token, pronunciation)
        _dictionary.add_pron(token, _sequence)
        self.__folder.write_change(_dictionary)

        return swappTokenChange(sppasDictPron.format_token(token), _sequence)

    # -----------------------------------------------------------------------

    def change_pronunciation(self, token: str, pronunciation: str, new: str) -> swappTokenChange:
        """Change a pronunciation of a token.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations
        :param new: (str) The new pronunciation
        :raises: swappRefusedAction: The dictionary does not contain the token, the token does not have the
            pronunciation, or already has the new one
        :raises: IOError: The dictionary cannot be read or written
        :return: (swappTokenChange) The token, with its new pronunciation

        """
        _dictionary = self.__read_with(token)
        swappModelModification.__test_variant(_dictionary, token, pronunciation)
        _sequence = swappModelModification.__get_new_sequence(_dictionary, token, new)
        _dictionary.replace_pron(token, pronunciation, _sequence)
        self.__folder.write_change(_dictionary)

        return swappTokenChange(sppasDictPron.format_token(token), _sequence)

    # -----------------------------------------------------------------------

    def remove_pronunciation(self, token: str, pronunciation: str) -> swappTokenChange:
        """Remove a pronunciation of a token.

        The token goes into the history, with its pronunciations as they were.
        It is removed from the dictionary when it loses its last one.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations
        :raises: swappRefusedAction: The dictionary does not contain the token, or the token does not have the
            pronunciation
        :raises: IOError: The dictionary or the history cannot be read or written
        :return: (swappTokenChange)

        """
        _dictionary = self.__read_with(token)
        swappModelModification.__test_variant(_dictionary, token, pronunciation)
        _history = self.__folder.read_history()
        _history.put(sppasDictPron.format_token(token), swappModelModification.__get_variants(_dictionary, token))
        _dictionary.remove_pron(token, pronunciation)
        self.__folder.write_removal(_dictionary, _history)

        return swappTokenChange(sppasDictPron.format_token(token))

    # -----------------------------------------------------------------------

    def remove_pronunciations(self, criteria) -> None:
        """Remove the pronunciations that meet criteria.

        :param criteria: The criteria
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def restore(self, rank: int) -> swappTokenChange:
        """Restore a removed token of the history, as it was before the removal.

        Its pronunciations replace those the dictionary has for it, if any.

        :param rank: (int) The rank of the token in the history; the one of the oldest is 1
        :raises: swappRefusedAction: No removed token is at this rank
        :raises: IOError: The dictionary or the history cannot be read or written
        :return: (swappTokenChange) The restored token

        """
        _history = self.__folder.read_history()
        try:
            _removed = _history.take(rank)
        except IndexRangeException:
            raise swappRefusedAction(MSG_NOT_IN_HISTORY)

        _dictionary = self.__folder.read_dictionary()
        if _removed.get_token() in _dictionary:
            _dictionary.remove(_removed.get_token())
        for _pronunciation in _removed.get_pronunciations():
            _dictionary.add_pron(_removed.get_token(), _pronunciation)
        self.__folder.write_removal(_dictionary, _history)

        return swappTokenChange(_removed.get_token())

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __read_with(self, token: str) -> sppasDictPron:
        """Return the dictionary of the page, which contains a token.

        :param token: (str) The token
        :raises: swappUnknownToken: The dictionary does not contain the token
        :raises: swappRefusedAction: The given token is empty
        :return: (sppasDictPron)

        """
        if len(sppasDictPron.format_token(token)) == 0:
            raise swappRefusedAction(MSG_EMPTY_TOKEN)

        _dictionary = self.__folder.read_dictionary()
        if token not in _dictionary:
            raise swappUnknownToken(token)

        return _dictionary

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_variants(dictionary: sppasDictPron, token: str) -> list:
        """Return the pronunciations of a token.

        :param dictionary: (sppasDictPron) The dictionary
        :param token: (str) One of its tokens
        :return: (list of str)

        """
        return [_row[1] for _row in sppasDictPronStats(dictionary).get_pronunciations(token)]

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_spelling(token: str) -> str:
        """Return a new token, as the dictionary holds it.

        :param token: (str) The token, as the user wrote it
        :raises: swappRefusedAction: It is empty, or the file of a dictionary cannot hold it
        :return: (str)

        """
        _spelling = sppasDictPron.format_token(token)
        if len(_spelling) == 0:
            raise swappRefusedAction(MSG_EMPTY_TOKEN)
        for _character in swappModelModification.__NOT_IN_A_TOKEN:
            if _character in _spelling:
                raise swappRefusedAction(MSG_WRONG_TOKEN.format(_character))

        return _spelling

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_sequence(pronunciation: str) -> str:
        """Return a pronunciation the user wrote, as the dictionary holds it.

        The user separates the phonemes by "-" or by whitespace. A phoneme
        contains none of the separators of SPPAS.

        :param pronunciation: (str) The pronunciation, as the user wrote it
        :raises: swappRefusedAction: It contains what separates two syllables or two pronunciations
        :return: (str) Empty if it has no phoneme

        """
        for _separator in (separators.syllables, separators.variants):
            if _separator in pronunciation:
                raise swappRefusedAction(MSG_WRONG_PRONUNCIATION.format(_separator))

        return separators.phonemes.join(pronunciation.replace(separators.phonemes, " ").split())

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_new_sequence(dictionary: sppasDictPron, token: str, pronunciation: str) -> str:
        """Return a pronunciation the user wrote, which the token does not have.

        :param dictionary: (sppasDictPron) The dictionary
        :param token: (str) One of its tokens
        :param pronunciation: (str) The pronunciation, as the user wrote it
        :raises: swappRefusedAction: The token has it, it has no phoneme, or it cannot be written
        :return: (str) The pronunciation, as the dictionary holds it

        """
        _sequence = swappModelModification.__get_sequence(pronunciation)
        if len(_sequence) == 0:
            raise swappRefusedAction(MSG_EMPTY_PRONUNCIATION)
        if dictionary.is_pron_of(token, _sequence) is True:
            raise swappRefusedAction(MSG_KNOWN_PRONUNCIATION.format(sppasDictPron.format_token(token), _sequence))

        return _sequence

    # -----------------------------------------------------------------------

    @staticmethod
    def __test_variant(dictionary: sppasDictPron, token: str, pronunciation: str) -> None:
        """Raise an exception if a token does not have the pronunciation the user chose.

        :param dictionary: (sppasDictPron) The dictionary
        :param token: (str) One of its tokens
        :param pronunciation: (str) The one the user chose
        :raises: swappRefusedAction: The token does not have it, or none is chosen

        """
        if len(pronunciation) == 0:
            raise swappRefusedAction(MSG_EMPTY_PRONUNCIATION)
        if dictionary.is_pron_of(token, pronunciation) is False:
            raise swappRefusedAction(MSG_NO_PRONUNCIATION.format(sppasDictPron.format_token(token), pronunciation))
