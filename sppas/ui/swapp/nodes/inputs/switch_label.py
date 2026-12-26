# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.nodes.inputs.switch_label.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A switch, with the class switch of Whakerexa.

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


class swappSwitchLabel(HTMLNode):
    """Represent a switch: a label which holds a checkbox and its slider.

    The switch is of a fixed width and holds nothing but its slider: what
    names it is a label of its own, beside it, given by get_text_label().

    HTML serialized result:
        <label class="switch" for="the_field">
            <input type="checkbox" role="switch" id="the_field" name="the_field" value="True" />
            <span class="switch-slider switch-no-text round"></span>
        </label>

    """

    def __init__(self, parent: str, identifier: str, checked: bool = False, attributes: dict = dict()):
        """Create the node of a switch.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str) Identifier of the checkbox, and its name
        :param checked: (bool) The switch is on
        :param attributes: (dict) The other attributes of the checkbox

        """
        super(swappSwitchLabel, self).__init__(parent, None, "label",
                                               attributes={"class": "switch", "for": identifier})
        self.__field = identifier

        _input = EmptyNode(self.identifier, identifier, "input",
                           attributes={"type": "checkbox", "role": "switch", "id": identifier,
                                       "name": identifier, "value": "True"})
        for _key in attributes:
            _input.set_attribute(_key, attributes[_key])
        if checked is True:
            _input.set_attribute("checked", None)
        self.append_child(_input)
        self.append_child(HTMLNode(self.identifier, None, "span",
                                   attributes={"class": "switch-slider switch-no-text round"}))

    # -----------------------------------------------------------------------

    def get_text_label(self, text: str) -> HTMLNode:
        """Return the label which names the switch, to be appended after it.

        :param text: (str) What the switch is about
        :return: (HTMLNode) A label with the same parent as the switch

        """
        return HTMLNode(self.get_parent(), None, "label", value=text, attributes={"for": self.__field})
