# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.filters.strcompare.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Comparator system for strings.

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

import re

from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasUnicode
from sppas.core.coreutils import sppasValueError

from .basecompare import sppasBaseComparator

# ---------------------------------------------------------------------------


class sppasStringComparator(sppasBaseComparator):
    """Comparison methods for strings.

    Extend sppasBaseComparator() to provide various string comparison methods.
    It includes methods for exact matches, case-insensitive matches,
    diacritics-insensitive matches, and pattern matching using regular
    expressions.
    The class ensures that the inputs are strings and raises appropriate
    errors for invalid inputs.

    :example:
    >>> sc = sppasStringComparator()
    >>> sc.exact("abc", "abc")
    True
    >>> sc.get('exact')("abc", "abc")
    True
    >>> sc.istartswith("hello", "HE")
    True
    >>> sc.regexp("hello123", r"\\d+")
    True

    """

    def __init__(self):
        """Create a sppasStringComparator instance.

        """
        super().__init__()

        # Methods for comparison on strings
        self._methods['exact'] = sppasStringComparator.exact
        self._methods['iexact'] = sppasStringComparator.iexact
        self._methods['aexact'] = sppasStringComparator.aexact
        self._methods['startswith'] = sppasStringComparator.startswith
        self._methods['istartswith'] = sppasStringComparator.istartswith
        self._methods['astartswith'] = sppasStringComparator.astartswith
        self._methods['endswith'] = sppasStringComparator.endswith
        self._methods['iendswith'] = sppasStringComparator.iendswith
        self._methods['aendswith'] = sppasStringComparator.aendswith
        self._methods['contains'] = sppasStringComparator.contains
        self._methods['icontains'] = sppasStringComparator.icontains
        self._methods['acontains'] = sppasStringComparator.acontains
        self._methods['regexp'] = sppasStringComparator.regexp

    # -----------------------------------------------------------------------

    @staticmethod
    def _check_string(s: str) -> None:
        """Raise sppasTypeError if the given parameter is not a string.

        :param s: (str) A string to be checked.
        :raises: sppasTypeError: If the given parameter is not a string.

        """
        if isinstance(s, str) is False:
            raise sppasTypeError(type(s), "str")

    # -----------------------------------------------------------------------

    @staticmethod
    def exact(s1: str, s2: str) -> bool:
        """Test if two strings strictly contain the same characters.

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        return s1 == s2

    # -----------------------------------------------------------------------

    @staticmethod
    def iexact(s1: str, s2: str) -> bool:
        """Test if two strings contain the same characters (case-insensitive).

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        return s1.lower() == s2.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def aexact(s1: str, s2: str) -> bool:
        """Test if two strings contain the same characters (case-insensitive, diacritics-insensitive).

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        # Remove diacritics
        s1 = s1.lower()
        s2 = s2.lower()
        return sppasUnicode(s1).remove_diacritics() == sppasUnicode(s2).remove_diacritics()

    # -----------------------------------------------------------------------

    @staticmethod
    def startswith(s1: str, s2: str) -> bool:
        """Test if the first string starts with the second string.

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        return s1.startswith(s2)

    # -----------------------------------------------------------------------

    @staticmethod
    def istartswith(s1: str, s2: str) -> bool:
        """Test if the first string starts with the second string (case-insensitive).

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        return s1.lower().startswith(s2.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def astartswith(s1: str, s2: str) -> bool:
        """Test if the first string starts with the second string (case-insensitive, diacritics-insensitive).

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        # Remove diacritics
        s1 = s1.lower()
        s2 = s2.lower()
        s1 = sppasUnicode(s1).remove_diacritics()
        s2 = sppasUnicode(s2).remove_diacritics()
        return s1.startswith(s2)

    # -----------------------------------------------------------------------

    @staticmethod
    def endswith(s1: str, s2: str) -> bool:
        """Test if the first string ends with the second string.

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        return s1.endswith(s2)

    # -----------------------------------------------------------------------

    @staticmethod
    def iendswith(s1: str, s2: str) -> bool:
        """Test if the first string ends with the second string (case-insensitive).

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        return s1.lower().endswith(s2.lower())

    # -----------------------------------------------------------------------

    @staticmethod
    def aendswith(s1: str, s2: str) -> bool:
        """Test if the first string ends with the second string (case-insensitive, diacritics-insensitive).

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        # Remove diacritics
        s1 = s1.lower()
        s2 = s2.lower()
        s1 = sppasUnicode(s1).remove_diacritics()
        s2 = sppasUnicode(s2).remove_diacritics()
        return s1.endswith(s2)

    # -----------------------------------------------------------------------

    @staticmethod
    def contains(s1: str, s2: str) -> bool:
        """Test if the first string contains the second string.

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        return s2 in s1

    # -----------------------------------------------------------------------

    @staticmethod
    def icontains(s1: str, s2: str) -> bool:
        """Test if the first string contains the second string (case-insensitive).

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        return s2.lower() in s1.lower()

    # -----------------------------------------------------------------------

    @staticmethod
    def acontains(s1: str, s2: str) -> bool:
        """Test if the first string contains the second string (case-insensitive and diacritics-insensitive).

        :param s1: (str) String to compare.
        :param s2: (str) String to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.

        """
        sppasStringComparator._check_string(s1)
        sppasStringComparator._check_string(s2)
        # Remove diacritics
        s1 = s1.lower()
        s2 = s2.lower()
        return sppasUnicode(s2).remove_diacritics() in sppasUnicode(s1).remove_diacritics()

    # -----------------------------------------------------------------------

    @staticmethod
    def regexp(s: str, pattern: str) -> bool:
        """Test if the pattern is found anywhere in the string.

        :param s: (str) String.
        :param pattern: (str) Pattern to match in string.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasValueError: the pattern is not a valid regular expression.

        """
        sppasStringComparator._check_string(s)
        sppasStringComparator._check_string(pattern)
        try:
            found = re.search(pattern, s)
        except re.error:
            raise sppasValueError("regexp", pattern)
        return found is not None
