"""
:filename: sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_distribution.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The computation of a distribution of the Tailorphon application.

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

from sppas.ui import _

from ...types.tailorphon_refusedaction import swappRefusedAction
from ...types.tailorphon_tasks import swappTasks
from ...types.tailorphon_units import swappUnits

from .tailorphon_basesearch import swappBaseSearch

# ---------------------------------------------------------------------------

MSG_WRONG_N = _("n has to be an integer, and at least 1.")

# ---------------------------------------------------------------------------


class swappDistributionSearch(swappBaseSearch):
    """Compute the distribution of the n-grams of a unit."""

    NAME = swappTasks.DISTRIBUTION
    MESSAGE = _("Computing the distribution")
    TITLE = _("The distribution")

    def __init__(self, n: int, unit: str):
        """Create the computation of a distribution.

        :param n: (int) The n of the n-grams
        :param unit: (str) Their unit, one of swappUnits

        """
        self.__n = n
        self.__unit = unit

    # -----------------------------------------------------------------------

    @classmethod
    def parse(cls, given: dict) -> swappDistributionSearch:
        """Override. Return the search of the given strings.

        :param given: (dict) As get_given() returns it
        :return: (swappDistributionSearch)

        """
        _n = 0
        if given.get("n", "").isdecimal() is True:
            _n = int(given["n"])

        return cls(_n, given.get("unit", ""))

    # -----------------------------------------------------------------------

    def get_given(self) -> dict:
        """Override. Return n and the unit (dict)."""
        return {"n": str(self.__n), "unit": self.__unit}

    # -----------------------------------------------------------------------

    def _get_given_texts(self) -> list:
        """Override. Return n and the unit in words (list of str)."""
        return [_("n") + " = " + str(self.__n), swappUnits().get_text(self.__unit)]

    # -----------------------------------------------------------------------

    def get_columns(self) -> tuple:
        """Override. Return the names of the columns of the result (tuple of str)."""
        return _("N-gram"), _("Occurrences")

    # -----------------------------------------------------------------------

    def test(self, model) -> None:
        """Override. Raise an exception if the distribution can't be computed.

        The dictionary is read only for a unit which requires that it is
        syllabified.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :raises: swappRefusedAction: Its text says why, and is empty when the page can't ask for it

        """
        _units = swappUnits()
        if self.__unit not in _units:
            raise swappRefusedAction("")
        if _units.requires_syllables(self.__unit) is True and model.is_syllabified() is False:
            raise swappRefusedAction("")
        if self.__n < 1:
            raise swappRefusedAction(MSG_WRONG_N)

    # -----------------------------------------------------------------------

    def _get_rows(self, model) -> list:
        """Override. Return an n-gram and its number of occurrences each.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :return: (list of tuple)

        """
        _found = model.get_distribution(self.__n, self.__unit)
        return [(_ngram, str(_occurrences)) for _ngram, _occurrences in _found]
