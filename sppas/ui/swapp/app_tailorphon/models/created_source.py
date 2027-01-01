"""
:filename: sppas.ui.swapp.app_tailorphon.models.created_source.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What a dictionary is created from.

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

from .choice import swappChoice

# ---------------------------------------------------------------------------


class swappCreatedSource(swappChoice):
    """What a dictionary is created from.

    It is nothing, the fillers of SPPAS, the dictionary of one of its languages, or the
    dictionaries of two of them, which are merged.

    :example:
    >>> source = swappCreatedSource("two_languages")
    >>> source.requires_language()
    True
    >>> source.requires_two_languages()
    True

    """

    def __init__(self, chosen: str = ""):
        """Create the choice.

        :param chosen: (str) What the dictionary is created from, empty if nothing is chosen
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is not one of the values

        """
        self.__empty = "empty"
        self.__fillers = "fillers"
        self.__language = "language"
        self.__two_languages = "two_languages"

        _values = (self.__empty, self.__fillers, self.__language, self.__two_languages)
        super(swappCreatedSource, self).__init__(_values, chosen)

    # -----------------------------------------------------------------------

    def is_fillers(self) -> bool:
        """Return True if the dictionary is created with the fillers (bool)."""
        return self.get_chosen() == self.__fillers

    # -----------------------------------------------------------------------

    def requires_language(self) -> bool:
        """Return True if the dictionary of one language at least is read (bool)."""
        return self.get_chosen() in (self.__language, self.__two_languages)

    # -----------------------------------------------------------------------

    def requires_two_languages(self) -> bool:
        """Return True if the dictionaries of two languages are merged (bool)."""
        return self.get_chosen() == self.__two_languages

    # -----------------------------------------------------------------------

    def set_provided(self, fillers: bool, nb_languages: int) -> None:
        """Disable what requires more than what SPPAS provides.

        :param fillers: (bool) SPPAS provides the fillers
        :param nb_languages: (int) The number of languages SPPAS provides a dictionary for

        """
        if fillers is False:
            self.disable(self.__fillers)

        if nb_languages < 1:
            self.disable(self.__language)

        if nb_languages < 2:
            self.disable(self.__two_languages)
