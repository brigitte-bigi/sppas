# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.utils.compare.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Utilities to compare data.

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

    Copyright (C) 2011-2021  Brigitte Bigi, CNRS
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
import logging

from sppas.core.config import sg

from .datatype import sppasType

# ---------------------------------------------------------------------------


class sppasCompare(object):
    """Utility class to compare data.

    >>> sc = sppasCompare()
    >>> d1 = {1:"one", 2:"two"}
    >>> d2 = {2:"TWO", 1:"ONE"}
    >>> sc.equals(d1, d2)
    >>> True
    >>> sc.equals_lists(d1.keys(), d2.keys())
    >>> False
    >>> sc.set_case_sensitive(True)
    >>> sc.equals(d1, d2)
    >>> False

    """

    def __init__(self, verbose: bool = False, case_sensitive: bool = False):
        """Create a sppasCompare instance and set options.

        :param verbose: (bool) Log the reason why the data are not equal
        :param case_sensitive: (bool) Only to compare strings

        """
        self._verbose = False
        self._case_sensitive = False
        self.set_verbose(verbose)
        self.set_case_sensitive(case_sensitive)

    # -----------------------------------------------------------------------

    def set_verbose(self, v: bool) -> None:
        """Log the reason why the data are not equal, or not.

        :param v: (bool) Enable or disable verbosity

        """
        self._verbose = bool(v)

    # -----------------------------------------------------------------------

    def set_case_sensitive(self, v: bool) -> None:
        """Compare strings with lower/upper case.

        :param v: (bool) Enable or not the case sensitive comparison of strings

        """
        self._case_sensitive = bool(v)

    # -----------------------------------------------------------------------

    def equals(self, data1, data2) -> bool:
        """Compare two data sets of any type.

        :param data1: (any) The data to compare
        :param data2: (any) The data to be compared with
        :return: (bool) Whether the 2 data sets are equal or not. None is not equal to None.

        """
        if data1 is None or data2 is None:
            if self._verbose is True:
                logging.info("TypeError: None instead of data.")
            return False

        if type(data1) is list:
            return self.equals_lists(data1, data2)

        if sppasType.is_dict(data1) is True:
            return self.equals_dictionaries(data1, data2)

        return self.equals_items(data1, data2)

    # -----------------------------------------------------------------------

    def equals_lists(self, list1: list, list2: list) -> bool:
        """Compare two lists.

        :param list1: (list) The list to compare
        :param list2: (list) The list to be compared with
        :return: (bool) Whether the 2 lists are equal or not

        """
        if list1 is None or list2 is None:
            if self._verbose is True:
                logging.info("TypeError: None instead of lists.")
            return False

        if type(list1) != type(list2) or \
           type(list1) is not list or \
           type(list2) is not list:
            if self._verbose is True:
                logging.info("TypeError: Not same types (expected 2 lists).")
            return False

        if len(list1) != len(list2):
            if self._verbose is True:
                logging.info("FALSE: Not the same number of items: {0} {1}."
                             "".format(len(list1), len(list2)))
            return False

        for item1, item2 in zip(list1, list2):

            if sppasType.is_dict(item1) is True:
                items_are_equals = self.equals_dictionaries(item1, item2)
            elif type(item1) is list:
                items_are_equals = self.equals_lists(item1, item2)
            else:
                items_are_equals = self.equals_items(item1, item2)

            if items_are_equals is False:
                return False

        return True

    # -----------------------------------------------------------------------

    def equals_dictionaries(self, dict1, dict2) -> bool:
        """Compare two dictionaries.

        :param dict1: (dict|collection) The dict to compare
        :param dict2: (dict|collection) The dict to be compared with
        :return: (bool) Whether the 2 dictionaries are equal or not

        """
        if dict1 is None or dict2 is None:
            if self._verbose is True:
                logging.info("TypeError: None instead of dictionaries.")
            return False

        if sppasType.is_dict(dict1) is False or \
           sppasType.is_dict(dict2) is False:
            if self._verbose is True:
                logging.info("TypeError: "
                             "Not same types (expected two dictionaries).")
            return False

        if set(dict1.keys()) != set(dict2.keys()):
            if self._verbose is True:
                logging.info("FALSE: not shared keys: {0} vs {1}"
                             "".format(dict1.keys(), dict2.keys()))
            return False

        for key in dict1:

            if sppasType.is_dict(dict1[key]) is True:
                items_are_equals = self.equals_dictionaries(dict1[key],
                                                            dict2[key])
            elif type(dict1[key]) is list:
                items_are_equals = self.equals_lists(dict1[key],
                                                     dict2[key])
            else:
                items_are_equals = self.equals_items(dict1[key],
                                                     dict2[key])

            if items_are_equals is False:
                return False

        return True

    # -----------------------------------------------------------------------

    def equals_items(self, item1, item2) -> bool:
        """Compare 2 items of type string or numeric.

        If one of them is a float, both are rounded to 4 digits.

        :param item1: (any) The string or numeric to compare
        :param item2: (any) The string or numeric to be compared with
        :return: (bool) Whether the 2 items are equal or not

        """
        if isinstance(item1, (str, bytes)) is True:
            return self.equals_strings(item1, item2)

        if isinstance(item1, float) is True or isinstance(item2, float) is True:
            try:
                rounded1 = round(item1, 4)
                rounded2 = round(item2, 4)
            except TypeError:
                if self._verbose is True:
                    logging.info("TypeError: Not same types (expected two numbers).")
                return False

            if rounded1 != rounded2:
                if self._verbose is True:
                    logging.info("Float values rounded to "
                                 "4 digits are not equals: "
                                 "{:0.4f} != {:0.4f}".format(item1, item2))
                return False
            return True

        if item1 != item2:
            if self._verbose is True:
                logging.info("Not equals: {0} {1}".format(item1, item2))
            return False

        return True

    # -----------------------------------------------------------------------

    def equals_strings(self, item1: str | bytes, item2: str | bytes) -> bool:
        """Compare 2 data of type string or bytes.

        :param item1: (str|bytes) The string to compare
        :param item2: (str|bytes) The string to be compared with
        :return: (bool) Whether the 2 items are equal or not

        """
        if isinstance(item1, (str, bytes)) is False or \
           isinstance(item2, (str, bytes)) is False:
            if self._verbose is True:
                logging.info("TypeError: Not same types "
                             "(expected two strings).")
            return False

        # The bytes which can't be decoded are kept, so that they are compared too.
        if isinstance(item1, bytes) is True:
            item1 = item1.decode(sg.__encoding__, errors="surrogateescape")
        if isinstance(item2, bytes) is True:
            item2 = item2.decode(sg.__encoding__, errors="surrogateescape")
        if self._case_sensitive is False:
            item1 = item1.lower()
            item2 = item2.lower()

        if item1 != item2:
            if self._verbose is True:
                logging.info("Not equals: {0} {1}".format(item1, item2))
            return False

        return True

    # -----------------------------------------------------------------------

    @staticmethod
    def contains(list1: list, list2: list) -> bool:
        """Check if a list is contained in another one.

        The items of the second list must follow each other in the first one.
        An empty list is contained in any other one.

        :param list1: (list) The list to search in
        :param list2: (list) The list to search for
        :return: (bool) Whether list2 is contained in list1

        """
        for i in range(len(list1) - len(list2) + 1):
            if list1[i:i + len(list2)] == list2:
                return True
        return False
