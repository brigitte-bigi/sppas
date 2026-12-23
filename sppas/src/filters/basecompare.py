# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.filters.basecompare.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Base class for any comparator system.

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
import re

from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError


class sppasBaseComparator:
    """Base class for any comparator system.

    Serve as a foundational class for creating comparator systems. It manages
    a collection of comparison methods and provides functionality to retrieve
    and apply these methods to items.

    :example:
    >>> comparator = sppasBaseComparator()
    >>> comparator._methods['exact'] = lambda x, y: x == y
    >>> comparator._methods['iexact'] = lambda x, y: x.lower() == y.lower()
    >>> # Retrieve a method
    >>> exact_method = comparator.get('exact')
    >>> print(exact_method('abc', 'abc'))
    True
    >>> # Get all method names
    >>> print(comparator.get_function_names())
    ['exact', 'iexact']
    >>> # Match item using methods
    >>> functions = [(comparator.get('exact'), 'abc', False)]
    >>> print(sppasBaseComparator.match('abc', functions))
    True

    """

    def __init__(self):
        """Create a sppasBaseComparator instance.

        """
        # A dictionary that stores comparison methods, where the key is the
        # method name and the value is the method itself.
        self._methods = dict()

    # -----------------------------------------------------------------------

    def get(self, name: str):
        """Return the function of the given name.

        :param name: (str) The name of a method of this class

        """
        if name in self._methods:
            return self._methods[name]
        raise sppasValueError("function name", name)

    # -----------------------------------------------------------------------

    def get_function_names(self) -> list:
        """Return the list of comparison method names.

        """
        return list(self._methods.keys())

    # -----------------------------------------------------------------------

    @staticmethod
    def match(item, functions: list, logic_bool: str = "and") -> bool:
        """Return True if the given item matches all or any of the functions.

        The functions parameter is a list of tuples to match against:
            - function: a function in python which takes 2 arguments: (item, value)
            - value: the expected value for the item
            - logical_not: boolean

        :param item: (any) Item to find a match
        :param functions: (list[tuples]) List of tuples(function, value, logical_not)
        :param logic_bool: (str) Apply a logical "and" or a logical "or" between the functions.
        :return: (bool)
        :raises: sppasTypeError: Invalid functions parameter
        :raises: sppasValueError: Invalid logic bool value

        :Example:
        >>> # Search if a string is exactly matching "toto":
        >>> sc = sppasStringComparator()
        >>> sc.match("toto", [(sc.exact, "toto", False)])
        True
        >>> sc.match("TOTO", [(sc.exact, "toto", False)])
        False
        >>> sc.match("TOTO", [(sc.iexact, "toto", False)])
        True
        >>> # Search if a string is starting with "p" or starting with "t":
        >>> sc.match("my_string", [(sc.startswith, "p", False), (sc.startswith, "t", False)], logic_bool="or")
        False
        >>> # Search if a date is exactly (2024, 3, 4):
        >>> dc = sppasDatetimeComparator()
        >>> day = datetime.date(2024, 3, 4)
        >>> dc.match(day, [(dc.equal, datetime.date(2024, 3, 4), False)])
        True
        >>> # Search if a date is between two other ones:
        >>> after = (dc.gt, datetime.date(2022, 1, 1), False)
        >>> before = (dc.lt, datetime.date(2024, 12, 31), False)
        >>> dc.match(day, [after, before], logic_bool="and")
        True

        """
        if isinstance(functions, (list, tuple)) is False:
            raise sppasTypeError(functions, "list, tuple")
        for f in functions:
            if len(f) != 3:
                raise sppasTypeError(f, "(function, value, logical_not)")

        matches = list()
        for func, value, logical_not in functions:
            if logical_not is True:
                matches.append(not func(item, value))
            else:
                matches.append(func(item, value))

        if logic_bool == "and":
            return all(matches)
        if logic_bool == "or":
            return any(matches)
        raise sppasValueError("logic_bool", logic_bool)

    # -----------------------------------------------------------------------

    @staticmethod
    def _fix_number(x):
        """Return the number represented by the given parameter.

        :param x: (int|float|str) A number
        :raises: sppasTypeError: x does not represent a number
        :return: (int|float)

        """
        if isinstance(x, int) is True:
            return x
        try:
            return float(x)
        except (TypeError, ValueError):
            raise sppasTypeError(x, "int/float")

    # -----------------------------------------------------------------------

    @staticmethod
    def _fix_regexp(pattern: str) -> re.Pattern:
        """Return the regular expression represented by the given pattern.

        :param pattern: (str) A regular expression
        :raises: sppasValueError: the pattern is not a valid regular expression
        :return: (re.Pattern)

        """
        try:
            return re.compile(pattern)
        except re.error:
            raise sppasValueError("regexp", pattern)
