"""
:filename: sppas.ui.swapp.app_tailorphon.records.changed_token.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A token which was changed, with its rows.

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

# ---------------------------------------------------------------------------


class swappChangedToken:
    """A token which was changed, with its rows.

    The page replaces the rows of this token only. It needs the token they come after, to
    place the ones of a new token. A token which was removed has no row.

    """

    def __init__(self, token: str, after: str, rows: list):
        """Create the object.

        :param token: (str) The token
        :param after: (str) The token its rows come after, empty if they are the first ones
        :param rows: (list) Its rows, one string per column each, empty if the token was removed
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(token, str) is False:
            raise sppasTypeError(token, "str")

        if isinstance(after, str) is False:
            raise sppasTypeError(after, "str")

        if isinstance(rows, list) is False:
            raise sppasTypeError(rows, "list")

        self.__token = token
        self.__after = after
        self.__rows = rows

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token (str)."""
        return self.__token

    # -----------------------------------------------------------------------

    def get_after(self) -> str:
        """Return the token its rows come after, empty if they are the first ones (str)."""
        return self.__after

    # -----------------------------------------------------------------------

    def get_rows(self) -> list:
        """Return the rows of the token, empty if it was removed (list)."""
        return self.__rows
