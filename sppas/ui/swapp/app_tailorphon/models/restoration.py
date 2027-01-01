"""
:filename: sppas.ui.swapp.app_tailorphon.models.restoration.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What is done of the pronunciations of a token to restore.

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


class swappRestoration(swappChoice):
    """What is done when the dictionary has a token to restore, with other pronunciations.

        - to merge the pronunciations of the dictionary and the removed ones;
        - to take the removed ones, which replace the ones of the dictionary;
        - to keep the ones of the dictionary: nothing is restored.

    :example:
    >>> restoration = swappRestoration("merge")
    >>> restoration.is_merge()
    True

    """

    def __init__(self, chosen: str = ""):
        """Create the choice.

        :param chosen: (str) What the user chose, empty if nothing is chosen
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is not one of the values

        """
        self.__merge = "merge"
        self.__take = "take"
        self.__keep = "keep"

        _values = (self.__merge, self.__take, self.__keep)
        super(swappRestoration, self).__init__(_values, chosen)

    # -----------------------------------------------------------------------

    def is_merge(self) -> bool:
        """Return True if the pronunciations are merged (bool)."""
        return self.get_chosen() == self.__merge

    # -----------------------------------------------------------------------

    def is_keep(self) -> bool:
        """Return True if the pronunciations of the dictionary are kept (bool)."""
        return self.get_chosen() == self.__keep
