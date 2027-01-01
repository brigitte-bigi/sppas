"""
:filename: sppas.ui.swapp.app_tailorphon.records.conflict.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A token to restore, which the dictionary has with other pronunciations.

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


class swappConflict:
    """A token to restore, which the dictionary has with other pronunciations.

    """

    def __init__(self, token: str, removed: list, variants: list):
        """Create the object.

        :param token: (str) The token
        :param removed: (list) Its removed pronunciations
        :param variants: (list) The ones of the dictionary
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(token, str) is False:
            raise sppasTypeError(token, "str")

        if isinstance(removed, list) is False:
            raise sppasTypeError(removed, "list")

        if isinstance(variants, list) is False:
            raise sppasTypeError(variants, "list")

        self.__token = token
        self.__removed = removed
        self.__variants = variants

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token (str)."""
        return self.__token

    # -----------------------------------------------------------------------

    def get_removed(self) -> list:
        """Return the removed pronunciations of the token (list)."""
        return self.__removed

    # -----------------------------------------------------------------------

    def get_variants(self) -> list:
        """Return the pronunciations the dictionary has (list)."""
        return self.__variants
