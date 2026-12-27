"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_savetask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The task which saves the dictionary of the Tailorphon application.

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
import os

from sppas.ui import _

from ...swapp_core.swappsg import swapp_settings

from ..types.tailorphon_answers import swappAnswers
from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_shown import swappShown
from ..types.tailorphon_tasks import swappTasks

from .tailorphon_display import swappDictionaryDisplay
from .tailorphon_writingtask import swappWritingTask

# ---------------------------------------------------------------------------

MSG_REPLACE_REFERENCE = _("{:s} is a dictionary of SPPAS. Do you want to replace it?")

# ---------------------------------------------------------------------------


class swappSaveTask(swappWritingTask):
    """Save the dictionary in its file.

    The file it was imported from is never written: the form which asks for
    another one is shown instead. A dictionary of SPPAS is replaced once the
    user has answered yes.

    """

    FAILURE = swappFailures.NOT_SAVED

    def _do(self) -> None:
        """Override. Save the dictionary, or show what is asked before.

        :raises: IOError: The dictionary cannot be read or saved

        """
        if self._model.read_state().is_imported() is True:
            self._record.show(swappShown.FORM, swappTasks.SAVE_AS)
        elif self.__can_replace() is True:
            self._show_written(self._model.save())
            swappDictionaryDisplay(self._record, self._model).show_state()

    # -----------------------------------------------------------------------

    def __can_replace(self) -> bool:
        """Return True if the dictionary can be saved in its file.

        When it is the one of a dictionary of SPPAS, the user is asked first,
        and nothing is saved without a yes. Online, no file is replaced.

        :raises: IOError: The state of the dictionary cannot be read
        :return: (bool)

        """
        if swapp_settings.served_locally is False or self._record.get_answer() == swappAnswers.YES:
            return True
        if self._record.get_answer() == swappAnswers.NO:
            return False

        _filename = self._model.read_state().get_filename()
        if self.__is_reference(_filename) is False:
            return True

        self._record.show(swappShown.QUESTION, MSG_REPLACE_REFERENCE.format(os.path.basename(_filename)))
        return False

    # -----------------------------------------------------------------------

    def __is_reference(self, filename: str) -> bool:
        """Return True if a file is the one of a dictionary of SPPAS, whatever the language.

        :param filename: (str) Name of the file, with its path
        :return: (bool) False if the file is no longer there

        """
        if os.path.exists(filename) is False:
            return False

        for _language in self._model.get_langlist():
            if os.path.samefile(filename, self._model.get_langresource(_language)) is True:
                return True

        return False
