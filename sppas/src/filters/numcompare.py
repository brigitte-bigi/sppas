# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.filters.numcompare.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Comparator system for numbers of type 'int' or 'float'.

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

from __future__ import annotations

from sppas.core.coreutils import sppasTypeError

from .basecompare import sppasBaseComparator

# ---------------------------------------------------------------------------


class sppasNumericComparator(sppasBaseComparator):
    """Comparison methods for 'int' or 'float' objects.

    Extend the sppasBaseComparator class to provide comparison methods specifically
    for numeric types (int and float). It includes methods to check equality,
    less than, less than or equal to, greater than, and greater than or equal
    to between two numeric values.
    The class ensures type consistency and raises appropriate errors for type
    mismatches.

    :Example:
    >>> tc = sppasNumericComparator()
    >>> tc.equal(4, 2*2)
    True
    >>> tc.get('ge')(8, 2*2*2)
    True

    """

    TYPES = (int, float)

    def __init__(self):
        """Create a sppasNumericComparator instance.

        """
        super().__init__()

        # The methods and their corresponding functions
        self._methods['equal'] = sppasNumericComparator.equal
        self._methods['le'] = sppasNumericComparator.le
        self._methods['lt'] = sppasNumericComparator.lt
        self._methods['ge'] = sppasNumericComparator.ge
        self._methods['gt'] = sppasNumericComparator.gt

    # -----------------------------------------------------------------------

    @staticmethod
    def _check_numeric(entry: int | float) -> None:
        """Raise sppasTypeError if not an int or float object.

        :param entry: (int|float) A number to be checked
        :raises: sppasTypeError: entry is not of the expected type

        """
        if isinstance(entry, sppasNumericComparator.TYPES) is False:
            raise sppasTypeError(type(entry), "int, float")

    # -----------------------------------------------------------------------

    @staticmethod
    def equal(a: int | float, b: int | float) -> bool:
        """Test if two numbers are equal to each other.

        :param a: (int|float) number to compare.
        :param b: (int|float) number to be compared with.
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasTypeError: Inconsistent types
        :return: (bool)

        """
        sppasNumericComparator._check_numeric(a)
        sppasNumericComparator._check_numeric(b)
        if type(a) is type(b):
            return a == b
        else:
            raise sppasTypeError(type(b), str(type(a)))

    # -----------------------------------------------------------------------

    @staticmethod
    def lt(a: int | float, b: int | float) -> bool:
        """Test if the first number is lower than the second number.

        :param a: (int|float) number to compare.
        :param b: (int|float) number to be compared with.
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasTypeError: Inconsistent types
        :return: (bool)

        """
        sppasNumericComparator._check_numeric(a)
        sppasNumericComparator._check_numeric(b)
        if type(a) is type(b):
            return a < b
        else:
            raise sppasTypeError(type(b), str(type(a)))

    # -----------------------------------------------------------------------

    @staticmethod
    def le(a: int | float, b: int | float) -> bool:
        """Test if the first number is lower than or equal to the second number.

        :param a: (int|float) number to compare.
        :param b: (int|float) number to be compared with.
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasTypeError: Inconsistent types
        :return: (bool)

        """
        sppasNumericComparator._check_numeric(a)
        sppasNumericComparator._check_numeric(b)
        if type(a) is type(b):
            return a <= b
        else:
            raise sppasTypeError(type(b), str(type(a)))

    # -----------------------------------------------------------------------

    @staticmethod
    def gt(a: int | float, b: int | float) -> bool:
        """Test if the first number is greater than the second number.

        :param a: (int|float) number to compare.
        :param b: (int|float) number to be compared with.
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasTypeError: Inconsistent types
        :return: (bool)

        """
        sppasNumericComparator._check_numeric(a)
        sppasNumericComparator._check_numeric(b)
        if type(a) is type(b):
            return a > b
        else:
            raise sppasTypeError(type(b), str(type(a)))

    # -----------------------------------------------------------------------

    @staticmethod
    def ge(a: int | float, b: int | float) -> bool:
        """Test if the first number is greater than or equal to the second number.

        :param a: (int|float) number to compare.
        :param b: (int|float) number to be compared with.
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasTypeError: Inconsistent types
        :return: (bool)

        """
        sppasNumericComparator._check_numeric(a)
        sppasNumericComparator._check_numeric(b)
        if type(a) is type(b):
            return a >= b
        else:
            raise sppasTypeError(type(b), str(type(a)))
