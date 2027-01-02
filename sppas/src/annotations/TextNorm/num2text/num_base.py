# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_base.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Base class to convert numbers into words.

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
from sppas.core.coreutils import sppasTypeError
from sppas.src.resources import sppasDictRepl

# ---------------------------------------------------------------------------


class sppasNumBase(object):

    """Base class to convert numbers into words.

    The languages are either of the Asian type, with a word for ten thousand,
    or of the European type.

    """
    ASIAN_TYPED_LANGUAGES = ("yue", "cmn", "jpn", "pcm")
    EUROPEAN_TYPED_LANGUAGES = ("fra", "ita", "eng", "spa", "pol", "por", "vie", "khm", "ben")

    # ---------------------------------------------------------------------------

    def __init__(self, lang: str | None = None, dictionary: sppasDictRepl | None = None) -> None:
        """Create an instance of sppasNumBase.

        :param lang: (str) name of the language, "und" is assigned if it is unknown
        :param dictionary: (sppasDictRepl) The numbers of the language, not required if it is "und"
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: The dictionary is not the one of such a language

        """
        self.languages = ("und", "yue", "cmn", "fra", "ita", "eng", "spa",
                          "khm", "vie", "jpn", "pol", "por", "pcm", "ben")
        self.separator = '_'

        self.__set_lang(lang, dictionary)

    # ---------------------------------------------------------------------------

    def get_lang(self) -> str:
        """Return the current language.

        :return: (str)

        """
        return self.__lang

    # ---------------------------------------------------------------------------

    def set_lang(self, lang: str, dictionary: sppasDictRepl | None = None) -> None:
        """Set the language to a new one and update the dictionary.

        If an error is raised, neither the language nor the dictionary changes.

        :param lang: (str) new language, "und" is assigned if it is unknown
        :param dictionary: (sppasDictRepl) The numbers of the language, not required if it is "und"
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: The dictionary is not the one of such a language

        """
        self.__set_lang(lang, dictionary)

    # ---------------------------------------------------------------------------

    def __set_lang(self, lang: str | None, dictionary: sppasDictRepl | None) -> None:
        """Check then assign the language and its dictionary.

        :param lang: (str) name of the language, "und" is assigned if it is unknown
        :param dictionary: (sppasDictRepl) The numbers of the language, not required if it is "und"
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: The dictionary is not the one of such a language

        """
        self._check_lang(lang, dictionary)

        if lang not in self.languages:
            lang = "und"

        if lang == "und":
            self._lang_dict = sppasDictRepl()
        else:
            self._lang_dict = dictionary
        self.__lang = lang

    # ---------------------------------------------------------------------------

    def _check_lang(self, lang: str | None, dictionary: sppasDictRepl | None) -> None:
        """Raise an exception if the language or its dictionary can't be assigned.

        :param lang: (str) name of the language
        :param dictionary: (sppasDictRepl) The numbers of the language, not required if it is "und"
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: The dictionary is not the one of such a language

        """
        if lang in self.languages and lang != "und":
            if dictionary is None or isinstance(dictionary, sppasDictRepl) is False:
                raise sppasTypeError(dictionary, "sppasDictRepl")

            has_tenth_of_thousand = False
            lang_except = ('vie', 'khm')
            if dictionary.is_key('10000') and lang not in lang_except:
                has_tenth_of_thousand = True

            if has_tenth_of_thousand is True\
                    and lang not in sppasNumBase.ASIAN_TYPED_LANGUAGES:
                raise sppasValueError(dictionary, str(sppasNumBase.ASIAN_TYPED_LANGUAGES))
            elif has_tenth_of_thousand is False\
                    and lang in sppasNumBase.ASIAN_TYPED_LANGUAGES:
                raise sppasValueError(dictionary, str(sppasNumBase.EUROPEAN_TYPED_LANGUAGES))

    # ---------------------------------------------------------------------------

    def _get_lang_dict(self) -> sppasDictRepl:
        """Return the current language dictionary.

        :return: (sppasDictRepl) current language dictionary

        """
        return self._lang_dict

    # ---------------------------------------------------------------------------

    def _units(self, number: int) -> str:
        """Return the "wordified" version of a unit number.

        Returns the word corresponding to the given unit within the current
        language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number == 0:
            return self._lang_dict['0']
        if 0 < number < 10:
            return self._lang_dict[str(number)]

    # ---------------------------------------------------------------------------

    def _tenth(self, number: int) -> str:
        """Return the "wordified" version of a tenth number.

        Returns the word corresponding to the given tenth within the current
        language dictionary

        :param number: (int) number to convert in word
        :return: (str)

        """
        if number < 10:
            return self._units(number)
        else:
            if self._lang_dict.is_key(number):
                return self._lang_dict[str(number)]
            else:
                if self._lang_dict.is_key(int(number/10)*10):
                    if int(str(number)[1:]) == 0:
                        return self._lang_dict[str(number)]
                    else:
                        if self.__lang in sppasNumBase.ASIAN_TYPED_LANGUAGES:
                            return self._lang_dict[str(int(number/10)*10)] \
                                   + self._units(number % 10)
                        else:
                            return self._lang_dict[str(int(number/10)*10)] \
                                   + self.separator \
                                   + self._units(number % 10)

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
        else:
            mult = None
            if int(str(number)[0])*100 != 100:
                mult = self._units(int(number/100))

            if mult is None:
                if int(str(number)[1:]) == 0:
                    return self._lang_dict['100']
                else:
                    if self.__lang in sppasNumBase.ASIAN_TYPED_LANGUAGES:
                        return self._lang_dict['100'] \
                               + self._tenth(number % 100)
                    else:
                        return self._lang_dict['100']\
                               + self.separator \
                               + self._tenth(number % 100)
            else:
                if int(str(number)[1:]) == 0:
                    if self.__lang in sppasNumBase.ASIAN_TYPED_LANGUAGES:
                        return mult + self._lang_dict['100']
                    else:
                        return mult + self.separator\
                               + self._lang_dict['100']
                else:
                    if self.__lang in sppasNumBase.ASIAN_TYPED_LANGUAGES:
                        return mult + self._lang_dict['100']\
                               + self._tenth(number % 100)
                    else:
                        return mult + self.separator\
                               + self._lang_dict['100']\
                               + self.separator\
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
            if number // 1000 != 1:
                mult = self._hundreds(number // 1000)

            if mult is None:
                if int(str(number)[1:]) == 0:
                    if self.__lang in sppasNumBase.ASIAN_TYPED_LANGUAGES:
                        return self._lang_dict['1']\
                               + self._lang_dict['1000']
                    else:
                        return self._lang_dict['1']\
                               + self.separator\
                               + self._lang_dict['1000']
                else:
                    if self.__lang in sppasNumBase.ASIAN_TYPED_LANGUAGES:
                        return self._lang_dict['1']\
                               + self._lang_dict['1000'] \
                               + self._hundreds(number % 1000)
                    else:
                        return self._lang_dict['1']\
                                + self.separator\
                                + self._lang_dict['1000'] \
                                + self.separator\
                                + self._hundreds(number % 1000)
            else:
                if number % 1000 == 0:
                    if self.__lang in sppasNumBase.ASIAN_TYPED_LANGUAGES:
                        return mult + self._lang_dict['1000']
                    else:
                        return mult + self.separator\
                                + self._lang_dict['1000']
                else:
                    if self.__lang in sppasNumBase.ASIAN_TYPED_LANGUAGES:
                        return mult + self._lang_dict['1000'] \
                                + self._hundreds(number % 1000)
                    else:
                        return mult + self.separator\
                                + self._lang_dict['1000'] \
                                + self.separator\
                                + self._hundreds(number % 1000)

    # ---------------------------------------------------------------------------

    def _billions(self, number: int) -> None:
        """Return the "wordified" version of a billion number.

        Returns the word corresponding to the given billion number within the
        current language dictionary

        :param number: (int) number to convert in word
        :raises: NotImplementedError: The method is not overridden
        :return: (str)

        """
        raise NotImplementedError

    # ---------------------------------------------------------------------------

    def convert(self, number: int | str) -> str:
        """Return the whole "wordified" given number.

        Returns the entire number given in parameter in a "wordified" state
        it calls recursively the sub functions within the instance and more
        specifics ones in the sub-classes

        :param number: (int|str) number to convert into word
        :raises: sppasValueError: It is not a positive integer
        :return: (str)

        """
        stringyfied_number = str(number)
        if stringyfied_number.isdigit() is False:
            raise sppasValueError(number, "int")

        res = ''
        if len(stringyfied_number) > 1:
            if stringyfied_number.startswith('0'):
                while '0' == stringyfied_number[0] and len(stringyfied_number) > 1:
                    res += self._lang_dict['0'] + self.separator
                    stringyfied_number = stringyfied_number[1:]

        res += self._billions(int(number))
        return res if res is not None else number
