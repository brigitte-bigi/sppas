"""
:filename: sppas.ui.swapp.app_tailorphon.controllers.base_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the controllers of the actions share.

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

from ..tailorphon_exc import swappRefusal
from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord

from .dictionary_controller import swappDictionaryController

# ---------------------------------------------------------------------------


class swappBaseController:
    """What is common to the controllers of the actions of the user.

    A request carries an action, named by its task. The controller of this action
    is created with the record and the model, then the main controller calls:

        - prepare(), when the whole page is requested, before it is created;
        - do(), to do the action;
        - end(), once the long process of the action, if any, has succeeded;
        - download(), when the page is requested to download a written file.

    A controller never answers by itself: it asks the model, and it puts in the
    record what the view will show. When an action is long, it does not start its
    process either: it puts in the record what has to be performed, with _start(),
    and the main controller starts it.

    A derived class overrides the protected methods: _is_relevant(), _do(),
    _end() and _get_failure(). The exceptions _do() and _end() raise are caught
    here, and their reason is put in the record.

    This class itself does nothing. It is used for the actions which are not
    available yet.

    """

    def __init__(self, record: swappTailorphonRecord, model: swappTailorphonModel):
        """Create the controller of an action.

        :param record: (swappTailorphonRecord) What the request holds
        :param model: (swappTailorphonModel) The model, which has the dictionary

        """
        self._record = record
        self._model = model
        self._dictionary = swappDictionaryController(record, model)

    # -----------------------------------------------------------------------

    def prepare(self) -> None:
        """Prepare the page the user asks for, before it is populated."""
        pass

    # -----------------------------------------------------------------------

    def do(self) -> None:
        """Do the action, or put in the record its process, if its preconditions hold."""
        if self._is_relevant() is True:
            self._run(self._do, tuple())

    # -----------------------------------------------------------------------

    def end(self) -> None:
        """Put in the record what the process of the action gave, once it has succeeded."""
        self._run(self._end, tuple())

    # -----------------------------------------------------------------------

    def download(self) -> None:
        """Put in the record the file the page is asked for to download."""
        pass

    # -----------------------------------------------------------------------

    def show_progress(self, label: str) -> None:
        """Put in the record the progress of the process of the action.

        Once the process has ended, the page asks for what it changed.

        :param label: (str) What the progress measures

        """
        # The page sends the task again once the process has ended. With "event_name", it receives only
        # what changed, and not the whole page.
        self._record.set_extra("progress", {"label": label, "event": "event_name"})

    # -----------------------------------------------------------------------

    def get_menu_task(self) -> str:
        """Return the action of the menu whose form stays when the process failed, empty if none (str)."""
        return ""

    # -----------------------------------------------------------------------
    # Protected
    # -----------------------------------------------------------------------

    def _is_relevant(self) -> bool:
        """Return True if the preconditions of the action hold (bool)."""
        return self._record.get_task() in self._dictionary.get_relevant_tasks()

    # -----------------------------------------------------------------------

    def _get_failure(self) -> str:
        """Return the name of the reason when the action failed, and what was raised does not name it (str)."""
        return "not_performed"

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Do the action, or put in the record its process.

        :raises: swappRefusal: The reason says why nothing is done, or written
        :raises: Exception: It failed

        """
        pass

    # -----------------------------------------------------------------------

    def _end(self) -> None:
        """Put in the record what the process of the action gave.

        :raises: Exception: It can't be read

        """
        pass

    # -----------------------------------------------------------------------

    def _start(self, operation, given: tuple, doing: dict, failure: swappRefusal) -> None:
        """Put in the record the long process the action requires, which is started once the action is done.

        :param operation: (callable) The operation of the model which is performed
        :param given: (tuple) What this operation is given, but the progress
        :param doing: (dict) The name of what the process does, with the file it bears on, or what the search is given
        :param failure: (swappRefusal) What is said when the operation fails, and what it raised does not say why

        """
        self._record.set_extra("process", {"operation": operation, "given": given, "doing": doing, "failure": failure})

    # -----------------------------------------------------------------------

    def _run(self, operation, given: tuple) -> None:
        """Run an operation, and put in the record why it is refused, or why it failed.

        :param operation: (callable) The operation
        :param given: (tuple) What this operation is given

        """
        try:
            operation(*given)
        except swappRefusal as e:
            # No reason means that such a request can't come from the page: there is nothing to say to the
            # user.
            if len(e.get_reason()) > 0:
                self._record.set_extra("error", e)
        # This error was not expected: its text is for the log, and the user is given the general reason
        # of the action.
        except Exception as e:
            logging.error("The task {} failed: {}".format(self._record.get_task(), e))
            self._record.set_extra("error", swappRefusedAction(self._get_failure()))
