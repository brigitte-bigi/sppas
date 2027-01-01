"""
:filename: sppas.ui.swapp.app_tailorphon.models.history.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The history of the removals of the Tailorphon application.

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

from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import IndexRangeException

# ---------------------------------------------------------------------------


class swappHistory:
    """The tokens and the pronunciations the user removed, to be able to restore them.

    Each time something is removed, the token is added with all the pronunciations
    it had just before, even if only one of them is removed. To restore it is then
    to give it these pronunciations back.

    A removed token is identified by its rank, and not by its spelling: the same
    token can be removed, restored and removed again. The rank of the oldest one
    is 1. The number of tokens which are kept is limited: the oldest one is then
    forgotten.

    :example:
    >>> history = swappHistory()
    >>> history.put("petit", ["p-@-t-i", "p-t-i"])
    >>> history.put("tapis", ["t-a-p-i"])
    >>> history.take(1)
    ("petit", ["p-@-t-i", "p-t-i"])
    >>> history.get_removed()
    [("tapis", ["t-a-p-i"])]

    """

    def __init__(self):
        """Create a history with no removed token in it."""
        self.__removed = list()

        # The history is written at each removal: its length is limited.
        self.__history_size = 500

    # -----------------------------------------------------------------------

    def put(self, token: str, pronunciations: list) -> None:
        """Add a removed token, with its pronunciations before the removal.

        The oldest removed token is forgotten when the history is full.

        :param token: (str) The removed token
        :param pronunciations: (list of str) Its pronunciations, as they were before the removal
        :raises: sppasTypeError: The token is not a string, or the pronunciations are not a list

        """
        if isinstance(token, str) is False:
            raise sppasTypeError(token, "str")

        if isinstance(pronunciations, list) is False:
            raise sppasTypeError(pronunciations, "list")

        # The list is copied: the pronunciations have to stay as they were, whatever is done afterward
        # with the given list.
        self.__removed.append((token, list(pronunciations)))

        if len(self.__removed) > self.__history_size:
            self.__removed.pop(0)

    # -----------------------------------------------------------------------

    def take(self, rank: int) -> tuple:
        """Give a removed token back, and take it out of the history.

        It is named by its rank, since the same token can be there twice. The
        rank of the oldest one is 1.

        :param rank: (int) The rank of the removed token to give back
        :raises: IndexRangeException: No removed token is at this rank
        :return: (tuple) The token, and its pronunciations before the removal

        """
        if rank < 1 or rank > len(self.__removed):
            raise IndexRangeException(rank, 1, len(self.__removed))

        # The ranks start at 1 for the user, and the indexes at 0.
        return self.__removed.pop(rank - 1)

    # -----------------------------------------------------------------------

    def get_removed(self) -> list:
        """Return the removed tokens, in their rank, with their pronunciations (list of tuple)."""
        return list(self.__removed)

    # -----------------------------------------------------------------------

    def serialize(self) -> list:
        """Return the history, as a file holds it (list)."""
        return [[_token, _pronunciations] for _token, _pronunciations in self.__removed]

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(data: list) -> swappHistory:
        """Return the history a file holds.

        :param data: (list) As serialize() returns it
        :raises: ValueError: An entry is not a token and its pronunciations
        :return: (swappHistory)

        """
        _history = swappHistory()
        for _token, _pronunciations in data:
            _history.put(_token, _pronunciations)

        return _history

    # -----------------------------------------------------------------------

    def __len__(self) -> int:
        """Return the number of removed tokens."""
        return len(self.__removed)
