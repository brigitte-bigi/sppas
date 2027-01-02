# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.por_num.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Convert numbers into words for Portuguese.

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

from .num_europ_lang import sppasNumEuropeanType
from sppas.src.resources import sppasDictRepl

# ---------------------------------------------------------------------------


class sppasNumPortuguese(sppasNumEuropeanType):

    """Convert numbers into words for Portuguese."""
    def __init__(self, dictionary: sppasDictRepl) -> None:
        """Create an instance of sppasNumPortuguese.

        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: A number is missing from the dictionary

        """
        sppasNumEuropeanType.NUMBER_LIST = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                                            11, 12, 13, 14, 15, 16, 17, 18, 19,
                                            20, 30, 40, 50, 60, 70, 80, 90, 100, 1000, 1000000, 1000000000)

        super(sppasNumPortuguese, self).__init__('por', dictionary)

        self.separator = '-'

    # -----------------------------------------------------------------------

    def _tenth(self, number: int) -> str:
        """Return the "wordified" version of a tenth number.

        Returns the word corresponding to the given tenth within the current
        language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number > 10:
            if self._lang_dict.is_key(number):
                return self._lang_dict[str(number)]
            else:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict[str(int(number / 10) * 10)]
                else:
                    return self._lang_dict[str(int(number / 10) * 10)] \
                           + self.separator \
                           + 'e' \
                           + self.separator \
                           + self._units(number % 10)

        return super(sppasNumPortuguese, self)._tenth(number)

    # ---------------------------------------------------------------------------

    def _hundreds(self, number: int) -> str:
        """Return the "wordified" version of a hundred number.

        Returns the word corresponding to the given hundred number within the
        current language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 100:
            return self._tenth(number)
        elif number == 100:
            return 'cem'
        else:
            if int(str(number)[1:]) == 0:
                return self._lang_dict[str(int(number / 10) * 10)]
            else:
                if 100 < number < 1000:
                    return self._lang_dict[str(int((number / 100)) * 100)] \
                           + self.separator \
                           + 'e' \
                           + self.separator \
                           + self._tenth(number % 100)
                else:
                    return self._lang_dict[str(int((number / 100)) * 100)] \
                            + self.separator \
                            + self._tenth(number % 100)

    # ---------------------------------------------------------------------------

    def _thousands(self, number: int) -> str:
        """Return the "wordified" version of a thousand number.

        Returns the word corresponding to the given thousand number within the
        current language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 1000:
            return self._hundreds(number)
        else:
            mult = None
            if int((number / 1000)) * 1000 != 1000:
                mult = self._hundreds(int(number / 1000))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1000']
                else:
                    return self._lang_dict['1000'] \
                            + self.__link(number % 1000) \
                            + self._hundreds(number % 1000)
            else:
                if number % 1000 == 0:
                    return mult + self.separator \
                            + self._lang_dict['1000']
                else:
                    return mult + self.separator \
                            + self._lang_dict['1000'] \
                            + self.__link(number % 1000) \
                            + self._hundreds(number % 1000)

    # ---------------------------------------------------------------------------

    def _millions(self, number: int) -> str:
        """Return the "wordified" version of a million number.

        Returns the word corresponding to the given million number within the
        current language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 1000000:
            return self._thousands(number)
        else:
            mult = None
            if int(number / 1000000) * 1000000 != 1000000:
                mult = self._hundreds(int(number / 1000000))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1'] + self.separator \
                            + self._lang_dict['1000000']
                else:
                    return self._lang_dict['1'] + self.separator \
                            + self._lang_dict['1000000'] + self.__link(number % 1000000) \
                            + self._thousands(number % 1000000)
            else:
                if number % 1000000 == 0:
                    return mult + self.separator \
                            + 'milhões'
                else:
                    return mult + self.separator \
                            + 'milhões' + self.__link(number % 1000000) \
                            + self._thousands(number % 1000000)

    # ---------------------------------------------------------------------------

    def _billions(self, number: int) -> str:
        """Return the "wordified" version of a billion number.

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 1000000000:
            return self._millions(number)
        else:
            mult = None
            if number // 1000000000 != 1:
                mult = self._billions(number // 1000000000)

            if mult is None:
                text = self._lang_dict['1'] + self.separator + self._lang_dict['1000000000']
            else:
                text = mult + self.separator + 'bilhões'

            if number % 1000000000 == 0:
                return text
            return text + self.__link(number % 1000000000) + self._millions(number % 1000000000)

    # ---------------------------------------------------------------------------

    def __link(self, number: int) -> str:
        """Return what is written before the end of a number.

        There is an "e" if this end is lower than 100, or is a round hundred.

        :param number: (int) the end of the number
        :return: (str)

        """
        if number < 100 or (number < 1000 and number % 100 == 0):
            return self.separator + 'e' + self.separator
        return self.separator
