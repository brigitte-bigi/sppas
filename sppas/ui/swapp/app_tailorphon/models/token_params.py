"""
:filename: sppas.ui.swapp.app_tailorphon.models.token_params.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The token a search is given.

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

from .search_params import swappSearchParams

# ---------------------------------------------------------------------------

class swappTokenParams(swappSearchParams):
    """The token the user gives to a search.

    :example:
    >>> params = swappTokenParams()
    >>> params.token = "petit"
    >>> params.serialize()
    {"token": "petit"}

    """

    def __init__(self):
        """Create it with an empty token."""
        self.__token_name = "token"
        self.__token = ""

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token, as the user wrote it (str)."""
        return self.__token

    # -----------------------------------------------------------------------

    def set_token(self, token: str) -> None:
        """Set the token.

        :param token: (str) The token, as the user wrote it
        :raises: sppasTypeError: It is not a string

        """
        if isinstance(token, str) is False:
            raise sppasTypeError(token, "str")

        self.__token = token

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Override. Return the token (dict)."""
        return {self.__token_name: self.__token}

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Override. Fill in the token.

        :param data: (dict) As serialize() returns it, whatever else it has

        """
        self.set_token(data.get(self.__token_name, ""))

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    token = property(get_token, set_token)
