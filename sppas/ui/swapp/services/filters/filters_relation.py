"""
:filename: sppas.ui.swapp.services.filters.filters_relation.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: One chosen time relation, with its own options.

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

from .filters_choices import ANY_LENGTH
from .filters_choices import LENGTH
from .filters_choices import MAX_DELAY
from .filters_choices import OVERLAP_MIN
from .filters_choices import PERCENT
from .filters_choices import swappFilterChoices

# ---------------------------------------------------------------------------


class swappFilterRelation:
    """A time relation the user chose, with its own options.

    It holds what was given, as it was given: whether its options can be used
    is not said here. An option the relation does not have is ignored. It
    can't be modified.

    """

    def __init__(self, name: str, options: dict | None = None):
        """Create a relation.

        :param name: (str) The time relation
        :param options: (dict) The options which were set. The other ones have their starting value.

        """
        self.__name = str(name)
        self.__options = swappFilterChoices().get_options(self.__name)
        if options is not None:
            for _option in self.__options:
                if _option in options:
                    self.__options[_option] = options[_option]

    # -----------------------------------------------------------------------
    # Getters
    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the relation (str)."""
        return self.__name

    def get_options(self) -> dict:
        """Return the options the relation has, and only them (dict)."""
        return dict(self.__options)

    def get_max_delay(self) -> str:
        """Return the maximum delay, empty if the relation has none (str)."""
        return str(self.__options.get(MAX_DELAY, ""))

    def get_overlap_min(self) -> str:
        """Return the minimum overlap, empty if the relation has none (str)."""
        return str(self.__options.get(OVERLAP_MIN, ""))

    def get_percent(self) -> bool:
        """Return True if the minimum overlap is a percentage (bool)."""
        return self.__options.get(PERCENT, False) is True

    def get_length(self) -> str:
        """Return the compared length (str)."""
        return str(self.__options.get(LENGTH, ANY_LENGTH))

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    name = property(get_name, None)
    max_delay = property(get_max_delay, None)
    overlap_min = property(get_overlap_min, None)
    percent = property(get_percent, None)
    length = property(get_length, None)
