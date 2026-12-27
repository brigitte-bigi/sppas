"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_criterionline.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A criterion in the page of the Tailorphon application.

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

from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from ...nodes import swappSwitchLabel

from ..types.tailorphon_columns import swappColumns
from ..types.tailorphon_criterion import swappCriterion
from ..types.tailorphon_enumeration import swappEnumeration
from ..types.tailorphon_fields import swappFields
from ..types.tailorphon_functions import swappFunctions
from ..types.tailorphon_identifiers import swappIdentifiers

from .tailorphon_choicefield import swappChoiceField
from .tailorphon_inputfield import swappInputField

# ---------------------------------------------------------------------------

MSG_CRITERION = _("Criterion {:d}")
MSG_COLUMN = _("What the criterion bears on")
MSG_FUNCTION = _("The function")
MSG_NOT = _("not")
MSG_VALUE = _("The value")

# ---------------------------------------------------------------------------


class swappCriterionLine(TagNode):
    """One criterion.

    What it bears on, named as the column of a table, a column that is not
    relevant being disabled; the function, in words, "is exactly" by
    default; its negation, by a switch; and the value.

    """

    def __init__(self, parent: str, rank: int, columns: list, criterion: swappCriterion):
        """Create the line of one criterion.

        :param parent: (str) Identifier of the node the line is appended to
        :param rank: (int) The number of the criterion, from 1, which ends the names of its fields
        :param columns: (list of str) What a criterion can bear on
        :param criterion: (swappCriterion) The criterion

        """
        super(swappCriterionLine, self).__init__(parent, None, "div",
                                                 attributes={"class": "flex-panel", "role": "group",
                                                             "aria-label": MSG_CRITERION.format(rank)})
        _functions = swappFunctions()
        self.__append_choice(swappFields.of(swappFields.CRITERION_COLUMN, rank), MSG_COLUMN, swappColumns(),
                             columns, criterion.get_column())
        self.__append_choice(swappFields.of(swappFields.CRITERION_FUNCTION, rank), MSG_FUNCTION, _functions,
                             _functions.get_compared(), criterion.get_function())

        _item = self.__append_item("width_10")
        _switch = swappSwitchLabel(_item.identifier, swappFields.of(swappFields.CRITERION_NEGATED, rank),
                                   criterion.is_negated(), {"form": swappIdentifiers.FORM})
        _item.append_child(_switch)
        _item.append_child(_switch.get_text_label(MSG_NOT))

        _item = self.__append_item("width_30")
        _value = swappInputField(_item.identifier, swappFields.of(swappFields.CRITERION_VALUE, rank),
                                 criterion.get_value())
        _value.add_attribute("aria-label", MSG_VALUE)
        _item.append_child(_value)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_item(self, width: str) -> TagNode:
        """Append a part of the line, and return it.

        :param width: (str) The class of its width
        :return: (TagNode)

        """
        _item = TagNode(self.identifier, None, "div", attributes={"class": "flex-item " + width})
        self.append_child(_item)

        return _item

    # -----------------------------------------------------------------------

    def __append_choice(self, field: str, label: str, choices: swappEnumeration, relevant: list,
                        chosen: str) -> None:
        """Append a choice.

        :param field: (str) The name of the field
        :param label: (str) What the field is
        :param choices: (swappEnumeration) The choices
        :param relevant: (list of str) The ones which are relevant, the others being disabled
        :param chosen: (str) The one which is chosen

        """
        _item = self.__append_item("width_30")
        _choice = swappChoiceField(_item.identifier, field)
        _choice.add_attribute("aria-label", label)
        _item.append_child(_choice)
        for _name in choices:
            _choice.append_choice(_name, choices.get_text(_name), _name == chosen, _name in relevant)
