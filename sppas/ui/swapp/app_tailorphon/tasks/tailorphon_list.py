"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_list.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The list of the tasks of the Tailorphon application.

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

from ..model.searches.tailorphon_searches import swappSearches
from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord
from ..types.tailorphon_actions import swappActions
from ..types.tailorphon_tasks import swappTasks

from .tailorphon_addpronunciation import swappAddPronunciationTask
from .tailorphon_addtoken import swappAddTokenTask
from .tailorphon_basetask import swappBaseTask
from .tailorphon_changepronunciation import swappChangePronunciationTask
from .tailorphon_createtask import swappCreateTask
from .tailorphon_formtask import swappFormTask
from .tailorphon_importtask import swappImportTask
from .tailorphon_opentask import swappOpenTask
from .tailorphon_prepareimport import swappPrepareImportTask
from .tailorphon_removepronunciation import swappRemovePronunciationTask
from .tailorphon_removetoken import swappRemoveTokenTask
from .tailorphon_restore import swappRestoreTask
from .tailorphon_saveastask import swappSaveAsTask
from .tailorphon_saveresulttask import swappSaveResultTask
from .tailorphon_savetask import swappSaveTask
from .tailorphon_searchtask import swappSearchTask
from .tailorphon_syllabifytask import swappSyllabifyTask

# ---------------------------------------------------------------------------


class swappTasksList:
    """The class of each task a request can ask for."""

    __CLASSES = {
        swappTasks.IMPORT: swappPrepareImportTask,
        swappTasks.TAILOR: swappOpenTask,
        swappTasks.TAILOR_FILE: swappImportTask,
        swappTasks.CREATE_DICTIONARY: swappCreateTask,
        swappTasks.SAVE: swappSaveTask,
        swappTasks.SAVE_AS: swappSaveAsTask,
        swappTasks.SAVE_RESULT: swappSaveResultTask,
        swappTasks.SYLLABIFY: swappSyllabifyTask,
        swappTasks.ADD_TOKEN: swappAddTokenTask,
        swappTasks.REMOVE_TOKEN: swappRemoveTokenTask,
        swappTasks.ADD_PRONUNCIATION: swappAddPronunciationTask,
        swappTasks.CHANGE_PRONUNCIATION: swappChangePronunciationTask,
        swappTasks.REMOVE_PRONUNCIATION: swappRemovePronunciationTask,
        swappTasks.RESTORE: swappRestoreTask
    }

    @staticmethod
    def create(record: swappTailorphonRecord, model: swappTailorphonModel) -> swappBaseTask:
        """Return the task a request asks for.

        :param record: (swappTailorphonRecord) What the request holds
        :param model: (swappTailorphonModel) The model, which has the dictionary
        :return: (swappBaseTask) One which does nothing when the request asks for none

        """
        _task = record.get_task()
        if _task in swappTasksList.__CLASSES:
            return swappTasksList.__CLASSES[_task](record, model)
        if _task in swappSearches.get_names():
            return swappSearchTask(record, model)
        if _task in (swappTasks.OPEN, swappTasks.CREATE):
            return swappFormTask(record, model, _task)

        _action = swappActions().get_action_of_form(_task)
        if len(_action) > 0:
            return swappFormTask(record, model, _action)

        return swappBaseTask(record, model)
