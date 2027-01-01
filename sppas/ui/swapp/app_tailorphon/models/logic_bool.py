"""
:filename: sppas.ui.swapp.app_tailorphon.models.logic_bool.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The way the criteria are combined.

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

from .choice import swappChoice

# ---------------------------------------------------------------------------

class swappLogicBool(swappChoice):
    """The way the criteria of a search are combined.

    All of them have to be met, or one of them is enough. The values are the ones the
    filters of SPPAS expect.

    :example:
    >>> logic_bool = swappLogicBool("or")
    >>> logic_bool.is_or()
    True

    """

    def __init__(self, chosen: str = ""):
        """Create the choice.

        :param chosen: (str) The way the criteria are combined, empty if nothing is chosen
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is not one of the values

        """
        self.__and = "and"
        self.__or = "or"

        _values = (self.__and, self.__or)
        super(swappLogicBool, self).__init__(_values, chosen)

    # -----------------------------------------------------------------------

    def choose_default(self) -> None:
        """Choose that all the criteria have to be met."""
        self.choose(self.__and)

    # -----------------------------------------------------------------------

    def choose_or(self) -> None:
        """Choose that one of the criteria is enough."""
        self.choose(self.__or)

    # -----------------------------------------------------------------------

    def is_or(self) -> bool:
        """Return True if one of the criteria is enough (bool)."""
        return self.get_chosen() == self.__or
