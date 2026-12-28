"""
:filename: sppas.ui.swapp.app_tailorphon.views.dialog_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The dialogs of a question, of a result, and what is said of a written file.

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
import os

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui.swapp.nodes import swappDialog
from sppas.ui.swapp.nodes import swappLink
from sppas.ui.swapp.nodes.dialogs.hdialog import MSG_ACTION_NO
from sppas.ui.swapp.nodes.dialogs.hdialog import MSG_ACTION_YES

from ..tailorphon_msg import MSG_ERRORS
from ..tailorphon_msg import MSG_FILE_READY
from ..tailorphon_msg import MSG_FILE_WRITTEN
from ..tailorphon_msg import MSG_MENU_ACTIONS
from ..tailorphon_msg import MSG_NAME
from ..tailorphon_msg import MSG_PATH
from ..tailorphon_msg import MSG_TOO_MANY

from .base_part_view import swappBasePartView
from .message_view import swappMessageView
from .nodes.table_node import swappTableNode
from .nodes.tags import swappTailorphonTags
from .result_view import swappResultView

# ---------------------------------------------------------------------------


class swappDialogView(swappBasePartView):
    """What the dialogs of the page contain.

    There are three of them:

        - the question which is asked before something is replaced, with the
          buttons "yes" and "no";
        - the result of a search, with its table, and the fields to save it;
        - the file which was written for the user: its name locally, or the link to
          download it online.

    The server keeps nothing between two requests. A dialog then has hidden fields,
    with what is required to continue: the task which asked the question and what it
    was given, or the search the result is the one of.

    """

    def create_question(self) -> swappDialog:
        """Return the question asked before something is replaced.

        The question, which names the dialog for a screen reader, and two
        buttons, "yes" and "no". The task which asks it, and what this task
        carried, are sent again with the answer.

        :return: (swappDialog)

        """
        _question = swappMessageView().write_question(self._extras["question"])
        _dialog = swappDialog(self._parent, "tailorphon_confirmation_dialog")
        _dialog.set_attribute("aria-labelledby", "tailorphon_confirmation_dialog_p")
        _dialog.append_child(HTMLNode(_dialog.identifier, None, "p", value=html.escape(_question),
                                      attributes={"id": "tailorphon_confirmation_dialog_p"}))
        # The task is done again with the answer: it has to be sent with everything it was given.
        self.__append_hidden_fields(_dialog, self._record.serialize_question())
        for _answer, _text in (("yes", MSG_ACTION_YES), ("no", MSG_ACTION_NO)):
            _dialog.append_child(HTMLNode(_dialog.identifier, None, "button", value=_text,
                                          attributes={"type": "submit", "form": "tailorphon_form",
                                                      "name": "tailorphon_answer", "value": _answer,
                                                      "data-icon": _answer}))
        return _dialog

    # -----------------------------------------------------------------------

    def create_result(self) -> TagNode:
        """Return what a search found.

        A modal dialog of Whakerexa, named by the summary of what the user
        asked for: the action, and what it was given. It holds the table of the
        result, or says that nothing was found, or how many minimal pairs were
        found when there are too many of them to be shown. It then has the path
        and the name of the file to save the result in, and the button which
        saves it, with what found it. Whakerexa gives it its button to close it.

        :return: (TagNode)

        """
        _result = self._extras["result"]
        _written = swappResultView(_result["task"], _result["given"], _result["rows"])
        _dialog = TagNode(self._parent, "tailorphon_result_dialog", "dialog",
                          attributes={"id": "tailorphon_result_dialog", "class": "hidden-alert",
                                      "aria-labelledby": "tailorphon_result_dialog_h"})
        _dialog.append_child(HTMLNode(_dialog.identifier, None, "h2", value=html.escape(_written.get_text()),
                                      attributes={"id": "tailorphon_result_dialog_h"}))
        if len(_result["rows"]) > 0:
            _div = TagNode(_dialog.identifier, None, "div", attributes={"class": "scrolled-panel"})
            _dialog.append_child(_div)
            _div.append_child(swappTableNode(_div.identifier, _written.get_title(), _written.get_columns(),
                                             _written.get_rows()))
        else:
            # There is no row: either nothing was found, or there are too many of them and they were only
            # counted.
            _text = _written.get_nothing_found()
            if _result["counted"] is True:
                _text = MSG_TOO_MANY.format(_result["nb_rows"])
            _dialog.append_child(HTMLNode(_dialog.identifier, None, "p", value=html.escape(_text)))
        self.__append_hidden_fields(_dialog, self._record.serialize_result())
        self.__append_file(_dialog, _written.get_saving())
        return _dialog

    # -----------------------------------------------------------------------

    def create_written(self) -> TagNode:
        """Return what the dialog of the information says of a file written for the user.

        Its name, with its path, when the server is the local one; otherwise,
        the link which downloads it.

        :return: (TagNode)

        """
        _written = self._extras["written"]
        _div = TagNode(self._parent, None, "div")
        # Without an address, the file is on the computer of the user: there is nothing to download.
        if len(_written["address"]) == 0:
            _text = MSG_FILE_WRITTEN.format(_written["filename"])
            _div.append_child(HTMLNode(_div.identifier, None, "p", value=html.escape(_text)))
            return _div
        _name = html.escape(os.path.basename(_written["filename"]), quote=True)
        _div.append_child(HTMLNode(_div.identifier, None, "p", value=MSG_FILE_READY))
        _p = TagNode(_div.identifier, None, "p")
        _p.append_child(swappLink(_p.identifier, None, html.escape(_written["address"], quote=True), _name,
                                  role="download", attributes={"download": _name}))
        _div.append_child(_p)
        return _div

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __append_hidden_fields(dialog: TagNode, data: dict) -> None:
        """Append what is sent again with the buttons of a dialog.

        :param dialog: (TagNode) The dialog
        :param data: (dict) One entry per name of field, each of them a string

        """
        for _name in data:
            dialog.append_child(swappTailorphonTags.create_hidden(dialog.identifier, _name, data[_name]))

    # -----------------------------------------------------------------------

    def __append_file(self, dialog: TagNode, legend: str) -> None:
        """Append the path and the name of the file to save the result in, and the button which saves it.

        :param dialog: (TagNode) The dialog of the result
        :param legend: (str) What the group of these fields is for

        """
        _result = self._extras["result"]
        _fieldset = swappTailorphonTags.create_fieldset(dialog.identifier, None, legend)
        dialog.append_child(_fieldset)
        if _result["accepted"] is False:
            _fieldset.append_child(HTMLNode(_fieldset.identifier, None, "p",
                                            value=html.escape(MSG_ERRORS["too_many_pairs"])))
        # Online, the file is downloaded: the user only chooses its name.
        if _result["local"] is True:
            swappTailorphonTags.append_input(_fieldset, "tailorphon_path", MSG_PATH)
        swappTailorphonTags.append_input(_fieldset, "tailorphon_name", MSG_NAME)
        _button = swappTailorphonTags.create_task_button(_fieldset.identifier, None, MSG_MENU_ACTIONS["save"],
                                                         "save_result")
        if _result["accepted"] is False:
            _button.add_attribute("disabled", None)
        _fieldset.append_child(_button)
