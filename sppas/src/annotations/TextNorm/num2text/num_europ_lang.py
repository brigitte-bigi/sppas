# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_europ_lang.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Convert numbers into words for the European languages.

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

from sppas.core.coreutils import sppasValueError

from .num_base import sppasNumBase

# ---------------------------------------------------------------------------


class sppasNumEuropeanType(sppasNumBase):
    """Convert numbers into words for the European languages.

    :author:       Brigitte Bigi
    :contributor:  Barthélémy Drabczuk
    :organization: Laboratoire Parole et Langage, Aix-en-Provence, France
    :contact:      contact@sppas.org
    :license:      AGPL, v3
    :copyright:    Copyright (C) 2011-2026  Brigitte Bigi, CNRS

    """

    NUMBER_LIST = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                   11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
                   30, 40, 50, 60, 70, 80, 90, 100, 1000, 1000000, 1000000000)

    # ---------------------------------------------------------------------------

    def __init__(self, lang=None, dictionary=None):
        """Return an instance of sppasNumEuropeanType.

        :param lang: (str) name of the language
        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: Not such a language, or a number is missing from the dictionary

        """
        # The list of the class can be modified when another language is created.
        self.__numbers = sppasNumEuropeanType.NUMBER_LIST
        super(sppasNumEuropeanType, self).__init__(lang, dictionary)

    # ---------------------------------------------------------------------------

    def _check_lang(self, lang, dictionary):
        """Raise an exception if the language or its dictionary can't be assigned.

        :param lang: (str) name of the language
        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: Not such a language, or a number is missing from the dictionary

        """
        if lang not in sppasNumEuropeanType.EUROPEAN_TYPED_LANGUAGES:
            raise sppasValueError(lang, str(sppasNumEuropeanType.EUROPEAN_TYPED_LANGUAGES))

        super(sppasNumEuropeanType, self)._check_lang(lang, dictionary)

        for i in self.__numbers:
            if dictionary.is_unk(str(i)) is True:
                raise sppasValueError(dictionary, str(i))

    # ---------------------------------------------------------------------------

    def _millions(self, number):
        """Return the "wordified" version of a million number.

        Returns the word corresponding to the given million number within the
        current language dictionary

        :param number: (int) number to convert in word
        :returns: (str)

        """
        if number < 1000000:
            return self._thousands(number)
        else:
            mult = None
            if int(number/1000000)*1000000 != 1000000:
                mult = self._hundreds(int(number/1000000))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1'] + self.separator\
                           + self._lang_dict['1000000']
                else:
                    return self._lang_dict['1'] + self.separator \
                            + self._lang_dict['1000000'] + self.separator \
                            + self._thousands(number % 1000000)
            else:
                if int(str(number)[1:]) == 0:
                    return mult + self.separator \
                           + self._lang_dict['1000000']
                else:
                    return mult + self.separator \
                           + self._lang_dict['1000000'] + self.separator \
                           + self._thousands(number % 1000000)

    # ---------------------------------------------------------------------------

    def _billions(self, number):
        """Return the "wordified" version of a billion number.

        Returns the word corresponding to the given billion number within the
        current language dictionary

        :param number: (int) number to convert in word
        :returns: (str)

        """
        if number < 1000000000:
            return self._millions(number)
        elif number > 1000000000000:
            return None
        else:
            mult = None
            if int(number/1000000000)*1000000000 != 1000000000:
                mult = self._hundreds(int(number/1000000000))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['1'] + self.separator\
                            + self._lang_dict['1000000000']
                else:
                    return self._lang_dict['1'] + self.separator\
                            + self._lang_dict['1000000000'] + self.separator \
                            + self._millions(number % 1000000000)
            else:
                if int(str(number)[1:]) == 0:
                    return mult + self.separator \
                            + self._lang_dict['1000000000']
                else:
                    return mult + self.separator \
                            + self._lang_dict['1000000000'] + self.separator \
                            + self._millions(number % 1000000000)
