# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_khm.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Convert numbers into words for Khmer.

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


class sppasNumKhmer(sppasNumEuropeanType):
    """Convert numbers into words for Khmer."""

    def __init__(self, dictionary: sppasDictRepl) -> None:
        """Create an instance of sppasNumKhmer.

        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: A number is missing from the dictionary

        """
        sppasNumEuropeanType.NUMBER_LIST = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                                         20, 30, 40, 50, 60, 70, 80, 90,
                                         100, 1000, 10000, 100000)
        super(sppasNumKhmer, self).__init__('khm', dictionary)
        self.separator = ''

    # ---------------------------------------------------------------------------

    def _hundreds_of_thousands(self, number: int) -> str:
        """Return the "wordified" version of a hundred of a thousand number.

        Returns the word corresponding to the given hundred of a thousand number
        within the current language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 100000:
            return self._thousands(number)
        else:
            mult = None
            if number // 100000 != 1:
                mult = self._thousands(number // 100000)

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1'] \
                           + self._lang_dict['100000']
                else:
                    return self._lang_dict['1'] \
                           + self._lang_dict['100000'] \
                           + self._thousands(number % 100000)
            else:
                if number % 100000 == 0:
                    return mult + self._lang_dict['100000']
                else:
                    return mult + self._lang_dict['100000'] \
                           + self._thousands(number % 100000)

    # ---------------------------------------------------------------------------

    def _millions(self, number: int) -> str | None:
        """Return the "wordified" version of a million number.

        :param number: (int) number to convert in word
        :return: (str|None) None if the number is greater than a billion

        """
        if number < 1000000:
            return self._hundreds_of_thousands(number)
        elif number > 1000000000:
            return None
        else:
            mult = None
            if int(number / 1000000) * 1000000 != 1000000:
                mult = self._hundreds_of_thousands(int(number / 1000000))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1'] + self.separator \
                           + self._lang_dict['1000000']
                else:
                    return self._lang_dict['1'] + self.separator \
                           + self._lang_dict['1000000'] \
                           + self.separator \
                           + self._hundreds_of_thousands(number % 1000000)
            else:
                if number % 1000000 == 0:
                    return mult + self.separator \
                           + self._lang_dict['1000000']
                else:
                    return mult + self.separator \
                           + self._lang_dict['1000000'] \
                           + self.separator \
                           + self._hundreds_of_thousands(number % 1000000)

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
                    return self._lang_dict['1'] + self.separator \
                           + self._lang_dict['1000000000']
                else:
                    return self._lang_dict['1'] + self.separator \
                           + self._lang_dict['1000000000'] \
                           + self.separator \
                           + self._millions(number % 1000000000)
            else:
                if number % 1000000000 == 0:
                    return mult + self.separator \
                           + self._lang_dict['1000000000']
                else:
                    return mult + self.separator \
                           + self._lang_dict['1000000000'] \
                           + self.separator \
                           + self._millions(number % 1000000000)
