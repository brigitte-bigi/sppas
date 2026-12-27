"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_saveastask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The task which saves an imported dictionary of the Tailorphon application.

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

from ..types.tailorphon_failures import swappFailures

from .tailorphon_display import swappDictionaryDisplay
from .tailorphon_writingtask import swappWritingTask

# ---------------------------------------------------------------------------


class swappSaveAsTask(swappWritingTask):
    """Save an imported dictionary in the file the user gives, which is then the one being edited."""

    FAILURE = swappFailures.NOT_SAVED

    def _do(self) -> None:
        """Override. Save the dictionary, unless it already has a file of its own.

        :raises: swappRefusedAction, swappExistingFile: Nothing can be written in the file the user gave
        :raises: IOError: The dictionary cannot be read or saved

        """
        if self._model.read_state().is_imported() is False:
            return

        self._test_file()
        self._show_written(self._model.save_as(self._record.get_path(), self._record.get_name()))
        swappDictionaryDisplay(self._record, self._model).show_state()
