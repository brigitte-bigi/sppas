"""
:filename: sppas.ui.swapp.app_tailorphon.models.language_origin.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Whether the language of an imported dictionary is a new one.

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


class swappLanguageOrigin(swappChoice):
    """Whether the language of an imported dictionary is one of SPPAS, or a new one.

    :example:
    >>> origin = swappLanguageOrigin("new")
    >>> origin.is_new()
    True

    """

    def __init__(self, chosen: str = ""):
        """Create the choice.

        :param chosen: (str) The origin of the language, empty if nothing is chosen
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is not one of the values

        """
        self.__sppas = "sppas"
        self.__new = "new"

        _values = (self.__sppas, self.__new)
        super(swappLanguageOrigin, self).__init__(_values, chosen)

    # -----------------------------------------------------------------------

    def choose_default(self) -> None:
        """Choose a language of SPPAS."""
        self.choose(self.__sppas)

    # -----------------------------------------------------------------------

    def choose_new(self) -> None:
        """Choose a new language."""
        self.choose(self.__new)

    # -----------------------------------------------------------------------

    def is_new(self) -> bool:
        """Return True if the language is a new one (bool)."""
        return self.get_chosen() == self.__new
