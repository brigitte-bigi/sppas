"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_removed.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A removed token of the Tailorphon application.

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

class swappRemovedToken:
    """A token, with its pronunciations as they were before the removal."""

    def __init__(self, token: str, pronunciations: list):
        """Create a removed token.

        :param token: (str) The token
        :param pronunciations: (list of str) Its pronunciations before the removal

        """
        self.__token = token
        self.__pronunciations = list(pronunciations)

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token (str)."""
        return self.__token

    # -----------------------------------------------------------------------

    def get_pronunciations(self) -> list:
        """Return the pronunciations before the removal (list of str)."""
        return list(self.__pronunciations)
