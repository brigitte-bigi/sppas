# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.nodes.layout.panels_list.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A list of panels, each one in columns, with the class panels-list.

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

from ..inputs.switch_label import swappSwitchLabel

# ---------------------------------------------------------------------------


class swappPanelsList(HTMLNode):
    """Represent a list whose items are panels, one under the other.

    Each item is a swappPanelItem.

    HTML serialized result, with no item:
        <ul id="the_list" class="panels-list"></ul>

    """

    def __init__(self, parent: str, identifier: str | None, attributes: dict = dict()):
        """Create the node of a list, with no item.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str | None) Identifier of the list, None if it has none
        :param attributes: (dict) The other attributes of the list. A class is added to its own.

        """
        super(swappPanelsList, self).__init__(parent, identifier, "ul")
        if identifier is not None:
            self.set_attribute("id", identifier)
        self.set_attribute("class", "panels-list")
        for _key in attributes:
            if _key == "class":
                self.add_attribute("class", attributes["class"])
            else:
                self.set_attribute(_key, attributes[_key])

# ---------------------------------------------------------------------------


class swappPanelItem(HTMLNode):
    """Represent an item of a list of panels: its content is in columns.

    The columns are aligned from one item to the next: the items of a list
    have the same columns, with the same widths, in the same order.

    HTML serialized result, with a column which holds a name:
        <li>
            <div class="flex-panel">
                <div class="flex-item width_25">
                    <p class="panels-name">
                        <label class="switch" for="the_field"> ... </label>
                        <label for="the_field">The name</label>
                    </p>
                </div>
            </div>
        </li>

    """

    # The widths a column can have, in percent of the item. A column of 65
    # takes what the other ones leave.
    WIDTHS = (10, 25, 45, 65)

    # -----------------------------------------------------------------------

    def __init__(self, parent: str):
        """Create the node of an item, with no column.

        :param parent: (str) Identifier of the list

        """
        super(swappPanelItem, self).__init__(parent, None, "li")
        self.__columns = HTMLNode(self.identifier, None, "div", attributes={"class": "flex-panel"})
        self.append_child(self.__columns)

    # -----------------------------------------------------------------------

    def append_column(self, width: int) -> HTMLNode:
        """Append a column to the item, after the ones it already has.

        :param width: (int) Width of the column, one of WIDTHS
        :return: (HTMLNode) The column, which is empty
        :raises: ValueError: The width is not one of WIDTHS

        """
        if width not in swappPanelItem.WIDTHS:
            raise ValueError("Expected a width in {:s}. Got {:s} instead."
                             "".format(str(swappPanelItem.WIDTHS), str(width)))
        _column = HTMLNode(self.__columns.identifier, None, "div",
                           attributes={"class": "flex-item width_{:d}".format(width)})
        self.__columns.append_child(_column)
        return _column

    # -----------------------------------------------------------------------

    @staticmethod
    def append_name(column: HTMLNode, identifier: str, text: str, checked: bool = False,
                    attributes: dict = dict()) -> HTMLNode:
        """Append the name of the item to a column, after the switch it names.

        :param column: (HTMLNode) A column of the item
        :param identifier: (str) Identifier of the checkbox of the switch, and its name
        :param text: (str) The name of the item
        :param checked: (bool) The switch is on
        :param attributes: (dict) The other attributes of the checkbox
        :return: (HTMLNode) The label which holds the name

        """
        _p = HTMLNode(column.identifier, None, "p", attributes={"class": "panels-name"})
        column.append_child(_p)
        _switch = swappSwitchLabel(_p.identifier, identifier, checked, attributes)
        _p.append_child(_switch)
        _label = _switch.get_text_label(text)
        _p.append_child(_label)
        return _label
