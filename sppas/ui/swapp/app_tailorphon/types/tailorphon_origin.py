"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_origin.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The origin of a dictionary of the Tailorphon application.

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

from sppas.core.coreutils import sppasTypeError

# ---------------------------------------------------------------------------


class swappDictionaryOrigin:
    """What the user says of the dictionary to open, to import or to create.

    What it comes from, and the language it is written for: one of SPPAS, or a
    new one, with its code. A dictionary to create is written for a new
    language, and can be created from the one of a language of SPPAS.

    """

    def __init__(self, source: str = "", language: str = "", code: str = "", new_language: bool = False):
        """Create the origin of a dictionary.

        :param source: (str) What is imported, or what the dictionary is created from, empty for one of SPPAS
        :param language: (str) The code of a language of SPPAS, empty if none
        :param code: (str) The code of a new language, empty if none
        :param new_language: (bool) The language is a new one, even if its code is missing
        :raises: sppasTypeError: One of them is of a wrong type

        """
        for _value in (source, language, code):
            if isinstance(_value, str) is False:
                raise sppasTypeError(_value, "str")
        if isinstance(new_language, bool) is False:
            raise sppasTypeError(new_language, "bool")

        self.__source = source
        self.__language = language
        self.__code = code
        self.__new_language = new_language

    # -----------------------------------------------------------------------

    def get_source(self) -> str:
        """Return what is imported, or what the dictionary is created from, empty if none (str)."""
        return self.__source

    # -----------------------------------------------------------------------

    def get_language(self) -> str:
        """Return the code of the language of SPPAS, empty if none (str)."""
        return self.__language

    # -----------------------------------------------------------------------

    def get_code(self) -> str:
        """Return the code of the new language, empty if none (str)."""
        return self.__code

    # -----------------------------------------------------------------------

    def is_new_language(self) -> bool:
        """Return True if the language is a new one, even if its code is missing (bool)."""
        return self.__new_language

    # -----------------------------------------------------------------------

    def has_language(self) -> bool:
        """Return True if the user gave a language, or the code of a new one (bool)."""
        return len(self.__language) > 0 or len(self.__code) > 0
