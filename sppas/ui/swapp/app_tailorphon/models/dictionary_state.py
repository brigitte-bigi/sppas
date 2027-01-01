"""
:filename: sppas.ui.swapp.app_tailorphon.models.dictionary_state.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The state of a dictionary of the Tailorphon application.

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

from sppas.core.coreutils import sppasTypeError

# ---------------------------------------------------------------------------


class swappDictionaryState:
    """What has to be known of the open dictionary, in addition to its entries.

    The file of a dictionary only has tokens and pronunciations. The application
    needs to know more, from one request to the next one:

        - the file the dictionary is saved in: a dictionary the user created has none
          until it is saved;
        - whether it was changed since it was read or saved: the user is asked
          before unsaved changes are lost;
        - the language it is written for: either one of SPPAS, or a new one the
          user gave the code of;
        - whether its file is one the user imported: this file is never written,
          and another one has to be chosen to save the dictionary.

    A state never changes: get_changed() and get_saved_in() return a new one.

    :example:
    >>> state = swappDictionaryState("/home/me/fra.dict", saved=True, language="fra")
    >>> state.get_changed().is_saved()
    False
    >>> state.is_saved()
    True

    """

    def __init__(self, filename: str, saved: bool, language: str = "", code: str = "", imported: bool = False):
        """Create the state of a dictionary.

        :param filename: (str) The file it was read from or saved in, with its path, empty if it has none
        :param saved: (bool) True if the dictionary is the one of that file
        :param language: (str) The code of a language of SPPAS, empty for a new one
        :param code: (str) The code of a new language, empty for one of SPPAS
        :param imported: (bool) True if that file is the one the dictionary was imported from
        :raises: sppasTypeError: One of them is of a wrong type

        """
        for _value in (filename, language, code):
            if isinstance(_value, str) is False:
                raise sppasTypeError(_value, "str")

        for _value in (saved, imported):
            if isinstance(_value, bool) is False:
                raise sppasTypeError(_value, "bool")

        self.__filename = filename
        self.__saved = saved
        self.__language = language
        self.__code = code
        self.__imported = imported

    # -----------------------------------------------------------------------

    def get_filename(self) -> str:
        """Return the name of the file, with its path, empty if it has none (str)."""
        return self.__filename

    # -----------------------------------------------------------------------

    def is_saved(self) -> bool:
        """Return True if the dictionary is the one of its file (bool)."""
        return self.__saved

    # -----------------------------------------------------------------------

    def is_imported(self) -> bool:
        """Return True if the file is the one the dictionary was imported from (bool)."""
        return self.__imported

    # -----------------------------------------------------------------------

    def get_language(self) -> str:
        """Return the code of the language, a new one or one of SPPAS (str)."""
        if len(self.__code) > 0:
            return self.__code

        return self.__language

    # -----------------------------------------------------------------------

    def get_changed(self) -> swappDictionaryState:
        """Return the state of the dictionary once it is changed (swappDictionaryState)."""
        return swappDictionaryState(self.__filename, False, self.__language, self.__code, self.__imported)

    # -----------------------------------------------------------------------

    def get_saved_in(self, filename: str) -> swappDictionaryState:
        """Return the state of the dictionary once it is saved in a file of its own.

        :param filename: (str) Name of the file, with its path
        :return: (swappDictionaryState)

        """
        # Once it is saved, the dictionary has a file of its own: it is no longer the imported one.
        return swappDictionaryState(filename, True, self.__language, self.__code, False)

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return the state, as a file holds it (dict)."""
        return {"filename": self.__filename, "saved": self.__saved, "language": self.__language,
                "code": self.__code, "imported": self.__imported}

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(data: dict) -> swappDictionaryState:
        """Return the state a file holds.

        :param data: (dict) As serialize() returns it
        :raises: KeyError: An entry is missing
        :return: (swappDictionaryState)

        """
        return swappDictionaryState(data["filename"], data["saved"], data["language"], data["code"], data["imported"])
