"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_saveresulttask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The task which saves a result of the Tailorphon application.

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

from ..model.searches.tailorphon_basesearch import swappBaseSearch
from ..model.searches.tailorphon_searches import swappSearches
from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_refusedaction import swappRefusedAction

from .tailorphon_foundresults import swappFoundResults
from .tailorphon_writingtask import swappWritingTask

# ---------------------------------------------------------------------------

MSG_SAVE_RESULT = _("Save the result")

# ---------------------------------------------------------------------------


class swappSaveResultTask(swappWritingTask):
    """Save the result the user sees in the file they give.

    The result is the one of the search the dialog transmits, and no other.
    The minimal pairs which were only counted are found again, in a process.

    """

    FAILURE = swappFailures.RESULT_NOT_SAVED

    def download(self) -> None:
        """Override. Put in the record the file to download, and the result it was written with."""
        super().download()
        if len(self._record.get_result_task()) > 0:
            swappFoundResults(self._record, self._model).show_last(self.__get_search())

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Save the result, or start the process which finds the minimal pairs again.

        :raises: swappRefusedAction, swappRefusedFile: Nothing can be written in the file the user gave
        :raises: Exception: The result cannot be read or saved

        """
        self._test_file()
        _search = self.__get_search()
        _path = self._record.get_path()
        _name = self._record.get_name()
        _result = self._model.read_result()
        if _search.has_found(_result) is True and _result.is_counted() is True:
            if self._model.accepts_size(_result.get_size()) is False:
                raise swappRefusedAction(swappFailures().get_text(swappFailures.TOO_MANY_PAIRS))
            self._start(self._model.export_minimal_pairs, (_search, _path, _name), MSG_SAVE_RESULT)
        else:
            self._show_written(self._model.export_result(_search, _path, _name))

    # -----------------------------------------------------------------------

    def _end(self) -> None:
        """Override. Put in the record the file the process wrote, once it is given back.

        :raises: Exception: The result or its file cannot be read

        """
        _filename = self._model.read_result().get_filename()
        self._model.give_back(_filename)
        self._show_written(_filename)

    # -----------------------------------------------------------------------

    def __get_search(self) -> swappBaseSearch:
        """Return the search whose result is saved.

        :raises: sppasKeyError: The page did not send the one of a search
        :return: (swappBaseSearch)

        """
        return swappSearches.create(self._record.get_result_task(), self._record.get_result_given())
