"""
:filename: sppas.ui.swapp.app_tailorphon.models.syllables.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The syllables of a dictionary of the Tailorphon application.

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

from __future__ import annotations

from sppas.core.coreutils import sppasTypeError

# ---------------------------------------------------------------------------


class swappSyllables:
    """The syllables of the pronunciations of the dictionary.

    Only the boundaries are stored: for each syllable, the index of its first
    phoneme and the index of its last one. The syllables are written from the
    pronunciation when they are displayed. The language whose rules were applied is
    stored too, because the classes of the phonemes depend on these rules.

    A pronunciation can be there with an empty list: it was syllabified, but it has
    no syllable, because it has no vowel. It is not the same as a pronunciation which
    was not syllabified: has() makes the difference.

    :example:
    >>> syllables = swappSyllables("fra")
    >>> syllables.add("petit", "p-@-t-i", [[0, 1], [2, 3]])
    >>> syllables.add("pst", "p-s-t", [])
    >>> syllables.get("petit", "p-@-t-i")
    [[0, 1], [2, 3]]
    >>> syllables.has("pst", "p-s-t")
    True
    >>> syllables.has("petit", "p-t-i")
    False

    """

    def __init__(self, language: str = ""):
        """Create the syllables of a dictionary, with none in it.

        :param language: (str) The language whose rules are applied, empty when the dictionary is not syllabified
        :raises: sppasTypeError: The given language is not a string

        """
        if isinstance(language, str) is False:
            raise sppasTypeError(language, "str")

        self.__language = language
        self.__boundaries = dict()

    # -----------------------------------------------------------------------

    def get_language(self) -> str:
        """Return the language whose rules were applied, empty if none (str)."""
        return self.__language

    # -----------------------------------------------------------------------

    def add(self, token: str, pronunciation: str, boundaries: list) -> None:
        """Add the syllables of a pronunciation.

        :param token: (str) A token of the dictionary
        :param pronunciation: (str) One of its pronunciations
        :param boundaries: (list) The indexes of the first and of the last phoneme of each syllable
        :raises: sppasTypeError: One of them is of a wrong type

        """
        for _value in (token, pronunciation):
            if isinstance(_value, str) is False:
                raise sppasTypeError(_value, "str")

        if isinstance(boundaries, list) is False:
            raise sppasTypeError(boundaries, "list")

        if token not in self.__boundaries:
            self.__boundaries[token] = dict()

        self.__boundaries[token][pronunciation] = boundaries

    # -----------------------------------------------------------------------

    def has(self, token: str, pronunciation: str) -> bool:
        """Return True if a pronunciation was syllabified.

        :param token: (str) A token of the dictionary
        :param pronunciation: (str) One of its pronunciations
        :return: (bool)

        """
        return token in self.__boundaries and pronunciation in self.__boundaries[token]

    # -----------------------------------------------------------------------

    def get(self, token: str, pronunciation: str) -> list:
        """Return the syllables of a pronunciation.

        :param token: (str) A token of the dictionary
        :param pronunciation: (str) One of its pronunciations
        :return: (list) The indexes of the first and of the last phoneme of each syllable, empty if there is none

        """
        if self.has(token, pronunciation) is False:
            return list()

        return self.__boundaries[token][pronunciation]

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return the syllables, as a file holds them (dict)."""
        return {"language": self.__language, "syllables": self.__boundaries}

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(data: dict) -> swappSyllables:
        """Return the syllables a file holds.

        :param data: (dict) As serialize() returns it
        :raises: KeyError: An entry is missing
        :return: (swappSyllables)

        """
        _syllables = swappSyllables(data["language"])
        for _token in data["syllables"]:
            for _pronunciation in data["syllables"][_token]:
                _syllables.add(_token, _pronunciation, data["syllables"][_token][_pronunciation])

        return _syllables
