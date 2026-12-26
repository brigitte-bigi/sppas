# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.nodes.feedback.message_paragraph.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A message of a page, with the class status-message or missing.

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
from whakerpy.htmlmaker import HTMLNode

# ---------------------------------------------------------------------------


class swappMessageParagraph(HTMLNode):
    """Represent a message written in a page, and not in a dialog.

    It says a status, or what is missing: what keeps a button from answering.

    HTML serialized result:
        <p class="status-message">The choices are saved.</p>
        <p class="missing">No plugin is selected.</p>

    """

    def __init__(self, parent: str, identifier: str | None, text: str, missing: bool = False,
                 attributes: dict = dict()):
        """Create the node of a message.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str | None) Identifier of the message, None if it has none
        :param text: (str) What is said
        :param missing: (bool) The message says what is missing
        :param attributes: (dict) The other attributes of the message. A class is added to its own.

        """
        super(swappMessageParagraph, self).__init__(parent, identifier, "p", value=text)
        if identifier is not None:
            self.set_attribute("id", identifier)
        if missing is True:
            self.set_attribute("class", "missing")
        else:
            self.set_attribute("class", "status-message")
        for _key in attributes:
            if _key == "class":
                self.add_attribute("class", attributes["class"])
            else:
                self.set_attribute(_key, attributes[_key])
