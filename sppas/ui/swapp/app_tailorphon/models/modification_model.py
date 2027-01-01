"""
:filename: sppas.ui.swapp.app_tailorphon.models.modification_model.py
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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis import sppasDictPronStats
from sppas.src.resources import sppasDictPron

from sppas.ui.swapp.services.process import swappProcessProgress

from ..tailorphon_exc import swappEmptyPronunciation
from ..tailorphon_exc import swappEmptyToken
from ..tailorphon_exc import swappKnownPronunciation
from ..tailorphon_exc import swappKnownToken
from ..tailorphon_exc import swappNoRules
from ..tailorphon_exc import swappNotInHistory
from ..tailorphon_exc import swappNotPerformed
from ..tailorphon_exc import swappUnknownPronunciation
from ..tailorphon_exc import swappUnknownToken
from ..tailorphon_exc import swappWrongPronunciation
from ..tailorphon_exc import swappWrongToken

from .folder_model import swappFolderModel
from .history import swappHistory
from .restoration import swappRestoration
from .syllabification_model import swappSyllabificationModel
from .syllables import swappSyllables

# ---------------------------------------------------------------------------


class swappModificationModel:
    """Change the entries of the dictionary: tokens and pronunciations.

    A token or a pronunciation can be added, changed or removed, and what was
    removed can be restored. Each change is immediately written in the folder of
    the session, but never in the file of the dictionary: the user saves it.

    What the user writes is verified before the dictionary is changed. If it
    can't be accepted, a swappRefusedAction is raised with the reason, and nothing
    is changed. For example, a token has at least one pronunciation, and it has
    the same one only once.

    What is removed is added to the history, with all the pronunciations the
    token had before. A token whose last pronunciation is removed is removed too.

    In a syllabified dictionary, every pronunciation has its syllables: the ones
    of a pronunciation which is added, changed or restored are computed before it is
    written, with the rules the dictionary was syllabified with.

    Each method which changes a single token returns the same dictionary, to say what
    was changed: the token as it is in the dictionary, and its new pronunciation if
    there is one.

    """

    def __init__(self, folder: swappFolderModel):
        """Create the domain Modification.

        :param folder: (swappFolderModel) The access to the folder of the session
        :raises: sppasTypeError: The given folder is not a swappFolderModel

        """
        if isinstance(folder, swappFolderModel) is False:
            raise sppasTypeError(folder, "swappFolderModel")

        self.__folder = folder

        # The percent of the progress at the end of each step of the removal of several tokens.
        self.__read_percent = 30
        self.__removed_percent = 60
        self.__written_percent = 90

    # -----------------------------------------------------------------------

    def add_token(self, token: str, pronunciations: list) -> tuple:
        """Add a token, with one or more pronunciations.

        A pronunciation which is empty, or which is given again, is not added,
        but one at least is.

        :param token: (str) The token to add
        :param pronunciations: (list of str) Its pronunciations
        :raises: swappRefusedAction: The dictionary already contains the token, or the token cannot be written or
            syllabified
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read or written
        :return: (tuple) The token, and its new pronunciation

        """
        # Everything the user gave is verified before the dictionary is read or changed.
        _spelling = swappModificationModel.__get_spelling(token)
        _sequences = list()
        for _pronunciation in pronunciations:
            _sequence = swappModificationModel.__get_sequence(_pronunciation)
            if len(_sequence) > 0 and _sequence not in _sequences:
                _sequences.append(_sequence)

        if len(_sequences) == 0:
            raise swappEmptyPronunciation()

        _dictionary = self.__folder.read_dictionary()
        if _spelling in _dictionary:
            raise swappKnownToken(_spelling)

        _syllables = self.__syllabify(_spelling, _sequences)
        for _sequence in _sequences:
            _dictionary.add_pron(_spelling, _sequence)

        self.__folder.write_change(_dictionary, _syllables)

        return swappModificationModel.__get_change(_spelling)

    # -----------------------------------------------------------------------

    def remove_token(self, token: str) -> tuple:
        """Remove a token, which goes into the history with its pronunciations.

        :param token: (str) The token to remove
        :raises: swappRefusedAction: The dictionary does not contain the token, or it is empty
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary or the history cannot be read or written
        :return: (tuple) The token, and its new pronunciation

        """
        _dictionary = self.__read_with(token)
        _history = self.__folder.read_history()

        # The pronunciations are added to the history before they are removed from the dictionary.
        _written = sppasDictPron.format_token(token)
        _variants = swappModificationModel.__get_variants(_dictionary, token)
        _history.put(_written, _variants)

        _syllables = self.__folder.read_syllables()
        _dictionary.remove(token)
        self.__folder.write_removal(_dictionary, _syllables, _history)

        return swappModificationModel.__get_change(_written)

    # -----------------------------------------------------------------------

    def remove_tokens(self, tokens: list, progress: swappProcessProgress) -> None:
        """Remove tokens, which go into the history with their pronunciations, in a long process.

        They are the ones the user confirmed, which a search found with the
        criteria. The history keeps the last ones when it can't hold them all.

        :param tokens: (list of str) The tokens to remove
        :param progress: (swappProcessProgress) The progress of the process
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary or the history cannot be read or written

        """
        _dictionary = self.__folder.read_dictionary()
        _history = self.__folder.read_history()
        progress.update(self.__read_percent)

        for _token in tokens:
            # The user may have removed it in another page since it was found.
            if _token in _dictionary:
                _variants = swappModificationModel.__get_variants(_dictionary, _token)
                _history.put(_token, _variants)
                _dictionary.remove(_token)

        progress.update(self.__removed_percent)

        _syllables = self.__folder.read_syllables()
        self.__folder.write_removal(_dictionary, _syllables, _history)
        progress.update(self.__written_percent)

    # -----------------------------------------------------------------------

    def add_pronunciation(self, token: str, pronunciation: str) -> tuple:
        """Add a pronunciation to a token.

        :param token: (str) The token
        :param pronunciation: (str) The pronunciation to add
        :raises: swappRefusedAction: The dictionary does not contain the token, the token already has the
            pronunciation, or this one cannot be written or syllabified
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read or written
        :return: (tuple) The token, and its new pronunciation

        """
        _dictionary = self.__read_with(token)
        _sequence = swappModificationModel.__get_new_sequence(_dictionary, token, pronunciation)
        _written = sppasDictPron.format_token(token)
        _syllables = self.__syllabify(_written, [_sequence])

        _dictionary.add_pron(token, _sequence)
        self.__folder.write_change(_dictionary, _syllables)

        return swappModificationModel.__get_change(_written, _sequence)

    # -----------------------------------------------------------------------

    def change_pronunciation(self, token: str, pronunciation: str, new: str) -> tuple:
        """Change a pronunciation of a token.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations
        :param new: (str) The new pronunciation
        :raises: swappRefusedAction: The dictionary does not contain the token, the token does not have the
            pronunciation or already has the new one, or this one cannot be written or syllabified
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read or written
        :return: (tuple) The token, and its new pronunciation

        """
        _dictionary = self.__read_with(token)
        swappModificationModel.__test_variant(_dictionary, token, pronunciation)

        _sequence = swappModificationModel.__get_new_sequence(_dictionary, token, new)
        _written = sppasDictPron.format_token(token)
        _syllables = self.__syllabify(_written, [_sequence])

        _dictionary.replace_pron(token, pronunciation, _sequence)
        self.__folder.write_change(_dictionary, _syllables)

        return swappModificationModel.__get_change(_written, _sequence)

    # -----------------------------------------------------------------------

    def remove_pronunciation(self, token: str, pronunciation: str) -> tuple:
        """Remove a pronunciation of a token.

        The token goes into the history, with its pronunciations as they were.
        It is removed from the dictionary when it loses its last one.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations
        :raises: swappRefusedAction: The dictionary does not contain the token, or the token does not have the
            pronunciation
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary or the history cannot be read or written
        :return: (tuple) The token, and its new pronunciation

        """
        _dictionary = self.__read_with(token)
        swappModificationModel.__test_variant(_dictionary, token, pronunciation)

        _history = self.__folder.read_history()

        # All the pronunciations are added to the history, and not only the removed one: the token is
        # restored as it was.
        _written = sppasDictPron.format_token(token)
        _variants = swappModificationModel.__get_variants(_dictionary, token)
        _history.put(_written, _variants)

        _syllables = self.__folder.read_syllables()
        _dictionary.remove_pron(token, pronunciation)
        self.__folder.write_removal(_dictionary, _syllables, _history)

        return swappModificationModel.__get_change(_written)

    # -----------------------------------------------------------------------

    def remove_pronunciations(self, criteria) -> None:
        """Remove the pronunciations that meet criteria.

        :param criteria: The criteria
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def get_conflict(self, rank: int) -> tuple | None:
        """Return what the dictionary would lose if a removed token was restored.

        There is a conflict when the token was added again since it was removed,
        with a pronunciation it did not have.

        :param rank: (int) The rank of the token in the history; the one of the oldest is 1
        :raises: swappRefusedAction: No removed token is at this rank
        :raises: sppasIOError: The dictionary or the history cannot be read
        :return: (tuple|None) The token, its removed pronunciations and the ones of the dictionary, None if nothing
            would be lost

        """
        # The history which was read is not written: the token is still in it.
        _history = self.__folder.read_history()
        _token, _removed = swappModificationModel.__take(_history, rank)
        _variants = self.__get_current_variants(_token)

        for _pronunciation in _variants:
            if _pronunciation not in _removed:
                return _token, _removed, _variants

        return None

    # -----------------------------------------------------------------------

    def restore(self, rank: int, restoration: swappRestoration | None = None) -> tuple:
        """Restore a removed token of the history.

        It comes back as it was before the removal. When there is a conflict,
        the user has to choose what is done:

            - to merge: the token of the dictionary is given the removed
              pronunciations it does not have;
            - to take the removed ones: they replace the ones of the
              dictionary, and the token goes into the history with these ones;
            - to keep the ones of the dictionary: the dictionary and the
              history stay as they are.

        :param rank: (int) The rank of the token in the history; the one of the oldest is 1
        :param restoration: (swappRestoration|None) What the user chose, None if nothing was asked
        :raises: sppasTypeError: What the user chose is not a swappRestoration
        :raises: swappRefusedAction: No removed token is at this rank, there is a conflict and no choice, or a
            pronunciation cannot be syllabified
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary or the history cannot be read or written
        :return: (tuple) The token, and its new pronunciation

        """
        # Nothing was asked: it is the same as a choice which is not made.
        if restoration is None:
            restoration = swappRestoration()

        if isinstance(restoration, swappRestoration) is False:
            raise sppasTypeError(restoration, "swappRestoration")

        _conflict = self.get_conflict(rank)
        if _conflict is not None and restoration.is_chosen() is False:
            raise swappNotPerformed()

        _history = self.__folder.read_history()
        _token, _removed = swappModificationModel.__take(_history, rank)
        if restoration.is_keep() is True:
            return swappModificationModel.__get_change(_token)

        _restored = list(_removed)
        _variants = self.__get_current_variants(_token)

        # The pronunciations of the dictionary stay, and are the first ones.
        if restoration.is_merge() is True:
            _restored = list(_variants)
            for _pronunciation in _removed:
                if _pronunciation not in _restored:
                    _restored.append(_pronunciation)

        # The pronunciations of the dictionary are replaced: they can be restored too.
        elif _conflict is not None:
            _history.put(_token, _variants)

        _syllables = self.__syllabify(_token, _restored)
        _dictionary = self.__folder.read_dictionary()
        if _token in _dictionary:
            _dictionary.remove(_token)

        for _pronunciation in _restored:
            _dictionary.add_pron(_token, _pronunciation)

        # The history changed too: the token is no longer in it.
        self.__folder.write_removal(_dictionary, _syllables, _history)

        return swappModificationModel.__get_change(_token)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __get_change(token: str, pronunciation: str = "") -> tuple:
        """Return what was changed in the dictionary, as the dictionary holds it.

        :param token: (str) The token which changed
        :param pronunciation: (str) The pronunciation which was added, or the new one, empty if none
        :return: (tuple) The token, and its new pronunciation

        """
        return token, pronunciation

    # -----------------------------------------------------------------------

    def __syllabify(self, token: str, pronunciations: list) -> swappSyllables:
        """Return the syllables of the dictionary, with the ones of pronunciations to add to it.

        Nothing is added when the dictionary is not syllabified.

        :param token: (str) The token, as the dictionary holds it
        :param pronunciations: (list of str) The pronunciations, as the dictionary holds them
        :raises: swappRefusedAction: SPPAS has no more the rules the dictionary was syllabified with
        :raises: sppasIOError: The syllables cannot be read
        :return: (swappSyllables)

        """
        _syllables = self.__folder.read_syllables()
        _language = _syllables.get_language()
        if len(_language) == 0:
            return _syllables

        try:
            _syllabifier = swappSyllabificationModel(_language)
        except sppasValueError:
            raise swappNoRules()

        for _pronunciation in pronunciations:
            _boundaries = _syllabifier.syllabify(_pronunciation)
            _syllables.add(token, _pronunciation, _boundaries)

        return _syllables

    # -----------------------------------------------------------------------

    @staticmethod
    def __take(history: swappHistory, rank: int) -> tuple:
        """Take a removed token out of a history.

        :param history: (swappHistory) The history, which is not written
        :param rank: (int) The rank of the token; the one of the oldest is 1
        :raises: swappRefusedAction: No removed token is at this rank
        :return: (tuple) The token, and its pronunciations before the removal

        """
        try:
            return history.take(rank)
        except IndexRangeException:
            raise swappNotInHistory()

    # -----------------------------------------------------------------------

    def __get_current_variants(self, token: str) -> list:
        """Return the pronunciations the dictionary has for a token, empty if it does not contain it.

        :param token: (str) The token
        :raises: sppasIOError: The dictionary cannot be read
        :return: (list of str)

        """
        _dictionary = self.__folder.read_dictionary()
        if token not in _dictionary:
            return list()

        return swappModificationModel.__get_variants(_dictionary, token)

    # -----------------------------------------------------------------------

    def __read_with(self, token: str) -> sppasDictPron:
        """Return the dictionary of the page, which contains a token.

        :param token: (str) The token
        :raises: swappRefusedAction: The given token is empty, or the dictionary does not contain it
        :return: (sppasDictPron)

        """
        # An empty token is distinguished from an unknown one: the message to the user is not the same.
        if len(sppasDictPron.format_token(token)) == 0:
            raise swappEmptyToken()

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
        _stats = sppasDictPronStats(dictionary)
        _variants = list()
        for _token, _pronunciation in _stats.get_pronunciations(token):
            _variants.append(_pronunciation)

        return _variants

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
            raise swappEmptyToken()

        # In the file of a dictionary, they end the token, or start the number of a variant.
        for _character in ("(", "[", "]"):
            if _character in _spelling:
                raise swappWrongToken(_character)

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
                raise swappWrongPronunciation(_separator)

        # The two ways to separate the phonemes are accepted, even mixed. The empty ones are removed by
        # the split.
        _phonemes = pronunciation.replace(separators.phonemes, " ").split()

        return separators.phonemes.join(_phonemes)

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
        _sequence = swappModificationModel.__get_sequence(pronunciation)
        if len(_sequence) == 0:
            raise swappEmptyPronunciation()

        if dictionary.is_pron_of(token, _sequence) is True:
            raise swappKnownPronunciation(sppasDictPron.format_token(token), _sequence)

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
        # The page sends an empty pronunciation when the user chose none.
        if len(pronunciation) == 0:
            raise swappEmptyPronunciation()

        if dictionary.is_pron_of(token, pronunciation) is False:
            raise swappUnknownPronunciation(sppasDictPron.format_token(token), pronunciation)
