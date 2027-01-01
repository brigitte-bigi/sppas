"""
:filename: sppas.ui.swapp.app_tailorphon.views.nodes.tags.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The fields and the buttons the parts of the page of Tailorphon are made of.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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

from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError

from ...records.choice_field import swappChoiceField
from ...records.field import swappField

# ---------------------------------------------------------------------------


class swappTailorphonTags:
    """Create the fields and the buttons of the forms of Tailorphon.

    Tailorphon has a single HTML form, the menu, but its fields are everywhere
    in the page. Each field and each button created here has the attribute
    "form" which makes it belong to this form: without it, its value would not
    be sent.

    The name of a field is also its identifier, which its label refers to.

    The methods "append_" add their node to the given one. The methods "create_" only
    return it.

    """

    @staticmethod
    def test_identifier(identifier: str) -> None:
        """Raise an exception if a node can't have this identifier.

        :param identifier: (str) The identifier of a node
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is empty, or it has a whitespace

        """
        if isinstance(identifier, str) is False:
            raise sppasTypeError(identifier, "str")

        # An identifier is a single word: it is the same once it is split at its whitespaces.
        if identifier.split() != [identifier]:
            raise sppasValueError("identifier", identifier)

    # -----------------------------------------------------------------------

    @staticmethod
    def create_fieldset(parent: str, identifier: str | None, legend: str) -> TagNode:
        """Return a group of fields, with no field.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str|None) Identifier of the group, None if nothing names it
        :param legend: (str) What the group is for
        :return: (TagNode)

        """
        _fieldset = TagNode(parent, identifier, "fieldset")

        if identifier is not None:
            _fieldset.set_attribute("id", identifier)

        _legend = HTMLNode(_fieldset.identifier, None, "legend", value=legend)
        _fieldset.append_child(_legend)

        return _fieldset

    # -----------------------------------------------------------------------

    @staticmethod
    def append_input(fieldset: TagNode, field: swappField, label: str, input_type: str = "text") -> EmptyNode:
        """Append a field the user writes in, after its label, and return it.

        :param fieldset: (TagNode) The group of fields
        :param field: (swappField) The field of the record
        :param label: (str) What is written in the field
        :param input_type: (str) The type of the field: a text, or a number
        :return: (EmptyNode)

        """
        swappTailorphonTags.__append_label(fieldset, field.name, label)

        _input = swappTailorphonTags.create_input(fieldset.identifier, field, input_type)
        fieldset.append_child(_input)

        return _input

    # -----------------------------------------------------------------------

    @staticmethod
    def append_select(fieldset: TagNode, field: swappField, label: str) -> TagNode:
        """Append a field the user chooses a value in, after its label, with no value, and return it.

        :param fieldset: (TagNode) The group of fields
        :param field: (swappField) The field of the record
        :param label: (str) What is chosen in the field
        :return: (TagNode)

        """
        swappTailorphonTags.__append_label(fieldset, field.name, label)

        _select = swappTailorphonTags.create_select(fieldset.identifier, field)
        fieldset.append_child(_select)

        return _select

    # -----------------------------------------------------------------------

    @staticmethod
    def create_input(parent: str, field: swappField, input_type: str = "text") -> EmptyNode:
        """Return a field the user writes in, with its value.

        :param parent: (str) Identifier of the parent node
        :param field: (swappField) The field of the record
        :param input_type: (str) The type of the field: a text, or a number, whatever its decimals
        :return: (EmptyNode)

        """
        _value = html.escape(field.value, quote=True)
        _input = EmptyNode(parent, field.name, "input",
                           attributes={"id": field.name, "type": input_type, "name": field.name,
                                       "form": "tailorphon_form", "value": _value})

        # By default, a browser only accepts integers in a number field.
        if input_type == "number":
            _input.add_attribute("step", "any")

        return _input

    # -----------------------------------------------------------------------

    @staticmethod
    def create_select(parent: str, field: swappField) -> TagNode:
        """Return a field the user chooses a value in, with no value.

        :param parent: (str) Identifier of the parent node
        :param field: (swappField) The field of the record
        :return: (TagNode)

        """
        return TagNode(parent, field.name, "select",
                       attributes={"id": field.name, "name": field.name, "form": "tailorphon_form"})

    # -----------------------------------------------------------------------

    @staticmethod
    def append_option(select: TagNode, value: str, text: str, chosen: bool = False, relevant: bool = True) -> None:
        """Append a value the user can choose.

        :param select: (TagNode) The field
        :param value: (str) What is sent
        :param text: (str) What the user reads
        :param chosen: (bool) The value is the one which is chosen at first
        :param relevant: (bool) False if the user can't choose it

        """
        _option = HTMLNode(select.identifier, None, "option", value=html.escape(text),
                           attributes={"value": html.escape(value, quote=True)})

        if chosen is True:
            _option.add_attribute("selected", None)

        if relevant is False:
            _option.add_attribute("disabled", None)

        select.append_child(_option)

    # -----------------------------------------------------------------------

    @staticmethod
    def append_choices(select: TagNode, field: swappChoiceField, texts: dict) -> None:
        """Append the values of a choice, the ones which are disabled too.

        :param select: (TagNode) The field of the page
        :param field: (swappChoiceField) The field of the record, with its choice
        :param texts: (dict) What the user reads, by value

        """
        for _value in field.choice.get_values():
            _is_chosen = _value == field.choice.chosen
            _is_enabled = field.choice.is_enabled(_value)
            swappTailorphonTags.append_option(select, _value, texts[_value], _is_chosen, _is_enabled)

    # -----------------------------------------------------------------------

    @staticmethod
    def create_hidden(parent: str, name: str, value: str) -> EmptyNode:
        """Return a field the user does not see.

        :param parent: (str) Identifier of the parent node
        :param name: (str) Name of the field
        :param value: (str) What is sent
        :return: (EmptyNode)

        """
        return EmptyNode(parent, None, "input",
                         attributes={"type": "hidden", "form": "tailorphon_form", "name": name,
                                     "value": html.escape(value, quote=True)})

    # -----------------------------------------------------------------------

    @staticmethod
    def create_task_button(parent: str, identifier: str | None, text: str, task: str) -> HTMLNode:
        """Return the button which sends a task, the page staying the same.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str|None) Identifier of the button, None if nothing names it
        :param text: (str) What the button says
        :param task: (str) The task it sends
        :return: (HTMLNode)

        """
        _button = HTMLNode(parent, identifier, "button", value=text)

        if identifier is not None:
            _button.add_attribute("id", identifier)

        _button.add_attribute("type", "submit")
        _button.add_attribute("form", "tailorphon_form")
        _button.add_attribute("name", "event_name")
        _button.add_attribute("value", task)

        return _button

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __append_label(fieldset: TagNode, name: str, label: str) -> None:
        """Append the label of a field.

        :param fieldset: (TagNode) The group of fields
        :param name: (str) Name of the field
        :param label: (str) What the label says

        """
        _label = HTMLNode(fieldset.identifier, None, "label", value=label, attributes={"for": name})
        fieldset.append_child(_label)
