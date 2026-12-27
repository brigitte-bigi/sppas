"""
:filename: sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_searches.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The list of the searches of the Tailorphon application.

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

from sppas.core.coreutils import sppasKeyError

from .tailorphon_basesearch import swappBaseSearch
from .tailorphon_distribution import swappDistributionSearch
from .tailorphon_extraction import swappExtractionSearch
from .tailorphon_homophones import swappHomophonesSearch
from .tailorphon_lookup import swappLookUpSearch
from .tailorphon_minimalpairs import swappMinimalPairsSearch
from .tailorphon_orthographic import swappOrthographicSearch
from .tailorphon_pronunciation import swappPronunciationSearch
from .tailorphon_suspicious import swappSuspiciousSearch

# ---------------------------------------------------------------------------


class swappSearches:
    """The searches, by their task."""

    __CLASSES = (swappLookUpSearch, swappExtractionSearch, swappDistributionSearch, swappHomophonesSearch,
                 swappMinimalPairsSearch, swappOrthographicSearch, swappPronunciationSearch, swappSuspiciousSearch)

    @staticmethod
    def get_names() -> list:
        """Return the tasks of the searches (list of str)."""
        return [_class.NAME for _class in swappSearches.__CLASSES]

    # -----------------------------------------------------------------------

    @staticmethod
    def create(name: str, given: dict) -> swappBaseSearch:
        """Return a search.

        :param name: (str) The task of the search
        :param given: (dict) What it is given, as strings
        :raises: sppasKeyError: The task is not the one of a search
        :return: (swappBaseSearch)

        """
        for _class in swappSearches.__CLASSES:
            if _class.NAME == name:
                return _class.parse(given)

        raise sppasKeyError("search", name)
