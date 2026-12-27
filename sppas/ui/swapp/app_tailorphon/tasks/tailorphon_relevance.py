"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_relevance.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The relevant actions of the Tailorphon application.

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

from ...swapp_core.swappsg import swapp_settings

from ..model.searches.tailorphon_searches import swappSearches
from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord
from ..types.tailorphon_actions import swappActions
from ..types.tailorphon_tasks import swappTasks

# ---------------------------------------------------------------------------


class swappRelevance:
    """The actions whose preconditions hold."""

    def __init__(self, record: swappTailorphonRecord, model: swappTailorphonModel):
        """Create the relevance of the actions.

        :param record: (swappTailorphonRecord) What the request holds
        :param model: (swappTailorphonModel) The model, which has the dictionary

        """
        self.__record = record
        self.__model = model

    # -----------------------------------------------------------------------

    def get_tasks(self) -> list:
        """Return the tasks of the actions whose preconditions hold.

        The action to import a dictionary is relevant only when the server is
        the local one, the one to open a dictionary only when SPPAS provides
        at least one, and the actions to save it, to export it, to search in
        it and to change it only when a dictionary is open. The one to
        syllabify it requires that SPPAS syllabifies at least one language, and
        the one to restore a token that one was removed.

        :return: (list of str)

        """
        _tasks = list()
        if swapp_settings.served_locally is True:
            _tasks.append(swappTasks.IMPORT)
        if len(self.__model.get_langlist()) > 0:
            _tasks.append(swappTasks.OPEN)
        _tasks.append(swappTasks.CREATE)
        if self.__record.is_open() is True:
            _tasks.extend((swappTasks.SAVE, swappTasks.EXPORT))
            _tasks.extend(swappSearches.get_names())
            _tasks.extend((swappTasks.ADD_TOKEN, swappTasks.REMOVE_TOKEN, swappTasks.ADD_PRONUNCIATION,
                           swappTasks.CHANGE_PRONUNCIATION, swappTasks.REMOVE_PRONUNCIATION))
            if self.__model.can_syllabify() is True:
                _tasks.append(swappTasks.SYLLABIFY)
            if self.__has_removed() is True:
                _tasks.append(swappTasks.RESTORE)

        return _tasks

    # -----------------------------------------------------------------------

    def get_buttons(self) -> list:
        """Return what the buttons of the relevant actions send: their form, if they have one (list of str)."""
        _actions = {_action.get_name(): _action.get_button_task() for _action in swappActions().get_all()}

        return [_actions.get(_task, _task) for _task in self.get_tasks()]

    # -----------------------------------------------------------------------

    def __has_removed(self) -> bool:
        """Return True if the history holds at least one removed token (bool)."""
        try:
            return len(self.__model.read_history()) > 0
        except Exception as e:
            logging.error("The history of the dictionary could not be read: {}".format(e))

        return False
