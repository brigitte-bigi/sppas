# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_asian_lang.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Convert numbers into words for the Asian languages.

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

from sppas.core.coreutils import sppasValueError
from sppas.src.resources import sppasDictRepl

from .num_base import sppasNumBase

# ---------------------------------------------------------------------------


class sppasNumAsianType(sppasNumBase):

    """Convert numbers into words for the Asian languages.

    They have a word for ten thousand.

    """
    NUMBER_LIST = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                   20, 30, 40, 50, 60, 70, 80, 90, 100, 1000, 10000)

    # ---------------------------------------------------------------------------

    def __init__(self, lang: str | None = None, dictionary: sppasDictRepl | None = None) -> None:
        """Create an instance of sppasNumAsianType.

        :param lang: (str) name of the language
        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: Not such a language, or a number is missing from the dictionary

        """
        # The list of the class can be modified when another language is created.
        self.__numbers = sppasNumAsianType.NUMBER_LIST
        super(sppasNumAsianType, self).__init__(lang, dictionary)

    # ---------------------------------------------------------------------------

    def _check_lang(self, lang: str | None, dictionary: sppasDictRepl | None) -> None:
        """Raise an exception if the language or its dictionary can't be assigned.

        :param lang: (str) name of the language
        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: Not such a language, or a number is missing from the dictionary

        """
        if lang not in sppasNumAsianType.ASIAN_TYPED_LANGUAGES:
            raise sppasValueError(lang, str(sppasNumAsianType.ASIAN_TYPED_LANGUAGES))

        super(sppasNumAsianType, self)._check_lang(lang, dictionary)

        for i in self.__numbers:
            if dictionary.is_unk(str(i)) is True:
                raise sppasValueError(dictionary, str(i))

    # ---------------------------------------------------------------------------

    def _tenth_of_thousands(self, number: int) -> str:
        """Return the "wordified" version of a tenth of a thousand number.

        Returns the word corresponding to the given tenth of a thousand number
        within the current language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 10000:
            return self._thousands(number)
        else:
            mult = None
            if int(number/10000)*10000 != 10000:
                mult = self._thousands(int(number/10000))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1'] \
                           + self._lang_dict['10000']
                else:
                    return self._lang_dict['1'] \
                           + self._lang_dict['10000'] \
                           + self._thousands(number % 10000)
            else:
                if number % 10000 == 0:
                    return mult + self._lang_dict['10000']
                else:
                    return mult + self._lang_dict['10000'] \
                           + self._thousands(number % 10000)

    # ---------------------------------------------------------------------------

    def _billions(self, number: int) -> str:
        """Return the "wordified" version of a hundred of millions number.

        The Asian languages do not count in billions: they have a word for a
        hundred of millions.

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 100000000:
            return self._tenth_of_thousands(number)
        else:
            mult = None
            if number // 100000000 != 1:
                mult = self._tenth_of_thousands(number // 100000000)

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1'] \
                           + self._lang_dict['100000000']
                else:
                    return self._lang_dict['1'] \
                           + self._lang_dict['100000000'] \
                           + self._tenth_of_thousands(number % 100000000)
            else:
                if number % 100000000 == 0:
                    return mult + self._lang_dict['100000000']
                else:
                    return mult + self._lang_dict['100000000'] \
                            + self._tenth_of_thousands(number % 100000000)
