# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.nodes.buttons.action_button.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The button of an action, with the class action-button.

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


class swappActionButton(HTMLNode):
    """Represent the button of an action.

    HTML serialized result:
        <button class="action-button" type="button">Save</button>

    """

    def __init__(self, parent: str, identifier: str | None, text: str | None = None, attributes: dict = dict()):
        """Create a button node. Default type is 'button'.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str | None) Identifier of the button, None if it has none
        :param text: (str | None) What the button says, None if it is in a child node
        :param attributes: (dict) The other attributes of the button. A class is added to its own.

        """
        super(swappActionButton, self).__init__(parent, identifier, "button", value=text)
        if identifier is not None:
            self.set_attribute("id", identifier)
        self.set_attribute("class", "action-button")
        self.set_attribute("type", "button")
        for _key in attributes:
            if _key == "class":
                self.add_attribute("class", attributes["class"])
            else:
                self.set_attribute(_key, attributes[_key])
