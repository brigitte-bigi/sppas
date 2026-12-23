# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.services.process.process_dialog.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Modal dialog of the progress of a long process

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

from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from ...nodes import swappProgressBar

from .process import swappProcess
from .process_settings import swappProcessSettings

# ---------------------------------------------------------------------------

MSG_INTERRUPTED = _("The process was interrupted: SPPAS has had no news of it for too long.")
MSG_NOT_ANSWERING = _("SPPAS does not answer any more. The process may be interrupted.")

# The field which carries the name of the process, the same for every app.
PROCESS_FIELD = "swapp_process"

# ---------------------------------------------------------------------------


class swappProgressDialog(TagNode):
    """Modal dialog of the progress of a long process, the same for every app.

    It shows what is being done, which names the dialog, how far it has gone,
    what is said more of it, then what the app appends to its place. It holds
    nothing which closes it. It is written closed: the script of the page
    shows it, and closes it at the end.

    """

    ID = "progress_dialog"

    def __init__(self, parent: str, form_id: str, process: swappProcess, label: str):
        """Create the dialog, which shows where the process stands.

        :param parent: (str) Identifier of the node the dialog is appended to
        :param form_id: (str) Identifier of the form of the app, empty if it has none
        :param process: (swappProcess) The process to be followed
        :param label: (str) What the percent measures; it is the header until the process gives one
        :raises: OSError: The file of the process exists, and it can't be read

        """
        super(swappProgressDialog, self).__init__(parent, swappProgressDialog.ID, "dialog")
        self.set_attribute("id", swappProgressDialog.ID)
        self.set_attribute("aria-labelledby", "progress_header")
        self.set_attribute("data-question-interval", str(swappProcessSettings.get_question_interval()))
        self.set_attribute("data-interrupted-after", str(swappProcessSettings.get_interrupted_after()))

        self.__append_progress(process, label)

        self.__place = TagNode(self.identifier, None, "div")
        self.append_child(self.__place)

        self.__append_sentence("process-interrupted", MSG_INTERRUPTED)
        self.__append_sentence("process-not-answering", MSG_NOT_ANSWERING)
        self.__append_name(process.get_name(), form_id)

    # -----------------------------------------------------------------------

    def get_place(self) -> TagNode:
        """Return the node the app appends to what is followed while the process goes.

        :return: (TagNode)

        """
        return self.__place

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_progress(self, process: swappProcess, label: str) -> None:
        """Append the progress bar, which shows where the process stands.

        :param process: (swappProcess) The process to be followed
        :param label: (str) What the percent measures

        """
        _percent, _header, _text, _finished = process.read()
        if len(_header) == 0:
            _header = label

        _progress = swappProgressBar(self.identifier)
        _progress.set_header(html.escape(_header, quote=True))
        _progress.update(_percent, html.escape(_text, quote=True))
        _node = _progress.get_node()
        _node.get_child("percent_progress").set_attribute("aria-label", html.escape(label, quote=True))
        self.append_child(_node)

    # -----------------------------------------------------------------------

    def __append_sentence(self, name: str, sentence: str) -> None:
        """Append a sentence, hidden: the script says it if the process does not end.

        :param name: (str) Class of the sentence, by which the script finds it
        :param sentence: (str) What is said

        """
        self.append_child(HTMLNode(self.identifier, None, "p", value=sentence,
                                   attributes={"class": name, "hidden": None}))

    # -----------------------------------------------------------------------

    def __append_name(self, name: str, form_id: str) -> None:
        """Append the field which carries the name of the process.

        :param name: (str) Name of the process
        :param form_id: (str) Identifier of the form of the app, empty if it has none

        """
        _field = EmptyNode(self.identifier, None, "input",
                           attributes={"type": "hidden", "name": PROCESS_FIELD, "value": name})
        if len(form_id) > 0:
            _field.set_attribute("form", form_id)
        self.append_child(_field)
