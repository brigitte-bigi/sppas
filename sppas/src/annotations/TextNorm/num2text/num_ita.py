# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_ita.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Convert numbers into words for Italian.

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


class sppasNumItalian(sppasNumEuropeanType):
    """Convert numbers into words for Italian."""
    # reference https://www.languagesandnumbers.com/comment-compter-en-italien/fr/ita/
    def __init__(self, dictionary: sppasDictRepl) -> None:
        """Create an instance of sppasNumItalian.

        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: A number is missing from the dictionary

        """
        sppasNumEuropeanType.NUMBER_LIST = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                                            11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
                                            21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
                                            40, 50, 60, 70, 80, 90, 100, 1000, 1000000, 1000000000)
        super(sppasNumItalian, self).__init__('ita', dictionary)
        self.separator = ""

    # ---------------------------------------------------------------------------

    def convert(self, number: int) -> str:
        """Return the whole "wordified" given number.

        A word which ends with "tre" has an accent, but not "tre" itself.

        :param number: (int) number to convert into word
        :return: (str)

        """
        words = list()
        for word in super(sppasNumItalian, self).convert(number).split('_'):
            if word.endswith('tre') and word != 'tre':
                word = word[:-1] + 'é'
            words.append(word)

        return '_'.join(words)

    # ---------------------------------------------------------------------------

    def _tenth(self, number: int) -> str:
        """Return the "wordified" version of a tenth number.

        The tens lose their last vowel before "uno" and "otto".

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number > 30 and number % 10 in (1, 8):
            return self._lang_dict[str(number // 10 * 10)][:-1] + self._units(number % 10)

        return super(sppasNumItalian, self)._tenth(number)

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
            if number // 1000 != 1:
                mult = self._hundreds(int(number/1000))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1000']
                else:
                    return self._lang_dict['1000'] \
                           + self.separator \
                           + self._hundreds(number % 1000)
            else:
                if number % 1000 == 0:
                    return mult + 'mila'
                else:
                    return mult + 'mila' \
                           + self.separator \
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
            if int(number/1000000)*1000000 != 1000000:
                mult = self._thousands(int(number/1000000))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return 'un' + '_' \
                           + self._lang_dict['1000000']
                else:
                    return 'un' + '_' \
                           + self._lang_dict['1000000'] \
                           + '_' \
                           + self._thousands(number % 1000000)
            else:
                if number % 1000000 == 0:
                    return mult + '_' + 'milioni'
                else:
                    return mult + '_' \
                           + 'milioni' \
                           + '_' \
                           + self._thousands(number % 1000000)

    # ---------------------------------------------------------------------------

    def _billions(self, number: int) -> str:
        """Return the "wordified" version of a billion number.

        Returns the word corresponding to the given million number within the
        current language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 1000000000:
            return self._millions(number)
        else:
            mult = None
            if number // 1000000000 != 1:
                mult = self._millions(number // 1000000000)

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return 'un' + '_' \
                           + self._lang_dict['1000000000']
                else:
                    return 'un' + '_' \
                           + self._lang_dict['1000000000'] \
                           + '_' \
                           + self._millions(number % 1000000000)
            else:
                if number % 1000000000 == 0:
                    return mult + '_' + 'miliardi'
                else:
                    return mult + '_' \
                           + 'miliardi' \
                           + '_' \
                           + self._millions(number % 1000000000)
