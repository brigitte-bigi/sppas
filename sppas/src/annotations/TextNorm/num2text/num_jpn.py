# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_jpn.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Convert numbers into words for Japanese.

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

from .num_asian_lang import sppasNumAsianType
from sppas.src.resources import sppasDictRepl

# ---------------------------------------------------------------------------


class sppasNumJapanese(sppasNumAsianType):
    """Convert numbers into words for Japanese."""

    def __init__(self, dictionary: sppasDictRepl) -> None:
        """Create an instance of sppasNumJapanese.

        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: A number is missing from the dictionary

        """
        sppasNumAsianType.NUMBER_LIST = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                                         20, 30, 40, 50, 60, 70, 80, 90,
                                         100, 1000, 10000, 100000000)

        super(sppasNumJapanese, self).__init__('jpn', dictionary)

    # ---------------------------------------------------------------------------

    def _billions(self, number: int) -> str:
        """Return the "wordified" version of any number.

        There is no "one" at the beginning of the numbers from 1000 to 1999.

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number == 1000:
            return self._lang_dict['1000']
        if 1000 < number < 2000:
            return self._lang_dict['1000'] + self._hundreds(number % 1000)

        return super(sppasNumJapanese, self)._billions(number)
