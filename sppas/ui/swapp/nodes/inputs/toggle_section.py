# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.nodes.inputs.toggle_section.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A group of choices, with the class toggle-group of Whakerexa.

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
from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLNode

# ---------------------------------------------------------------------------


class swappToggleSection(HTMLNode):
    """Represent a group of choices, only one of them being checked.

    HTML serialized result, with one choice:
        <section class="toggle-group" role="radiogroup" aria-label="Panels to display">
            <label class="menuitem" for="view_left">
                <input type="radio" id="view_left" name="view" value="left" checked />
                <span>Left</span>
            </label>
        </section>

    """

    def __init__(self, parent: str, identifier: str | None, name: str, text: str, attributes: dict = dict()):
        """Create the node of a group, with no choice.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str | None) Identifier of the group, None if it has none
        :param name: (str) Name of the field the choices give a value to
        :param text: (str) What the choice is about
        :param attributes: (dict) The other attributes of the group. A class is added to its own.

        """
        super(swappToggleSection, self).__init__(parent, identifier, "section")
        if identifier is not None:
            self.set_attribute("id", identifier)
        self.set_attribute("class", "toggle-group")
        self.set_attribute("role", "radiogroup")
        self.set_attribute("aria-label", text)
        for _key in attributes:
            if _key == "class":
                self.add_attribute("class", attributes["class"])
            else:
                self.set_attribute(_key, attributes[_key])
        self.__name = name

    # -----------------------------------------------------------------------

    def append_choice(self, identifier: str, value: str, text: str, checked: bool = False,
                      attributes: dict = dict()) -> HTMLNode:
        """Append a choice to the group.

        :param identifier: (str) Identifier of the radio button
        :param value: (str) Value of the field when this choice is checked
        :param text: (str) What the choice says
        :param checked: (bool) This choice is the checked one
        :param attributes: (dict) The other attributes of the radio button
        :return: (HTMLNode) The label which holds the radio button and its text

        """
        _label = HTMLNode(self.identifier, None, "label", attributes={"class": "menuitem", "for": identifier})
        self.append_child(_label)

        _radio = EmptyNode(_label.identifier, identifier, "input",
                           attributes={"type": "radio", "id": identifier, "name": self.__name, "value": value})
        for _key in attributes:
            _radio.set_attribute(_key, attributes[_key])
        if checked is True:
            _radio.set_attribute("checked", None)
        _label.append_child(_radio)
        _label.append_child(HTMLNode(_label.identifier, None, "span", value=text))
        return _label
