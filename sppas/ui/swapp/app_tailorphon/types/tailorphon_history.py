"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_history.py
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

from .tailorphon_removed import swappRemovedToken

# ---------------------------------------------------------------------------


class swappHistory:
    """What the folder of the session holds of the removals.

    Each removed token is kept in its rank, with its pronunciations as they
    were before the removal, so that the user can restore it. The history
    keeps no more removed tokens than its size.

    """

    SIZE = 500

    def __init__(self):
        """Create a history with no removed token in it."""
        self.__removed = list()

    # -----------------------------------------------------------------------

    def put(self, token: str, pronunciations: list) -> None:
        """Add a removed token, with its pronunciations before the removal.

        The oldest removed token is forgotten when the history is full.

        :param token: (str) The removed token
        :param pronunciations: (list of str) Its pronunciations, as they were before the removal

        """
        self.__removed.append(swappRemovedToken(token, pronunciations))
        if len(self.__removed) > swappHistory.SIZE:
            self.__removed.pop(0)

    # -----------------------------------------------------------------------

    def take(self, rank: int) -> swappRemovedToken:
        """Give a removed token back, and take it out of the history.

        It is named by its rank, since the same token can be there twice. The
        rank of the oldest one is 1.

        :param rank: (int) The rank of the removed token to give back
        :raises: IndexRangeException: No removed token is at this rank
        :return: (swappRemovedToken)

        """
        if rank < 1 or rank > len(self.__removed):
            raise IndexRangeException(rank, 1, len(self.__removed))

        return self.__removed.pop(rank - 1)

    # -----------------------------------------------------------------------

    def get_removed(self) -> list:
        """Return the removed tokens, in their rank (list of swappRemovedToken)."""
        return list(self.__removed)

    # -----------------------------------------------------------------------

    def serialize(self) -> list:
        """Return the history, as a file holds it (list)."""
        return [[_removed.get_token(), _removed.get_pronunciations()] for _removed in self.__removed]

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(data: list) -> swappHistory:
        """Return the history a file holds.

        :param data: (list) As serialize() returns it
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
