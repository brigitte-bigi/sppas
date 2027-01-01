"""
:filename: sppas.ui.swapp.app_tailorphon.models.kept_prons.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Which pronunciations of the extracted tokens are kept.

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


class swappKeptProns(swappChoice):
    """Which pronunciations of the extracted tokens are kept.

    They are the ones which meet the criteria, or all the ones of the tokens.

    :example:
    >>> kept = swappKeptProns("all")
    >>> kept.is_all()
    True

    """

    def __init__(self, chosen: str = ""):
        """Create the choice.

        :param chosen: (str) The pronunciations to keep, empty if nothing is chosen
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is not one of the values

        """
        self.__matching = "matching"
        self.__all = "all"

        _values = (self.__matching, self.__all)
        super(swappKeptProns, self).__init__(_values, chosen)

    # -----------------------------------------------------------------------

    def choose_default(self) -> None:
        """Choose the pronunciations which meet the criteria."""
        self.choose(self.__matching)

    # -----------------------------------------------------------------------

    def is_all(self) -> bool:
        """Return True if all the pronunciations of the tokens are kept (bool)."""
        return self.get_chosen() == self.__all
