# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_pol.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Convert numbers into words for Polish.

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


class sppasNumPolish(sppasNumEuropeanType):
    """Convert numbers into words for Polish."""
    # reference https://www.languagesandnumbers.com/comment-compter-en-polonais/fr/pol/
    def __init__(self, dictionary: sppasDictRepl) -> None:
        # Very important if sppasNumEuropeanType.NUMBER_LIST has been modified before !
        """Create an instance of sppasNumPolish.

        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: A number is missing from the dictionary

        """
        sppasNumEuropeanType.NUMBER_LIST = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                                            11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
                                            30, 40, 50, 60, 70, 80, 90, 100, 1000, 1000000, 1000000000)
        super(sppasNumPolish, self).__init__('pol', dictionary)

    # ---------------------------------------------------------------------------

    def _hundreds(self, number: int) -> str:
        """"Return the "wordified" version of a hundred number.

        Returns the word corresponding to the given hundred number within the
        current language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 100:
            return self._tenth(number)
        else:
            mult = None
            if int(str(number)[0]) * 100 != 100:
                mult = self._units(int(number / 100))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['100']
                else:
                    return self._lang_dict['100'] \
                           + self.separator \
                           + self._tenth(number % 100)
            else:
                if int(str(number)[1:]) == 0:
                    if 199 < number < 300:
                        return 'dwieście'
                    elif 299 < number < 500:
                        return mult + 'sta'
                    else:
                        return mult + 'set'
                else:
                    if 199 < number < 300:
                        return 'dwieście' \
                               + self.separator \
                               + self._tenth(number % 100)
                    elif 299 < number < 500:
                        return mult + 'sta' \
                               + self.separator \
                               + self._tenth(number % 100)
                    else:
                        return mult + 'set' \
                               + self.separator \
                               + self._tenth(number % 100)

    # ---------------------------------------------------------------------------

    def _thousands(self, number: int) -> str:
        """Return the "wordified" version of a thousand number.

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 1000:
            return self._hundreds(number)
        else:
            mult = None
            if number // 1000 != 1:
                mult = self._hundreds(int(number / 1000))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1000']
                else:
                    return self._lang_dict['1000'] \
                           + self.separator \
                           + self._hundreds(number % 1000)
            else:
                text = mult + self.separator + self.__plural(number // 1000, 'tysiące', 'tysięcy')
                if number % 1000 == 0:
                    return text
                else:
                    return text + self.separator + self._hundreds(number % 1000)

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
                    return self._lang_dict['1000000']
                else:
                    return self._lang_dict['1000000'] + self.separator \
                           + self._thousands(number % 1000000)
            else:
                text = mult + self.separator + self.__plural(number // 1000000, 'miliony', 'milionów')
                if number % 1000000 == 0:
                    return text
                else:
                    return text + self.separator + self._thousands(number % 1000000)

    # ---------------------------------------------------------------------------

    def _billions(self, number: int) -> str:
        """Return the "wordified" version of a billion number.

        Returns the word corresponding to the given billion number within the
        current language dictionary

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
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1000000000']
                else:
                    return self._lang_dict['1000000000'] + self.separator \
                           + self._millions(number % 1000000000)
            else:
                text = mult + self.separator + self.__plural(number // 1000000000, 'miliardy', 'miliardów')
                if number % 1000000000 == 0:
                    return text
                else:
                    return text + self.separator + self._millions(number % 1000000000)

    # ---------------------------------------------------------------------------

    @staticmethod
    def __plural(number: int, few: str, many: str) -> str:
        """Return the plural of a noun which follows the given number.

        :param number: (int) number which is greater than 1
        :param few: (str) plural after a number which ends with 2, 3 or 4, except 12, 13 and 14
        :param many: (str) plural after the other numbers
        :return: (str)

        """
        if number % 10 in (2, 3, 4) and number % 100 not in (12, 13, 14):
            return few
        return many
