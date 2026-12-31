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

from ..models.actions import tailorphon_actions
from ..tailorphon_extras import tailorphon_extras
from ..tailorphon_msg import MSG_CREATE_CODE
from ..tailorphon_msg import MSG_CREATE_CODE_HELP
from ..tailorphon_msg import MSG_CREATE_DICTIONARY
from ..tailorphon_msg import MSG_CREATE_NEW_DICTIONARY
from ..tailorphon_msg import MSG_ERRORS
from ..tailorphon_msg import MSG_FILE_READY
from ..tailorphon_msg import MSG_FILE_WRITTEN
from ..tailorphon_msg import MSG_MENU_ACTIONS
from ..tailorphon_msg import MSG_NAME
from ..tailorphon_msg import MSG_PATH
from ..tailorphon_msg import MSG_SAVE_RESULT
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

        - the question which is asked before something is replaced, or before tokens
          are removed, with the buttons "yes" and "no";
        - the result of a search, with its table, the fields to save it, and the ones
          to create a dictionary with it, if it is made of pronunciations;
        - the file which was written for the user: its name locally, or the link to
          download it online.

    The server keeps nothing between two requests. A dialog then has hidden fields,
    with what is required to continue: the task which asked the question and what it
    was given, or the search the result is the one of.

    """

    def create_question(self) -> swappDialog:
        """Return the question asked before something is replaced, or before tokens are removed.

        The question, which names the dialog for a screen reader, and two
        buttons, "yes" and "no". The task the answer is for, and what it
        carries, are sent with the answer.

        :return: (swappDialog)

        """
        _question = swappMessageView().write_question(self._extras[tailorphon_extras.question])
        _dialog = swappDialog(self._parent, "tailorphon_confirmation_dialog")
        _dialog.set_attribute("aria-labelledby", "tailorphon_confirmation_dialog_p")

        _p = HTMLNode(_dialog.identifier, None, "p", value=html.escape(_question),
                      attributes={"id": "tailorphon_confirmation_dialog_p"})
        _dialog.append_child(_p)

        # The task is done with the answer: it has to be sent with everything it is given.
        self.__append_hidden_fields(_dialog, self._record.serialize_question())

        for _answer, _text in (("yes", MSG_ACTION_YES), ("no", MSG_ACTION_NO)):
            _button = HTMLNode(_dialog.identifier, None, "button", value=_text)
            _button.add_attribute("type", "submit")
            _button.add_attribute("form", "tailorphon_form")
            _button.add_attribute("name", "tailorphon_answer")
            _button.add_attribute("value", _answer)
            _button.add_attribute("data-icon", _answer)
            _dialog.append_child(_button)

        return _dialog

    # -----------------------------------------------------------------------

    def create_result(self) -> TagNode:
        """Return what a search found.

        A modal dialog of Whakerexa, named by the summary of what the user
        asked for: the action, and what it was given. It holds the table of the
        result, or says that nothing was found, or how many minimal pairs were
        found when there are too many of them to be shown. It then has the path
        and the name of the file to save the result in, and the button which
        saves it, with what found it. When the result is made of tokens with
        their pronunciation, the code of a new language follows, and the button
        which creates a dictionary with them. Whakerexa gives it its button to
        close it.

        :return: (TagNode)

        """
        _result = self._extras[tailorphon_extras.result]
        _written = swappResultView(_result["task"], _result["given"], _result["rows"])
        _dialog = TagNode(self._parent, "tailorphon_result_dialog", "dialog",
                          attributes={"id": "tailorphon_result_dialog", "class": "hidden-alert",
                                      "aria-labelledby": "tailorphon_result_dialog_h"})

        _text = html.escape(_written.get_text())
        _title = HTMLNode(_dialog.identifier, None, "h2", value=_text, attributes={"id": "tailorphon_result_dialog_h"})
        _dialog.append_child(_title)

        if len(_result["rows"]) > 0:
            _div = TagNode(_dialog.identifier, None, "div", attributes={"class": "scrolled-panel"})
            _dialog.append_child(_div)

            _table = swappTableNode(_div.identifier, _written.get_title(), _written.get_columns(), _written.get_rows())
            _div.append_child(_table)
        else:
            # There is no row: either nothing was found, or there are too many of them and they were only
            # counted.
            _text = _written.get_nothing_found()

            if _result["counted"] is True:
                _text = MSG_TOO_MANY.format(_result["nb_rows"])

            _p = HTMLNode(_dialog.identifier, None, "p", value=html.escape(_text))
            _dialog.append_child(_p)

        self.__append_hidden_fields(_dialog, self._record.serialize_result())
        self.__append_file(_dialog)

        if _result["has_pronunciations"] is True:
            self.__append_creation(_dialog)

        return _dialog

    # -----------------------------------------------------------------------

    def create_written(self) -> TagNode:
        """Return what the dialog of the information says of a file written for the user.

        Its name, with its path, when the server is the local one; otherwise,
        the link which downloads it.

        :return: (TagNode)

        """
        _written = self._extras[tailorphon_extras.written]
        _div = TagNode(self._parent, None, "div")

        # Without an address, the file is on the computer of the user: there is nothing to download.
        if len(_written["address"]) == 0:
            _text = MSG_FILE_WRITTEN.format(_written["filename"])
            _p = HTMLNode(_div.identifier, None, "p", value=html.escape(_text))
            _div.append_child(_p)

            return _div

        _name = html.escape(os.path.basename(_written["filename"]), quote=True)
        _ready = HTMLNode(_div.identifier, None, "p", value=MSG_FILE_READY)
        _div.append_child(_ready)

        _address = html.escape(_written["address"], quote=True)
        _p = TagNode(_div.identifier, None, "p")
        _link = swappLink(_p.identifier, None, _address, _name, role="download", attributes={"download": _name})
        _p.append_child(_link)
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
            _hidden = swappTailorphonTags.create_hidden(dialog.identifier, _name, data[_name])
            dialog.append_child(_hidden)

    # -----------------------------------------------------------------------

    def __append_file(self, dialog: TagNode) -> None:
        """Append the path and the name of the file to save the result in, and the button which saves it.

        :param dialog: (TagNode) The dialog of the result

        """
        _result = self._extras[tailorphon_extras.result]
        _fieldset = swappTailorphonTags.create_fieldset(dialog.identifier, None, MSG_SAVE_RESULT)
        dialog.append_child(_fieldset)

        if _result["accepted"] is False:
            _text = html.escape(MSG_ERRORS["too_many_pairs"])
            _p = HTMLNode(_fieldset.identifier, None, "p", value=_text)
            _fieldset.append_child(_p)

        # Online, the file is downloaded: the user only chooses its name.
        if _result["local"] is True:
            swappTailorphonTags.append_input(_fieldset, "tailorphon_path", MSG_PATH)

        swappTailorphonTags.append_input(_fieldset, "tailorphon_name", MSG_NAME)

        # The button has the same text as the one of the menu which saves the dictionary.
        _name = tailorphon_actions.save.get_name()
        _text = MSG_MENU_ACTIONS[_name]
        _task = tailorphon_actions.save_result.get_name()
        _button = swappTailorphonTags.create_task_button(_fieldset.identifier, None, _text, _task)

        if _result["accepted"] is False:
            _button.add_attribute("disabled", None)

        _fieldset.append_child(_button)

    # -----------------------------------------------------------------------

    def __append_creation(self, dialog: TagNode) -> None:
        """Append the code of the dictionary to create with the result, and the button which creates it.

        :param dialog: (TagNode) The dialog of the result

        """
        _fieldset = swappTailorphonTags.create_fieldset(dialog.identifier, None, MSG_CREATE_DICTIONARY)
        dialog.append_child(_fieldset)

        _input = swappTailorphonTags.append_input(_fieldset, "tailorphon_new_code", MSG_CREATE_CODE)
        _input.add_attribute("aria-describedby", "tailorphon_new_code_help")

        _help = HTMLNode(_fieldset.identifier, None, "p", value=MSG_CREATE_CODE_HELP,
                         attributes={"id": "tailorphon_new_code_help"})
        _fieldset.append_child(_help)

        _task = tailorphon_actions.create_from_result.get_name()
        _button = swappTailorphonTags.create_task_button(_fieldset.identifier, None, MSG_CREATE_NEW_DICTIONARY, _task)

        # Nothing was found: there is nothing to create a dictionary with.
        if len(self._extras[tailorphon_extras.result]["rows"]) == 0:
            _button.add_attribute("disabled", None)

        _fieldset.append_child(_button)
