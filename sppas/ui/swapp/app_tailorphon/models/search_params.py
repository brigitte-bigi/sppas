"""
:filename: sppas.ui.swapp.app_tailorphon.models.search_params.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the user gives to a search.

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

# ---------------------------------------------------------------------------

class swappSearchParams:
    """What the user gives to a search: nothing.

    It is the base class of what the searches are given. Each class which derives from it
    has what one kind of search requires, and writes it as strings for a page or a file.

    What a page sends is not reliable: what can't be read is left empty, and the search
    is then refused.

    """

    def serialize(self) -> dict:
        """Return what the user gave, as strings (dict)."""
        return dict()

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in with what a page or a file has.

        :param data: (dict) As serialize() returns it, whatever else it has

        """
        pass
