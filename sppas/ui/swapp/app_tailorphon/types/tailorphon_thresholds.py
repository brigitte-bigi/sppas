"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_thresholds.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The thresholds of the suspicious pronunciations of the Tailorphon application.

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

from sppas.src.analysis import sppasDictPronStats
from sppas.src.analysis.dictpronstats import FAR_MORE
from sppas.src.analysis.dictpronstats import FEWER
from sppas.src.analysis.dictpronstats import MORE
from sppas.ui import _

from .tailorphon_enumeration import swappEnumeration

# ---------------------------------------------------------------------------


class swappThresholds(swappEnumeration):
    """The thresholds a pronunciation is suspicious with, and their values.

    Their names and their default values are the ones of sppasDictPronStats.

    """

    def __init__(self, values: dict | None = None):
        """Create the thresholds.

        :param values: (dict | None) The value of each one, as the user wrote it, None for the default ones

        """
        super(swappThresholds, self).__init__({
            FEWER: _("Fewer phonemes than characters, times"),
            MORE: _("More phonemes than characters, times"),
            FAR_MORE: _("More phonemes than characters, second level, times")
        })
        if values is None:
            values = sppasDictPronStats.get_default_thresholds()

        self.__values = dict()
        for _name in self:
            try:
                self.__values[_name] = float(values.get(_name, ""))
            except ValueError:
                continue

    # -----------------------------------------------------------------------

    def is_complete(self) -> bool:
        """Return True if every threshold is a number (bool)."""
        return len(self.__values) == len(self.get_names())

    # -----------------------------------------------------------------------

    def get_value(self, name: str) -> float:
        """Return the value of a threshold.

        :param name: (str) A threshold
        :raises: KeyError: Unknown threshold, or its value is not a number
        :return: (float)

        """
        return self.__values[name]

    # -----------------------------------------------------------------------

    def get_values(self) -> dict:
        """Return the values of the thresholds, as sppasDictPronStats expects them.

        :return: (dict) key=threshold, value=float

        """
        return dict(self.__values)

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return the values of the thresholds as strings (dict)."""
        return {_name: str(self.__values[_name]) for _name in self.__values}
