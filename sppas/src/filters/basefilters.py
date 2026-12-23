# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.filters.basefilters.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Base class for any filter system.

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

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError

from .basecompare import sppasBaseComparator

# ---------------------------------------------------------------------------


class sppasBaseFilters:
    """Base class for any filter system.

    Provides a foundational framework for filtering objects using various
    comparison methods. It ensures that the filtering criteria are valid and
    processes logical operations on these criteria.

    :example:
    >>> obj = SomeObject()
    >>> comparator = sppasBaseComparator()
    >>> comparator._methods['exact'] = lambda x, y: x == y
    >>> kwargs = {'exact': "10"}
    >>> # Here it is:
    >>> base_filters = sppasBaseFilters(obj)
    >>> sppasBaseFilters.test_args(comparator, **kwargs)
    >>> logic_bool = sppasBaseFilters.fix_logic_bool(**kwargs)
    >>> functions = sppasBaseFilters.fix_functions(comparator, **kwargs)
    >>> # search for the object items matching the given filter
    >>> for item in obj:
    >>>    if comparator.match(item, functions, logic_bool):
    >>>        yield item

    """

    def __init__(self, obj: object):
        """Create a sppasBaseFilters instance.

        :param obj: (object) Any type of object to be filtered.

        """
        self._obj = obj

    # -----------------------------------------------------------------------

    @staticmethod
    def test_args(comparator: sppasBaseComparator, **kwargs) -> None:
        """Raise an exception if any of the kwargs is not correct.

        :param comparator: (sppasBaseComparator)
        :raises: sppasKeyError: Invalid argument for the given comparator.

        """
        names = sppasBaseFilters._get_predicate_names(comparator)
        for func_name in kwargs:
            if func_name != "logic_bool" and func_name not in names:
                raise sppasKeyError("kwargs", func_name)

    # -----------------------------------------------------------------------

    @staticmethod
    def fix_logic_bool(**kwargs) -> str:
        """Return the value of a logic boolean predicate.

        Expect at least the "logic_bool" argument.

        :raises: sppasValueError: Invalid logic bool value.
        :return: (str) "and" or "or". By default, the logical "and" is returned.

        """
        for func_name, value in kwargs.items():
            if func_name == "logic_bool":
                if value not in ['and', 'or']:
                    raise sppasValueError(func_name, value)
                return value
        return "and"

    # -----------------------------------------------------------------------

    @staticmethod
    def fix_functions(comparator: sppasBaseComparator, **kwargs) -> list:
        """Parse the args to get the list of (function,value,complement).

        The complement is a boolean which is True if the function is prefixed
        with "not_", meaning that the expected result is the opposite of the
        function.

        :param comparator: (sppasBaseComparator)
        :return: (list) List of tuples with (function, value, complement)

        """
        f_functions = list()
        for func_name, value in kwargs.items():

            logical_not = False
            if func_name.startswith("not_"):
                logical_not = True
                func_name = func_name[4:]

            if func_name in comparator.get_function_names():
                f_functions.append((comparator.get(func_name), value, logical_not))

        return f_functions

    # -----------------------------------------------------------------------

    @staticmethod
    def _get_predicate_names(comparator: sppasBaseComparator) -> list:
        """Return the names of the functions, without and with "not_".

        :param comparator: (sppasBaseComparator)
        :return: (list) List of strings

        """
        names = list()
        for name in comparator.get_function_names():
            names.append(name)
            names.append("not_" + name)
        return names
