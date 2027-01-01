"""
:filename: sppas.ui.swapp.app_tailorphon.models.threshold_params.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The thresholds a search is given.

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

from sppas.src.analysis import sppasDictPronStats

from .search_params import swappSearchParams

# ---------------------------------------------------------------------------

class swappThresholdParams(swappSearchParams):
    """The thresholds a pronunciation is suspicious with.

    Their names are the ones of sppasDictPronStats. Only the ones which are a number are
    held: the others are missing, and the search is refused.

    :example:
    >>> params = swappThresholdParams()
    >>> params.parse({"fewer": "0.5", "more": "a"})
    >>> params.thresholds
    {"fewer": 0.5}
    >>> params.is_complete()
    False

    """

    def __init__(self):
        """Create it without any threshold."""
        self.__names = tuple(sppasDictPronStats.get_default_thresholds())
        self.__thresholds = dict()

    # -----------------------------------------------------------------------

    def get_thresholds(self) -> dict:
        """Return the thresholds which are a number (dict), key=threshold, value=float."""
        return dict(self.__thresholds)

    # -----------------------------------------------------------------------

    def is_complete(self) -> bool:
        """Return True if every threshold is a number (bool)."""
        return len(self.__thresholds) == len(self.__names)

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Override. Return the thresholds (dict)."""
        return {_name: str(self.__thresholds[_name]) for _name in self.__thresholds}

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Override. Fill in the thresholds which are a number.

        :param data: (dict) As serialize() returns it, whatever else it has

        """
        self.__thresholds = dict()
        for _name in self.__names:
            try:
                self.__thresholds[_name] = float(data.get(_name, ""))
            except ValueError:
                continue

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    thresholds = property(get_thresholds, None)
