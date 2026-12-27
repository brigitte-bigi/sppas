"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_formtask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The task which shows a form of the Tailorphon application.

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

from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord
from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_shown import swappShown
from ..types.tailorphon_tasks import swappTasks
from ..types.tailorphon_unknowntoken import swappUnknownToken

from .tailorphon_basetask import swappBaseTask
from .tailorphon_proposals import swappProposals
from .tailorphon_relevance import swappRelevance

# ---------------------------------------------------------------------------


class swappFormTask(swappBaseTask):
    """Show the form of an action, with what it proposes."""

    FAILURE = swappFailures.NOT_READ

    def __init__(self, record: swappTailorphonRecord, model: swappTailorphonModel, action: str):
        """Create the task which shows the form of an action.

        :param record: (swappTailorphonRecord) What the request holds
        :param model: (swappTailorphonModel) The model, which has the dictionary
        :param action: (str) The task of the action

        """
        super(swappFormTask, self).__init__(record, model)
        self.__action = action

    # -----------------------------------------------------------------------

    def _is_relevant(self) -> bool:
        """Override. Return True if the action is relevant (bool)."""
        return self.__action in swappRelevance(self._record, self._model).get_tasks()

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Put in the record the form of the action.

        :raises: swappUnknownToken: The form is shown, and the dictionary does not contain the token
        :raises: IOError: The dictionary cannot be read

        """
        _proposed = swappProposals(self._record, self._model).get(self.__action)
        self._record.show(swappShown.RESOURCES, self._model.get_resources())
        self._record.show(swappShown.PROPOSED, _proposed)
        self._record.show(swappShown.FORM, self.__action)

        if self.__action in (swappTasks.CHANGE_PRONUNCIATION, swappTasks.REMOVE_PRONUNCIATION):
            if len(_proposed.get_token()) > 0 and len(_proposed.get_variants()) == 0:
                raise swappUnknownToken(_proposed.get_token())
