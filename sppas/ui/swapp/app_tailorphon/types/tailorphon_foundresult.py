"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_foundresult.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the page of the Tailorphon application shows of a result.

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

from .tailorphon_result import swappResult

# ---------------------------------------------------------------------------


class swappFoundResult:
    """A result, with the search which found it, and whether it can be saved."""

    def __init__(self, search, result: swappResult, accepted: bool, local: bool):
        """Create what is shown of a result.

        :param search: (swappBaseSearch) The search
        :param result: (swappResult) What it found
        :param accepted: (bool) False when the file which would have it is too large to be saved
        :param local: (bool) True if the user gives the path of the file, and not only its name

        """
        self.__search = search
        self.__result = result
        self.__accepted = accepted
        self.__local = local

    # -----------------------------------------------------------------------

    def get_search(self):
        """Return the search which found the result (swappBaseSearch)."""
        return self.__search

    # -----------------------------------------------------------------------

    def get_result(self) -> swappResult:
        """Return what was found (swappResult)."""
        return self.__result

    # -----------------------------------------------------------------------

    def is_accepted(self) -> bool:
        """Return False when the file would be too large to be saved (bool)."""
        return self.__accepted

    # -----------------------------------------------------------------------

    def is_local(self) -> bool:
        """Return True if the user gives the path of the file, and not only its name (bool)."""
        return self.__local
