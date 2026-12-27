"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_saveasform.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form to save an imported dictionary of the Tailorphon application.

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

from sppas.ui import _

from ...types.tailorphon_fields import swappFields
from ...types.tailorphon_menuactions import swappMenuActions
from ...types.tailorphon_tasks import swappTasks

from .tailorphon_actionform import swappActionForm

# ---------------------------------------------------------------------------

MSG_SAVE_DICTIONARY = _("Save the dictionary")
MSG_PATH = _("Path")
MSG_NAME = _("Name")

# ---------------------------------------------------------------------------


class swappSaveAsForm(swappActionForm):
    """The form to save an imported dictionary: the path and the name of its file."""

    BUTTON = swappMenuActions().get_text(swappTasks.SAVE)

    def _get_legend(self, task: str) -> str:
        """Override. Return what the action does, which is not one of the actions above the table (str)."""
        return MSG_SAVE_DICTIONARY

    # -----------------------------------------------------------------------

    def _append_fields(self, task: str, proposed) -> None:
        """Override. Append the path and the name of the file.

        :param task: (str) The task of the action
        :param proposed: (None) The form proposes nothing

        """
        self.append_input(swappFields.DICTIONARY_PATH, MSG_PATH)
        self.append_input(swappFields.DICTIONARY_NAME, MSG_NAME)
