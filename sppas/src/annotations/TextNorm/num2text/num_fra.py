# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_fra.py
:author:   Brigitte Bigi
:contributor: Barthélémy Drabczuk
:contact:  contact@sppas.org
:summary:  Convert numbers into words for French.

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


class sppasNumFrench(sppasNumEuropeanType):
    """Convert numbers into words for French."""

    def __init__(self, dictionary: sppasDictRepl) -> None:
        """Create an instance of sppasNumFrench.

        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: A number is missing from the dictionary

        """
        sppasNumEuropeanType.NUMBER_LIST = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                                            11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
                                            30, 40, 50, 60, 70, 80, 90, 100, 1000, 1000000, 1000000000)
        super(sppasNumFrench, self).__init__('fra', dictionary)

    # ---------------------------------------------------------------------------

    def _tenth(self, number: int) -> str:
        """Return the "wordified" version of a tenth number.

        Returns the word corresponding to the given tenth within the current
        language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number == 71:
            return self._tenth(60) + '-et-' + self._tenth(11)
        elif 70 <= number < 80:
            return self._tenth(60) + self.separator \
                   + self._tenth(number - 60) if number - 60 > 0 else ''
        elif number == 80:
            return self._units(4) + '-' + self._tenth(20)
        elif 80 < number < 90:
            return self._units(4) + '-' \
                   + self._tenth(20) + self.separator \
                   + self._units(int(str(number)[1:]))
        elif 90 <= number < 100:
            return self._units(4) + self.separator \
                   + self._tenth(20) + self.separator \
                   + self._tenth(number - 80) if number - 80 > 0 else ''

        elif number > 11 and number % 10 == 1:
            return sppasNumEuropeanType._get_lang_dict(self)[int(str(number)[0])*10] \
                    + '-et-' + self._units(int(str(number)[1:]))

        else:
            return sppasNumEuropeanType._tenth(self, number)

    # ---------------------------------------------------------------------------

    def _thousands(self, number: int) -> str:
        """Return the "wordified" version of a thousand number.

        There is no "un" before "mille".

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number == 1000:
            return self._lang_dict['1000']
        if 1000 < number < 2000:
            return self._lang_dict['1000'] + self.separator + self._hundreds(number % 1000)

        return super(sppasNumFrench, self)._thousands(number)
