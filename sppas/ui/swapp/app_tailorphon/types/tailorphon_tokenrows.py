"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_tokenrows.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The rows of a token of the Tailorphon application.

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

class swappTokenRows:
    """The rows of a token in the table of the dictionary, and their place."""

    def __init__(self, token: str, after: str = "", rows: tuple = ()):
        """Create the rows of a token.

        :param token: (str) The token
        :param after: (str) The token its rows come after, empty if they are the first ones
        :param rows: (tuple of tuple) One string per column each, empty if the token was removed

        """
        self.__token = token
        self.__after = after
        self.__rows = tuple(rows)

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token (str)."""
        return self.__token

    # -----------------------------------------------------------------------

    def get_after(self) -> str:
        """Return the token the rows come after, empty if they are the first ones (str)."""
        return self.__after

    # -----------------------------------------------------------------------

    def get_rows(self) -> tuple:
        """Return the rows, one string per column each (tuple of tuple)."""
        return self.__rows
