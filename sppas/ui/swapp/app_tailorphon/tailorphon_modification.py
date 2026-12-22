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

from sppas.core.coreutils import IndexRangeException

# ---------------------------------------------------------------------------

# The number of removed tokens the history keeps.
HISTORY_SIZE = 500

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

    What is removed goes into the history, and comes back from it.

    """

    def add_token(self, token, pronunciations) -> None:
        """Add a token, with one or more pronunciations.

        :param token: The token to add
        :param pronunciations: Its pronunciations
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def remove_token(self, token) -> None:
        """Remove a token.

        :param token: The token to remove
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def remove_tokens(self, criteria) -> None:
        """Remove the tokens that meet criteria.

        :param criteria: The criteria
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def add_pronunciation(self, token, pronunciation) -> None:
        """Add a pronunciation to a token.

        :param token: The token
        :param pronunciation: The pronunciation to add
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def change_pronunciation(self, token, pronunciation, new) -> None:
        """Change a pronunciation of a token.

        :param token: The token
        :param pronunciation: One of its pronunciations
        :param new: The new pronunciation
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def remove_pronunciation(self, token, pronunciation) -> None:
        """Remove a pronunciation of a token.

        :param token: The token
        :param pronunciation: One of its pronunciations
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def remove_pronunciations(self, criteria) -> None:
        """Remove the pronunciations that meet criteria.

        :param criteria: The criteria
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def restore(self, token) -> None:
        """Restore a token, among the removed tokens of the history.

        :param token: The token to restore
        :raises: NotImplementedError

        """
        raise NotImplementedError
