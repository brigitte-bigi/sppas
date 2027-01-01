"""
:filename: sppas.ui.swapp.app_tailorphon.models.criteria_params.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The criteria a search is given.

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

from .criteria import swappCriteria
from .logic_bool import swappLogicBool
from .search_params import swappSearchParams

# ---------------------------------------------------------------------------

class swappCriteriaParams(swappSearchParams):
    """The criteria the user gives to a search."""

    def __init__(self):
        """Create it without any criterion."""
        self.__criteria = swappCriteria(swappLogicBool())

    # -----------------------------------------------------------------------

    def get_criteria(self) -> swappCriteria:
        """Return the criteria (swappCriteria)."""
        return self.__criteria

    # -----------------------------------------------------------------------

    def set_criteria(self, criteria: swappCriteria) -> None:
        """Set the criteria.

        :param criteria: (swappCriteria) The criteria
        :raises: sppasTypeError: They are of a wrong type

        """
        if isinstance(criteria, swappCriteria) is False:
            raise sppasTypeError(criteria, "swappCriteria")

        self.__criteria = criteria

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Override. Return the criteria (dict)."""
        return self.__criteria.serialize()

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Override. Fill in the criteria.

        :param data: (dict) As serialize() returns it, whatever else it has

        """
        self.__criteria = swappCriteria.parse(data)

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    criteria = property(get_criteria, set_criteria)
