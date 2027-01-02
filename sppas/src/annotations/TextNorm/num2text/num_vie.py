# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_vie.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Convert numbers into words for Vietnamese.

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


class sppasNumVietnamese(sppasNumEuropeanType):

    """Convert numbers into words for Vietnamese."""
    def __init__(self, dictionary: sppasDictRepl) -> None:
        """Create an instance of sppasNumVietnamese.

        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: A number is missing from the dictionary

        """
        sppasNumEuropeanType.NUMBER_LIST = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                                         20, 30, 40, 50, 60, 70, 80, 90,
                                         100, 1000, 1000000, 1000000000,)
        super(sppasNumVietnamese, self).__init__('vie', dictionary)

    # -----------------------------------------------------------------------

    def _thousands(self, number: int) -> str:
        """Return the "wordified" version of a tenth of a thousand number.

        Returns the word corresponding to the given tenth of a thousand number
        within the current language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 1000:
            return self._hundreds(number)
        else:
            mult = None
            if int(number / 1000) * 1000 != 1000:
                mult = self._hundreds(int(number / 1000))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1'] \
                           + self.separator \
                           + self._lang_dict['1000']
                else:
                    return self._lang_dict['1'] \
                           + self.separator \
                           + self._lang_dict['1000'] \
                           + self.separator \
                           + self._hundreds(number % 1000)
            else:
                if number % 1000 == 0:
                    return mult + self.separator \
                           + 'nghìn'
                else:
                    return mult + self.separator \
                           + 'nghìn' \
                           + self.separator \
                           + self._hundreds(number % 1000)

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
                    return self._lang_dict['1'] \
                           + self.separator \
                           + self._lang_dict['1000000000']
                else:
                    return self._lang_dict['1'] \
                           + self.separator \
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
