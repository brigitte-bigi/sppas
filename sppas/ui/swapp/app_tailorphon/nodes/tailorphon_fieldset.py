"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_fieldset.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A group of fields of the Tailorphon application.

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
from whakerpy.htmlmaker import TagNode

from .tailorphon_choicefield import swappChoiceField
from .tailorphon_inputfield import swappInputField

# ---------------------------------------------------------------------------


class swappFieldset(TagNode):
    """Fields, each one after its label, named by a legend."""

    def __init__(self, parent: str, identifier: str | None, legend: str):
        """Create a group, with no field.

        :param parent: (str) Identifier of the node the group is appended to
        :param identifier: (str | None) Identifier of the group, None if it has none
        :param legend: (str) What the fields are for

        """
        super(swappFieldset, self).__init__(parent, identifier, "fieldset")
        if identifier is not None:
            self.set_attribute("id", identifier)
        self.append_child(HTMLNode(self.identifier, None, "legend", value=legend))

    # -----------------------------------------------------------------------

    def append_input(self, name: str, label: str, value: str = "",
                     input_type: str = swappInputField.TEXT) -> swappInputField:
        """Append a field the user writes in, after its label.

        :param name: (str) The name of the field, which is also its identifier
        :param label: (str) What the field is
        :param value: (str) What the field holds at first
        :param input_type: (str) TEXT or NUMBER of swappInputField
        :return: (swappInputField)

        """
        self.__append_label(name, label)
        _input = swappInputField(self.identifier, name, value, input_type)
        self.append_child(_input)

        return _input

    # -----------------------------------------------------------------------

    def append_select(self, name: str, label: str) -> swappChoiceField:
        """Append a field the user chooses a value in, after its label, with no choice.

        :param name: (str) The name of the field, which is also its identifier
        :param label: (str) What the field is
        :return: (swappChoiceField)

        """
        self.__append_label(name, label)
        _choice = swappChoiceField(self.identifier, name)
        self.append_child(_choice)

        return _choice

    # -----------------------------------------------------------------------

    def __append_label(self, name: str, label: str) -> None:
        """Append the label of a field.

        :param name: (str) The name of the field
        :param label: (str) What the field is

        """
        self.append_child(HTMLNode(self.identifier, None, "label", value=label, attributes={"for": name}))
