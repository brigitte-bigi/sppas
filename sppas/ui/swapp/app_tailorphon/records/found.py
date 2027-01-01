"""
:filename: sppas.ui.swapp.app_tailorphon.records.found.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What a search found.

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

from ..models.search import swappSearch

from .result_form import swappResultForm

# ---------------------------------------------------------------------------


class swappFound:
    """What a search found, and what the user can do with it.

    A search which found too many things only counts them: there is then no row. The
    result can be saved in a file, or become a dictionary if it has pronunciations.

    """

    def __init__(self, search: swappSearch, rows: list, nb_rows: int, is_counted: bool):
        """Create the object.

        :param search: (swappSearch) The search, with what it was given
        :param rows: (list) What it found, one string per column each
        :param nb_rows: (int) How many there are
        :param is_counted: (bool) They were only counted
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(search, swappSearch) is False:
            raise sppasTypeError(search, "swappSearch")

        if isinstance(rows, list) is False:
            raise sppasTypeError(rows, "list")

        if isinstance(nb_rows, int) is False:
            raise sppasTypeError(nb_rows, "int")

        if isinstance(is_counted, bool) is False:
            raise sppasTypeError(is_counted, "bool")

        self.__search = search
        self.__rows = rows
        self.__nb_rows = nb_rows
        self.__is_counted = is_counted

        self.__form = swappResultForm()
        self.__accepted = True
        self.__has_pronunciations = False

    # -----------------------------------------------------------------------

    def get_search(self) -> swappSearch:
        """Return the search, with what it was given (swappSearch)."""
        return self.__search

    # -----------------------------------------------------------------------

    def get_rows(self) -> list:
        """Return what it found, empty if nothing was found or if it was only counted (list)."""
        return self.__rows

    # -----------------------------------------------------------------------

    def get_nb_rows(self) -> int:
        """Return how many rows were found (int)."""
        return self.__nb_rows

    # -----------------------------------------------------------------------

    def is_counted(self) -> bool:
        """Return True if the rows were only counted (bool)."""
        return self.__is_counted

    # -----------------------------------------------------------------------

    def get_form(self) -> swappResultForm:
        """Return the fields to save the result, or to create a dictionary with it (swappResultForm)."""
        return self.__form

    # -----------------------------------------------------------------------

    def is_accepted(self) -> bool:
        """Return True if the file of the result is not too large (bool)."""
        return self.__accepted

    # -----------------------------------------------------------------------

    def set_accepted(self, accepted: bool) -> None:
        """Set whether the file of the result is not too large.

        :param accepted: (bool) True if so
        :raises: sppasTypeError: It is not a boolean

        """
        if isinstance(accepted, bool) is False:
            raise sppasTypeError(accepted, "bool")

        self.__accepted = accepted

    # -----------------------------------------------------------------------

    def has_pronunciations(self) -> bool:
        """Return True if the result is made of tokens with their pronunciations (bool)."""
        return self.__has_pronunciations

    # -----------------------------------------------------------------------

    def set_has_pronunciations(self, has_pronunciations: bool) -> None:
        """Set whether the result is made of tokens with their pronunciations.

        :param has_pronunciations: (bool) True if so
        :raises: sppasTypeError: It is not a boolean

        """
        if isinstance(has_pronunciations, bool) is False:
            raise sppasTypeError(has_pronunciations, "bool")

        self.__has_pronunciations = has_pronunciations
