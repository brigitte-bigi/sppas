"""
:filename: sppas.ui.swapp.app_tailorphon.models.ngram_params.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The n-grams a search is given.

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

from .ngram_unit import swappNgramUnit
from .search_params import swappSearchParams

# ---------------------------------------------------------------------------

class swappNgramParams(swappSearchParams):
    """The n-grams the user wants the distribution of: n, and their unit.

    :example:
    >>> params = swappNgramParams()
    >>> params.n = 2
    >>> params.unit = swappNgramUnit("phonemes")
    >>> params.serialize()
    {"n": "2", "unit": "phonemes"}

    """

    def __init__(self):
        """Create it without any n nor unit."""
        self.__n_name = "n"
        self.__unit_name = "unit"

        # It is refused when the search is tested, like anything but a positive integer.
        self.__n = 0
        self.__unit = swappNgramUnit()

    # -----------------------------------------------------------------------

    def get_n(self) -> int:
        """Return the n of the n-grams, 0 if the user gave no number (int)."""
        return self.__n

    # -----------------------------------------------------------------------

    def set_n(self, n: int) -> None:
        """Set the n of the n-grams.

        :param n: (int) The number of units of each n-gram
        :raises: sppasTypeError: It is not an integer

        """
        # A boolean is an integer for Python.
        if isinstance(n, int) is False or isinstance(n, bool) is True:
            raise sppasTypeError(n, "int")

        self.__n = n

    # -----------------------------------------------------------------------

    def get_unit(self) -> swappNgramUnit:
        """Return the unit of the n-grams (swappNgramUnit)."""
        return self.__unit

    # -----------------------------------------------------------------------

    def set_unit(self, unit: swappNgramUnit) -> None:
        """Set the unit of the n-grams.

        :param unit: (swappNgramUnit) The unit
        :raises: sppasTypeError: It is of a wrong type

        """
        if isinstance(unit, swappNgramUnit) is False:
            raise sppasTypeError(unit, "swappNgramUnit")

        self.__unit = unit

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Override. Return n and the unit (dict)."""
        return {self.__n_name: str(self.__n), self.__unit_name: self.__unit.chosen}

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Override. Fill in n and the unit.

        :param data: (dict) As serialize() returns it, whatever else it has

        """
        self.__n = 0
        _n = data.get(self.__n_name, "")

        if _n.isdecimal() is True:
            self.__n = int(_n)

        self.__unit.parse(data.get(self.__unit_name, ""))

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    n = property(get_n, set_n)
    unit = property(get_unit, set_unit)
