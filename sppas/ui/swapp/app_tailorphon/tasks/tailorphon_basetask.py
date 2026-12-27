"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_basetask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The base class of a task of the Tailorphon application.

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
import logging

from ...services.process import swappProcess

from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord
from ..types.tailorphon_events import swappEvents
from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_refusedaction import swappRefusedAction
from ..types.tailorphon_refusedfile import swappRefusedFile
from ..types.tailorphon_runningprocess import swappRunningProcess
from ..types.tailorphon_shown import swappShown

from .tailorphon_relevance import swappRelevance

# ---------------------------------------------------------------------------


class swappBaseTask:
    """A task the user asks for: what it does, and what it puts in the record.

    Each task derives from this class. This one does nothing: it is the one of
    the tasks which are not written yet.

    """

    # Why the task failed, when what was raised does not say it: one of swappFailures.
    FAILURE = swappFailures.NOT_PERFORMED

    # The event the page sends once the process of the task has ended, one of swappEvents.
    EVENT = swappEvents.CHANGE

    # The action of the menu whose form stays when the process of the task failed, one of swappTasks.
    MENU = ""

    def __init__(self, record: swappTailorphonRecord, model: swappTailorphonModel):
        """Create a task.

        :param record: (swappTailorphonRecord) What the request holds
        :param model: (swappTailorphonModel) The model, which has the dictionary

        """
        self._record = record
        self._model = model

    # -----------------------------------------------------------------------

    def prepare(self) -> None:
        """Prepare the page the user asks for, before it is populated."""
        pass

    # -----------------------------------------------------------------------

    def do(self) -> None:
        """Do the task, or start its process, if it is relevant."""
        if self._is_relevant() is True:
            self.__run(self._do)

    # -----------------------------------------------------------------------

    def end(self) -> None:
        """Put in the record what the process of the task gave, once it has succeeded."""
        self.__run(self._end)

    # -----------------------------------------------------------------------

    def download(self) -> None:
        """Put in the record the file the page is asked for to download."""
        pass

    # -----------------------------------------------------------------------

    def show_progress(self, label: str) -> None:
        """Put in the record the progress of the process of the task.

        :param label: (str) What the progress measures

        """
        self._record.show(swappShown.PROGRESS, swappRunningProcess(label, self.EVENT))

    # -----------------------------------------------------------------------

    def _is_relevant(self) -> bool:
        """Return True if the preconditions of the task hold (bool)."""
        return self._record.get_task() in swappRelevance(self._record, self._model).get_tasks()

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Do the task, or start its process.

        :raises: swappRefusedAction, swappRefusedFile: The text says why nothing is done
        :raises: Exception: It failed

        """
        pass

    # -----------------------------------------------------------------------

    def _end(self) -> None:
        """Put in the record what the process of the task gave.

        :raises: Exception: It can't be read

        """
        pass

    # -----------------------------------------------------------------------

    def _start(self, operation, given: tuple, label: str) -> None:
        """Start a long process, and put in the record its progress.

        :param operation: (callable) The operation of the model which is performed
        :param given: (tuple) What this operation is given, but the progress
        :param label: (str) What the progress measures
        :raises: swappRefusedAction: The process could not be started

        """
        try:
            _process = swappProcess.start(operation, given)
        except OSError as e:
            logging.error("The process could not be started: {}".format(e))
            raise swappRefusedAction(swappFailures().get_text(swappFailures.NOT_PERFORMED))

        self._record.set_process(_process.get_name())
        self.show_progress(label)

    # -----------------------------------------------------------------------

    def __run(self, operation) -> None:
        """Run an operation, and put in the record why it is refused, or why it failed.

        :param operation: (callable) The operation

        """
        _text = ""
        try:
            operation()
        except (swappRefusedAction, swappRefusedFile) as e:
            _text = str(e)
        except Exception as e:
            logging.error("The task {} failed: {}".format(self._record.get_task(), e))
            _text = swappFailures().get_text(self.FAILURE)

        if len(_text) > 0:
            self._record.show(swappShown.ERROR, _text)
