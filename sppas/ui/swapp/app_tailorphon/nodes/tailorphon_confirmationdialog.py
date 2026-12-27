"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_confirmationdialog.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The dialog which asks a question in the Tailorphon application.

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

import html

from whakerpy.htmlmaker import HTMLNode

from ...nodes import swappDialog

from ..types.tailorphon_answers import swappAnswers
from ..types.tailorphon_fields import swappFields
from ..types.tailorphon_identifiers import swappIdentifiers

from .tailorphon_hiddenfield import swappHiddenField

# ---------------------------------------------------------------------------


class swappConfirmationDialog(swappDialog):
    """The question asked before something is replaced.

    The question, which names the dialog for a screen reader, and two
    buttons, "yes" and "no". The task which asks it, and what this task
    carried, are sent again with the answer. Its fields and its buttons
    belong to the form which carries the record of Tailorphon.

    """

    ID = "tailorphon_confirmation_dialog"

    def __init__(self, parent: str, question: str, carried: dict):
        """Create the dialog of a question.

        :param parent: (str) Identifier of the node the dialog is appended to
        :param question: (str) What is asked
        :param carried: (dict) The task which asks it, and what this task carried, by name of field

        """
        super(swappConfirmationDialog, self).__init__(parent, swappConfirmationDialog.ID)
        _identifier = swappConfirmationDialog.ID + "_p"
        self.set_attribute("aria-labelledby", _identifier)
        self.append_child(HTMLNode(self.identifier, None, "p", value=html.escape(question),
                                   attributes={"id": _identifier}))
        for _name in carried:
            self.append_child(swappHiddenField(self.identifier, _name, carried[_name]))

        _answers = swappAnswers()
        for _answer in _answers:
            self.append_child(HTMLNode(self.identifier, None, "button", value=_answers.get_text(_answer),
                                       attributes={"type": "submit", "form": swappIdentifiers.FORM,
                                                   "name": swappFields.ANSWER, "value": _answer,
                                                   "data-icon": _answer}))
