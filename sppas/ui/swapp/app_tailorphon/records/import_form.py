"""
:filename: sppas.ui.swapp.app_tailorphon.records.import_form.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form to import a dictionary.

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

from ..models.imported_source import swappImportedSource
from ..models.language_origin import swappLanguageOrigin

from .choice_field import swappChoiceField
from .field import swappField

# ---------------------------------------------------------------------------


class swappImportForm:
    """The form to import a dictionary.

    The user says what is imported, and the language the dictionary is written for: it is
    one of SPPAS, or a new one with its code. Only one of these two fields has a value.

    """

    def __init__(self):
        """Create the form, empty, for a language of SPPAS."""
        self.__source = swappChoiceField("tailorphon_import_source", swappImportedSource())
        self.__origin = swappChoiceField("tailorphon_import_choice", swappLanguageOrigin())
        self.__language = swappField("tailorphon_import_language")
        self.__code = swappField("tailorphon_import_code")

        self.__origin.choice.choose_default()

    # -----------------------------------------------------------------------

    def get_source(self) -> swappChoiceField:
        """Return the field of what is imported (swappChoiceField)."""
        return self.__source

    # -----------------------------------------------------------------------

    def get_origin(self) -> swappChoiceField:
        """Return the field which says whether the language is a new one (swappChoiceField)."""
        return self.__origin

    # -----------------------------------------------------------------------

    def get_language(self) -> swappField:
        """Return the field of the language of SPPAS (swappField)."""
        return self.__language

    # -----------------------------------------------------------------------

    def get_code(self) -> swappField:
        """Return the field of the code of a new language (swappField)."""
        return self.__code

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in the form with what a page sent.

        :param data: (dict) What a page sent

        """
        for _field in (self.__source, self.__origin, self.__language, self.__code):
            _field.parse(data)

        # The page sends the two fields: only the one of the choice is kept.
        if self.__origin.choice.is_new() is True:
            self.__language.value = ""
            self.__code.value = self.__code.value.strip()
        else:
            self.__origin.choice.choose_default()
            self.__code.value = ""

    # -----------------------------------------------------------------------

    def fill(self, source: str, language: str, code: str | None) -> None:
        """Fill in the form with what the user gave before they were asked a question.

        :param source: (str) What is imported
        :param language: (str) The language of SPPAS, empty for a new one
        :param code: (str|None) The code of a new language, None if it is one of SPPAS

        """
        self.__source.parse({self.__source.name: source})
        self.__language.value = language

        if code is not None:
            self.__origin.choice.choose_new()
            self.__code.value = code

    # -----------------------------------------------------------------------

    def get_new_code(self) -> str | None:
        """Return the code of the new language, None if the language is one of SPPAS (str|None)."""
        if self.__origin.choice.is_new() is True:
            return self.__code.value

        return None

    # -----------------------------------------------------------------------

    def has_language(self) -> bool:
        """Return True if the user gave a language, or the code of a new one (bool)."""
        return len(self.__language.value) > 0 or len(self.__code.value) > 0

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    source = property(get_source, None)
    origin = property(get_origin, None)
    language = property(get_language, None)
    code = property(get_code, None)
