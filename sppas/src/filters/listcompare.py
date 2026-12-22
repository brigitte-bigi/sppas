# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.filters.listcompare.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Compare the number of elements of a list with a number.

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

from sppas.core.coreutils import sppasTypeError
from sppas.src.utils.datatype import sppasType

from .basecompare import sppasBaseComparator

# ---------------------------------------------------------------------------


class sppasListComparator(sppasBaseComparator):
    """Comparison methods for the number of elements of a list.

    """

    def __init__(self):
        """Create a sppasListComparator instance."""
        super(sppasListComparator, self).__init__()

        # Compare the len
        self._methods['leq'] = sppasListComparator.leq
        self._methods['lne'] = sppasListComparator.lne
        self._methods['lgt'] = sppasListComparator.lgt
        self._methods['llt'] = sppasListComparator.llt
        self._methods['lle'] = sppasListComparator.lle
        self._methods['lge'] = sppasListComparator.lge

    # -----------------------------------------------------------------------

    @staticmethod
    def leq(elements, x):
        """Return True if number of elements in the list is equal to x.

        :param elements: (list)
        :param x: (int)
        :raises: sppasTypeError: Invalid type of elements or x
        :return: (bool)

        """
        if isinstance(elements, (list, tuple)) is False:
            raise sppasTypeError(elements, "list")
        if sppasType().is_number(x) is False:
            raise sppasTypeError(x, "int/float")

        x = int(x)
        return len(elements) == x

    # -----------------------------------------------------------------------

    @staticmethod
    def lne(elements, x):
        """Return True if number of elements in the list is not equal to x.

        :param elements: (list)
        :param x: (int)
        :raises: sppasTypeError: Invalid type of elements or x
        :return: (bool)

        """
        if isinstance(elements, (list, tuple)) is False:
            raise sppasTypeError(elements, "list")
        if sppasType().is_number(x) is False:
            raise sppasTypeError(x, "int/float")

        x = int(x)
        return len(elements) != x

    # -----------------------------------------------------------------------

    @staticmethod
    def lgt(elements, x):
        """Return True if number of elements in the list is greater than x.

        :param elements: (list)
        :param x: (int)
        :raises: sppasTypeError: Invalid type of elements or x
        :return: (bool)

        """
        if isinstance(elements, (list, tuple)) is False:
            raise sppasTypeError(elements, "list")
        if sppasType().is_number(x) is False:
            raise sppasTypeError(x, "int/float")

        x = int(x)
        return len(elements) > x

    # -----------------------------------------------------------------------

    @staticmethod
    def llt(elements, x):
        """Return True if number of elements in the list is lower than x.

        :param elements: (list)
        :param x: (int)
        :raises: sppasTypeError: Invalid type of elements or x
        :return: (bool)

        """
        if isinstance(elements, (list, tuple)) is False:
            raise sppasTypeError(elements, "list")
        if sppasType().is_number(x) is False:
            raise sppasTypeError(x, "int/float")

        x = int(x)
        return len(elements) < x

    # -----------------------------------------------------------------------

    @staticmethod
    def lge(elements, x):
        """Return True if number of elements in the list is greater or equal than x.

        :param elements: (list)
        :param x: (int)
        :raises: sppasTypeError: Invalid type of elements or x
        :return: (bool)

        """
        if isinstance(elements, (list, tuple)) is False:
            raise sppasTypeError(elements, "list")
        if sppasType().is_number(x) is False:
            raise sppasTypeError(x, "int/float")

        x = int(x)
        return len(elements) >= x

    # -----------------------------------------------------------------------

    @staticmethod
    def lle(elements, x):
        """Return True if number of elements in the list is lower or equal than x.

        :param elements: (list)
        :param x: (int)
        :raises: sppasTypeError: Invalid type of elements or x
        :return: (bool)

        """
        if isinstance(elements, (list, tuple)) is False:
            raise sppasTypeError(elements, "list")
        if sppasType().is_number(x) is False:
            raise sppasTypeError(x, "int/float")

        x = int(x)
        return len(elements) <= x
