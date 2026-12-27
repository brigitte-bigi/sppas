"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_resultdialog.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The dialog of a result of the Tailorphon application.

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
import html

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from ..model.searches.tailorphon_basesearch import swappBaseSearch
from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_fields import swappFields
from ..types.tailorphon_foundresult import swappFoundResult
from ..types.tailorphon_menuactions import swappMenuActions
from ..types.tailorphon_result import swappResult
from ..types.tailorphon_tasks import swappTasks

from .tailorphon_fieldset import swappFieldset
from .tailorphon_hiddenfield import swappHiddenField
from .tailorphon_resulttable import swappResultTable
from .tailorphon_taskbutton import swappTaskButton

# ---------------------------------------------------------------------------

MSG_TOO_MANY = _("{:d} minimal pairs were found. They are too many to be shown.")
MSG_SAVE_RESULT = _("Save the result")
MSG_PATH = _("Path")
MSG_NAME = _("Name")

# ---------------------------------------------------------------------------


class swappResultDialog(TagNode):
    """What an action found, when it is not a dictionary.

    A modal dialog of Whakerexa, named by the summary of what the user asked
    for: the action, and what it was given. It holds the table of the result,
    or says that nothing was found, or how many minimal pairs were found when
    there are too many of them to be shown. It then has the path and the name
    of the file to save the result in, and the button which saves it, with
    what found it. Whakerexa gives it its button to close it.

    """

    ID = "tailorphon_result_dialog"

    def __init__(self, parent: str, found: swappFoundResult):
        """Create the dialog of a result.

        :param parent: (str) Identifier of the node the dialog is appended to
        :param found: (swappFoundResult) The result, the search which found it, and whether it can be saved

        """
        _identifier = swappResultDialog.ID + "_h"
        super(swappResultDialog, self).__init__(parent, swappResultDialog.ID, "dialog",
                                                attributes={"id": swappResultDialog.ID, "class": "hidden-alert",
                                                            "aria-labelledby": _identifier})
        self.append_child(HTMLNode(self.identifier, None, "h2", value=html.escape(found.get_search().get_text()),
                                   attributes={"id": _identifier}))

        self.__append_result(found.get_search(), found.get_result())
        self.__append_search(found.get_search())
        self.__append_file(found.is_accepted(), found.is_local())

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_result(self, search: swappBaseSearch, result: swappResult) -> None:
        """Append the table of the result, or why there is none.

        :param search: (swappBaseSearch) The search
        :param result: (swappResult) What it found

        """
        if len(result.get_rows()) > 0:
            _div = TagNode(self.identifier, None, "div", attributes={"class": "scrolled-panel"})
            self.append_child(_div)
            _div.append_child(swappResultTable(_div.identifier, search.TITLE, search.get_columns(),
                                               result.get_rows()))
            return

        _text = search.get_nothing_found()
        if result.is_counted() is True:
            _text = MSG_TOO_MANY.format(result.get_nb_rows())
        self.append_child(HTMLNode(self.identifier, None, "p", value=html.escape(_text)))

    # -----------------------------------------------------------------------

    def __append_search(self, search: swappBaseSearch) -> None:
        """Append what is sent to save the result: the task which found it, and what it was given.

        :param search: (swappBaseSearch) The search

        """
        self.append_child(swappHiddenField(self.identifier, swappFields.RESULT_TASK, search.NAME))
        _given = search.get_given()
        for _name in _given:
            self.append_child(swappHiddenField(self.identifier, swappFields.of(swappFields.RESULT, _name),
                                               _given[_name]))

    # -----------------------------------------------------------------------

    def __append_file(self, accepted: bool, local: bool) -> None:
        """Append the path and the name of the file to save the result in, and the button which saves it.

        :param accepted: (bool) False when the file would be too large: the button is disabled, and it is said
        :param local: (bool) True if the user gives the path of the file

        """
        _fieldset = swappFieldset(self.identifier, None, MSG_SAVE_RESULT)
        self.append_child(_fieldset)
        if accepted is False:
            _why = swappFailures().get_text(swappFailures.TOO_MANY_PAIRS)
            _fieldset.append_child(HTMLNode(_fieldset.identifier, None, "p", value=html.escape(_why)))
        if local is True:
            _fieldset.append_input(swappFields.PATH, MSG_PATH)
        _fieldset.append_input(swappFields.NAME, MSG_NAME)

        _button = swappTaskButton(_fieldset.identifier, None, swappMenuActions().get_text(swappTasks.SAVE),
                                  swappTasks.SAVE_RESULT)
        if accepted is False:
            _button.add_attribute("disabled", None)
        _fieldset.append_child(_button)
