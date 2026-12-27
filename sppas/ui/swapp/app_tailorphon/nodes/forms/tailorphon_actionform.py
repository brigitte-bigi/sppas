"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_actionform.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The base class of the form of an action of the Tailorphon application.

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

from ...types.tailorphon_actions import swappActions

from ..tailorphon_fieldset import swappFieldset
from ..tailorphon_taskbutton import swappTaskButton

# ---------------------------------------------------------------------------


class swappActionForm(swappFieldset):
    """The form of the action asked for in the menu or above the table.

    It is shown when the action is given something, and holds it; then its
    button, which sends the task, since the action leaves the page the same.
    Its fields belong to the form which carries the record of Tailorphon.
    Each form derives from this class.

    A part of the form with the attribute data-asks has the form asked for
    again: the button to write one more pronunciation, and the token whose
    pronunciations the user chooses among.

    """

    ID = "tailorphon_action_form"

    # The button of the action.
    SUBMIT_ID = "tailorphon_action_submit"

    # What the button says.
    BUTTON = ""

    def __init__(self, parent: str, task: str, proposed=None):
        """Create the form of an action.

        :param parent: (str) Identifier of the node the form is appended to
        :param task: (str) The task of the action
        :param proposed: What the form proposes, of the type the action requires, None if it proposes nothing

        """
        super(swappActionForm, self).__init__(parent, swappActionForm.ID, self._get_legend(task))
        self._append_fields(task, proposed)

        _button = swappTaskButton(self.identifier, swappActionForm.SUBMIT_ID, self.BUTTON, task)
        if self._is_possible(proposed) is False:
            _button.add_attribute("disabled", None)
        self.append_child(_button)

    # -----------------------------------------------------------------------

    def _get_legend(self, task: str) -> str:
        """Return what the action does.

        :param task: (str) The task of the action
        :return: (str)

        """
        return swappActions().get_action(task).get_text()

    # -----------------------------------------------------------------------

    def _append_fields(self, task: str, proposed) -> None:
        """Append what the action is given.

        :param task: (str) The task of the action
        :param proposed: What the form proposes

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def _is_possible(self, proposed) -> bool:
        """Return False if the action can't be done, whatever the user gives.

        :param proposed: What the form proposes
        :return: (bool)

        """
        return True
