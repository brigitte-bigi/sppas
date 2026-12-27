"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_searchtask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The task which searches in the dictionary of the Tailorphon application.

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

from ..model.searches.tailorphon_basesearch import swappBaseSearch
from ..model.searches.tailorphon_searches import swappSearches
from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_refusedaction import swappRefusedAction

from .tailorphon_basetask import swappBaseTask
from .tailorphon_foundresults import swappFoundResults

# ---------------------------------------------------------------------------


class swappSearchTask(swappBaseTask):
    """Search in the dictionary: at once, or in a process when it is long."""

    FAILURE = swappFailures.NOT_READ

    def _do(self) -> None:
        """Override. Search in the dictionary, or start the process of the search.

        :raises: swappRefusedAction: The search can't be done
        :raises: IOError: The dictionary cannot be read

        """
        _search = self.__get_search()
        _search.test(self._model)
        if _search.is_long() is True:
            self._start(self._model.perform, (_search,), _search.get_text())
        else:
            swappFoundResults(self._record, self._model).show(_search, self._model.find(_search))

    # -----------------------------------------------------------------------

    def _end(self) -> None:
        """Override. Put in the record what the process of the search found.

        :raises: swappRefusedAction: The last result is not the one of this search, or it can't be read

        """
        if swappFoundResults(self._record, self._model).show_last(self.__get_search()) is False:
            raise swappRefusedAction(swappFailures().get_text(swappFailures.NOT_PERFORMED))

    # -----------------------------------------------------------------------

    def __get_search(self) -> swappBaseSearch:
        """Return the search the user asked for (swappBaseSearch)."""
        return swappSearches.create(self._record.get_task(), self._record.get_given())
