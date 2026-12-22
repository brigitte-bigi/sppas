# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.filters.basevaluefilters.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Base class for any filter system which gives values.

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

from .basecompare import sppasBaseComparator
from .basefilters import sppasBaseFilters

# ---------------------------------------------------------------------------


class sppasBaseValueFilters(sppasBaseFilters):
    """Base class for any filter system which gives values.

    A value is a string representing a function and its expected value. The
    values are the ones of the data in a sppasBaseValueSet().

    :example:
    >>> comparator = sppasStringComparator()
    >>> sppasBaseValueFilters.fix_function_values(comparator, startswith="pa", logic_bool="and")
    ['startswith = pa']

    """

    def __init__(self, obj: object):
        """Create a sppasBaseValueFilters instance.

        :param obj: (object) Any type of object to be filtered.

        """
        super(sppasBaseValueFilters, self).__init__(obj)

    # -----------------------------------------------------------------------

    @staticmethod
    def fix_function_values(comparator: sppasBaseComparator, **kwargs) -> list:
        """Return the list of strings with a function name and its value.

        The name of a function can be prefixed with "not_".

        :param comparator: (sppasBaseComparator)
        :return: (list) List of strings "name = value"

        """
        names = list()
        for name in comparator.get_function_names():
            names.append(name)
            names.append("not_" + name)

        fct_values = list()
        for func_name, value in kwargs.items():
            if func_name in names:
                fct_values.append("{:s} = {!s:s}".format(func_name, value))

        return fct_values
