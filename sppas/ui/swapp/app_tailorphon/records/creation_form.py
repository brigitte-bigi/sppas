"""
:filename: sppas.ui.swapp.app_tailorphon.records.creation_form.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form to create a dictionary.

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

from ..models.created_source import swappCreatedSource

from .choice_field import swappChoiceField
from .field import swappField

# ---------------------------------------------------------------------------


class swappCreationForm:
    """The form to create a dictionary.

    The user says what it is created from, and the code of its language, which is a new
    one. The languages have a value only when what it is created from requires them.

    """

    def __init__(self):
        """Create the form, empty."""
        self.__source = swappChoiceField("tailorphon_create_choice", swappCreatedSource())
        self.__language = swappField("tailorphon_create_language")
        self.__second_language = swappField("tailorphon_create_second_language")
        self.__code = swappField("tailorphon_create_code")

    # -----------------------------------------------------------------------

    def get_source(self) -> swappChoiceField:
        """Return the field of what the dictionary is created from (swappChoiceField)."""
        return self.__source

    # -----------------------------------------------------------------------

    def get_language(self) -> swappField:
        """Return the field of the language whose dictionary is read (swappField)."""
        return self.__language

    # -----------------------------------------------------------------------

    def get_second_language(self) -> swappField:
        """Return the field of the language whose dictionary is merged with the other one (swappField)."""
        return self.__second_language

    # -----------------------------------------------------------------------

    def get_code(self) -> swappField:
        """Return the field of the code of the new language (swappField)."""
        return self.__code

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in the form with what a page sent.

        :param data: (dict) What a page sent

        """
        for _field in (self.__source, self.__language, self.__second_language, self.__code):
            _field.parse(data)

        self.__code.value = self.__code.value.strip()

        # The page sends the languages even if they are hidden.
        if self.__source.choice.requires_language() is False:
            self.__language.value = ""

        if self.__source.choice.requires_two_languages() is False:
            self.__second_language.value = ""

    # -----------------------------------------------------------------------

    def fill(self, source: str, language: str, second_language: str, code: str) -> None:
        """Fill in the form with what the user gave before they were asked a question.

        :param source: (str) What the dictionary is created from
        :param language: (str) The language whose dictionary is read, empty if none
        :param second_language: (str) The one whose dictionary is merged with it, empty if none
        :param code: (str) The code of the new language

        """
        self.__source.parse({self.__source.name: source})
        self.__language.value = language
        self.__second_language.value = second_language
        self.__code.value = code

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    source = property(get_source, None)
    language = property(get_language, None)
    second_language = property(get_second_language, None)
    code = property(get_code, None)
