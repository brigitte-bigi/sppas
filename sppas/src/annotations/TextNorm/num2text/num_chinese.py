# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_chinese.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Convert numbers into words for the Chinese languages.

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

from sppas.src.resources import sppasDictRepl

from .num_asian_lang import sppasNumAsianType

# ---------------------------------------------------------------------------


class sppasNumChineseType(sppasNumAsianType):
    """Convert numbers into words for the Chinese languages.

    One zero is written for the digits which are missing inside a number, like
    in 101, and a "one" is written before a ten which follows something else,
    like in 110.

    """

    def __init__(self, lang: str, dictionary: sppasDictRepl) -> None:
        """Create an instance of sppasNumChineseType.

        :param lang: (str) name of the language
        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: Not such a language, or a number is missing from the dictionary

        """
        # Very important if sppasNumAsianType.NUMBER_LIST has been modified before !
        sppasNumAsianType.NUMBER_LIST = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                                         20, 30, 40, 50, 60, 70, 80, 90,
                                         100, 1000, 10000, 100000000)
        super(sppasNumChineseType, self).__init__(lang, dictionary)

    # ---------------------------------------------------------------------------

    def _hundreds(self, number: int) -> str:
        """Return the written form of a number lower than a thousand.

        :param number: (int) Number to convert
        :return: (str) Written form of the number

        """
        if number < 100:
            return self._tenth(number)
        return self.__count_in(100, number)

    # ---------------------------------------------------------------------------

    def _thousands(self, number: int) -> str:
        """Return the written form of a number lower than ten thousand.

        :param number: (int) Number to convert
        :return: (str) Written form of the number

        """
        if number < 1000:
            return self._hundreds(number)
        return self.__count_in(1000, number)

    # ---------------------------------------------------------------------------

    def _tenth_of_thousands(self, number: int) -> str:
        """Return the written form of a number lower than a hundred of millions.

        :param number: (int) Number to convert
        :return: (str) Written form of the number

        """
        if number < 10000:
            return self._thousands(number)
        return self.__count_in(10000, number)

    # ---------------------------------------------------------------------------

    def _billions(self, number: int) -> str:
        """Return the written form of any number.

        :param number: (int) Number to convert
        :return: (str) Written form of the number

        """
        if number < 100000000:
            return self._tenth_of_thousands(number)
        return self.__count_in(100000000, number)

    # ---------------------------------------------------------------------------

    def __count_in(self, unit: int, number: int) -> str:
        """Return the written form of a number which is counted in the given unit.

        :param unit: (int) 100, 1000, 10000 or 100000000
        :param number: (int) Number to convert, greater than the unit or equal
        :return: (str) Written form of the number

        """
        text = self._billions(number // unit) + self._lang_dict[str(unit)]
        remainder = number % unit
        if remainder == 0:
            return text

        if remainder < unit // 10:
            text = text + self._lang_dict["0"]
        end = self._billions(remainder)
        if end.startswith(self._lang_dict["10"]) is True:
            text = text + self._lang_dict["1"]
        return text + end
