# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.filters.basevalueset.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The result of a filter with the values of each data.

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

from .filteredset import sppasFilteredSet

# ---------------------------------------------------------------------------


class sppasBaseValueSet(sppasFilteredSet):
    """Manager for filtered data, each one with a list of values.

    A value is, for example, the string representing the filter which selected
    the data. The data are stored in a dictionary, so they must be hashable:

        - key: a data
        - value: the list of the values of this data

    When two sets are combined with the operators '|' or '&', the values of
    a data which is in both sets are merged. The data of a sppasFilteredSet(),
    which has no values, are considered with an empty list of values.

    :example:
    >>> fs1 = sppasBaseValueSet()
    >>> fs1.append("item1", ["startswith = i"])
    True
    >>> fs2 = sppasBaseValueSet()
    >>> fs2.append("item1", ["endswith = 1"])
    True
    >>> fs = fs1 & fs2
    >>> fs.get_value("item1")
    ['startswith = i', 'endswith = 1']

    """

    def __init__(self):
        """Create a sppasBaseValueSet instance."""
        super(sppasBaseValueSet, self).__init__()
        self._data_set = dict()

    # -----------------------------------------------------------------------

    def get_value(self, data):
        """Return the values of a data.

        :param data: (object)
        :return: (list | None) The values, or None if the data is not in the set

        """
        return self._data_set.get(data, None)

    # -----------------------------------------------------------------------

    def append(self, data, value) -> bool:
        """Append a data in the data set, with the given values.

        If the data is already in the set, the given values are added to the
        ones it has.

        :param data: (object)
        :param value: (list) The values of the data
        :raises: sppasTypeError: The given value is not a list
        :return: (bool) Added or not

        """
        if isinstance(value, list) is False:
            raise sppasTypeError(value, "list")

        if data in self._data_set:
            # The keys of a dictionary are unique and they keep their order.
            self._data_set[data] = list(dict.fromkeys(self._data_set[data] + value))
            return False

        self._data_set[data] = list(value)
        return True

    # -----------------------------------------------------------------------

    def remove(self, data) -> bool:
        """Remove the data of the data set, and its values.

        :param data: (object)
        :return: (bool) Removed or not

        """
        if data in self._data_set:
            del self._data_set[data]
            return True
        return False

    # -----------------------------------------------------------------------

    def copy(self):
        """Return a new set with the same data and the same values.

        The data are not copied: they are shared by both sets.

        :return: (sppasBaseValueSet)

        """
        d = sppasBaseValueSet()
        for data in self._data_set:
            d.append(data, self._data_set[data])

        return d

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __iter__(self):
        # The data can be removed during the iteration.
        for data in list(self._data_set.keys()):
            yield data

    # -----------------------------------------------------------------------

    def __eq__(self, other):
        """Check if data sets are equals, i.e. same data with same values.

        The values are ignored if the other one has no values.

        """
        if super(sppasBaseValueSet, self).__eq__(other) is False:
            return False

        if isinstance(other, sppasBaseValueSet) is True:
            for data in self._data_set:
                if set(self._data_set[data]) != set(other.get_value(data)):
                    return False

        return True

    # -----------------------------------------------------------------------
    # Operators
    # -----------------------------------------------------------------------

    def __or__(self, other):
        """Implements the '|' operator between 2 data sets.

        :param other: (sppasFilteredSet)
        :return: (sppasBaseValueSet) Union of two filtered sets.

        """
        _d = self.copy()
        for data in other:
            _d.append(data, self._get_other_value(other, data))
        return _d

    # -----------------------------------------------------------------------

    def __and__(self, other):
        """Implements the '&' operator between 2 data sets.

        :param other: (sppasFilteredSet)
        :return: (sppasBaseValueSet) Intersection of two filtered sets.

        """
        _d = sppasBaseValueSet()
        for data in self._data_set:
            if data in other:
                _d.append(data, self.get_value(data))
                _d.append(data, self._get_other_value(other, data))
        return _d

    # -----------------------------------------------------------------------

    @staticmethod
    def _get_other_value(other, data) -> list:
        """Return the values a data has in another set.

        :param other: (sppasFilteredSet)
        :param data: (object) A data of the other set
        :return: (list) An empty list if the other set has no values

        """
        if isinstance(other, sppasBaseValueSet) is True:
            return other.get_value(data)
        return list()
