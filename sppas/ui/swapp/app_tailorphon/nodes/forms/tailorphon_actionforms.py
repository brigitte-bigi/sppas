"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_actionforms.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The list of the forms of the actions of the Tailorphon application.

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

from ...types.tailorphon_tasks import swappTasks

from .tailorphon_actionform import swappActionForm
from .tailorphon_addpronunciationform import swappAddPronunciationForm
from .tailorphon_addtokenform import swappAddTokenForm
from .tailorphon_changepronunciationform import swappChangePronunciationForm
from .tailorphon_distributionform import swappDistributionForm
from .tailorphon_removepronunciationform import swappRemovePronunciationForm
from .tailorphon_removetokenform import swappRemoveTokenForm
from .tailorphon_restoreform import swappRestoreForm
from .tailorphon_saveasform import swappSaveAsForm
from .tailorphon_suspiciousform import swappSuspiciousForm
from .tailorphon_syllabifyform import swappSyllabifyForm
from .tailorphon_tokenform import swappTokenForm

# ---------------------------------------------------------------------------


class swappActionForms:
    """The class of the form of each action.

    An action which is given criteria has none: they have their own section.

    """

    __CLASSES = {
        swappTasks.LOOK_UP: swappTokenForm,
        swappTasks.ORTHOGRAPHIC_NEIGHBORS: swappTokenForm,
        swappTasks.PRONUNCIATION_NEIGHBORS: swappTokenForm,
        swappTasks.SYLLABIFY: swappSyllabifyForm,
        swappTasks.DISTRIBUTION: swappDistributionForm,
        swappTasks.SUSPICIOUS: swappSuspiciousForm,
        swappTasks.SAVE_AS: swappSaveAsForm,
        swappTasks.ADD_TOKEN: swappAddTokenForm,
        swappTasks.REMOVE_TOKEN: swappRemoveTokenForm,
        swappTasks.ADD_PRONUNCIATION: swappAddPronunciationForm,
        swappTasks.CHANGE_PRONUNCIATION: swappChangePronunciationForm,
        swappTasks.REMOVE_PRONUNCIATION: swappRemovePronunciationForm,
        swappTasks.RESTORE: swappRestoreForm
    }

    @staticmethod
    def create(parent: str, task: str, proposed=None) -> swappActionForm:
        """Return the form of an action.

        :param parent: (str) Identifier of the node the form is appended to
        :param task: (str) The task of the action
        :param proposed: What the form proposes, of the type the action requires, None if it proposes nothing
        :raises: NotImplementedError: The action has no form
        :return: (swappActionForm)

        """
        if task not in swappActionForms.__CLASSES:
            raise NotImplementedError

        return swappActionForms.__CLASSES[task](parent, task, proposed)
