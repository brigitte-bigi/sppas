"""
:filename: sppas.ui.swapp.app_tailorphon.views.criteria_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The section of the criteria.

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

from sppas.ui.swapp.nodes import swappSwitchLabel
from sppas.ui.swapp.nodes import swappToggleSection

from ..models.action_names import action_names
from ..models.actions import tailorphon_actions
from ..tailorphon_extras import tailorphon_extras
from ..tailorphon_msg import MSG_ACTIONS
from ..tailorphon_msg import MSG_APPLY_ALL
from ..tailorphon_msg import MSG_APPLY_ANY
from ..tailorphon_msg import MSG_COLUMNS
from ..tailorphon_msg import MSG_CRITERION
from ..tailorphon_msg import MSG_CRITERION_COLUMN
from ..tailorphon_msg import MSG_CRITERION_FUNCTION
from ..tailorphon_msg import MSG_CRITERION_NOT
from ..tailorphon_msg import MSG_CRITERION_VALUE
from ..tailorphon_msg import MSG_FUNCTIONS
from ..tailorphon_msg import MSG_KEPT
from ..tailorphon_msg import MSG_KEPT_CHOICES
from ..tailorphon_msg import MSG_ONE_MORE_CRITERION

from .base_part_view import swappBasePartView
from .nodes.tags import swappTailorphonTags

# ---------------------------------------------------------------------------


class swappCriteriaView(swappBasePartView):
    """The form of the actions which are given criteria: to extract tokens, or to remove them.

    There is one line for each criterion: what it bears on, the function which
    compares, a switch to negate it, and the value. A button adds a line. To extract
    tokens, the user chooses to keep all their pronunciations, or only the ones
    which meet the criteria. Two buttons do the search: "Apply all" if all the
    criteria have to be met, and "Apply any" if one of them is enough.

    The section is always in the page, even if it is empty and hidden: the script of
    the page replaces it with the one it receives when the user asks for the form.

    """

    def create(self) -> TagNode:
        """Return the section, hidden, with nothing in it, when no action asks for criteria (TagNode)."""
        _section = TagNode(self._parent, "tailorphon_criteria", "section", attributes={"id": "tailorphon_criteria"})
        _name = self._extras.get(tailorphon_extras.form, "")

        if swappCriteriaView.has_criteria(_name) is False:
            _section.add_attribute("hidden", None)
            return _section

        _action = tailorphon_actions.get(_name)
        _fieldset = swappTailorphonTags.create_fieldset(_section.identifier, None, MSG_ACTIONS[_name])
        _section.append_child(_fieldset)

        for _i, _criterion in enumerate(self._extras[tailorphon_extras.proposed]["criteria"], 1):
            self.__append_criterion(_fieldset, _i, _criterion)

        # This button does not send the form by itself: the script of the page asks for the form with one
        # more line, as the attribute data-asks says it.
        _one_more = HTMLNode(_fieldset.identifier, "tailorphon_one_more_criterion", "button",
                             value=MSG_ONE_MORE_CRITERION)
        _one_more.add_attribute("id", "tailorphon_one_more_criterion")
        _one_more.add_attribute("type", "button")
        _one_more.add_attribute("data-asks", _action.get_next_form_task())
        _fieldset.append_child(_one_more)

        if _action is tailorphon_actions.extract:
            self.__append_kept(_fieldset)

        _all = swappTailorphonTags.create_task_button(_fieldset.identifier, None, MSG_APPLY_ALL, _action.get_name())
        _fieldset.append_child(_all)

        _any = swappTailorphonTags.create_task_button(_fieldset.identifier, None, MSG_APPLY_ANY,
                                                      _action.get_other_task())
        _fieldset.append_child(_any)

        return _section

    # -----------------------------------------------------------------------

    @staticmethod
    def has_criteria(task: str) -> bool:
        """Return True if a task is the one of an action which is given criteria.

        :param task: (str) A task
        :return: (bool)

        """
        if tailorphon_actions.has(task) is False:
            return False

        return action_names.criteria in tailorphon_actions.get(task).get_given()

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_criterion(self, fieldset: TagNode, rank: int, criterion: tuple) -> None:
        """Append the line of a criterion.

        What it bears on, named as the column of a table, a column that is not
        relevant being disabled; the function, in words; its negation, by a
        switch; and the value.

        :param fieldset: (TagNode) The group of the criteria
        :param rank: (int) The number of the criterion
        :param criterion: (tuple) What is compared, the function, with its prefix if it is negated, and the value

        """
        _proposed = self._extras[tailorphon_extras.proposed]
        _column, _function, _value = criterion

        # The negation is the prefix of the function in the criterion, and a switch in the form.
        _name = _function.removeprefix("not_")
        _line = TagNode(fieldset.identifier, None, "div",
                        attributes={"class": "flex-panel", "role": "group", "aria-label": MSG_CRITERION.format(rank)})
        fieldset.append_child(_line)
        self.__append_choice(_line, "tailorphon_criterion_column_{:d}".format(rank), MSG_CRITERION_COLUMN,
                             MSG_COLUMNS, _proposed["columns"], _column)
        self.__append_choice(_line, "tailorphon_criterion_function_{:d}".format(rank), MSG_CRITERION_FUNCTION,
                             MSG_FUNCTIONS, _proposed["functions"], _name)

        _item = self.__append_item(_line, "width_10")
        _switch = swappSwitchLabel(_item.identifier, "tailorphon_criterion_negated_{:d}".format(rank),
                                   _name != _function, {"form": "tailorphon_form"})
        _item.append_child(_switch)
        _item.append_child(_switch.get_text_label(MSG_CRITERION_NOT))

        _item = self.__append_item(_line, "width_30")
        _input = swappTailorphonTags.create_input(_item.identifier, "tailorphon_criterion_value_{:d}".format(rank),
                                                  _value)
        _input.add_attribute("aria-label", MSG_CRITERION_VALUE)
        _item.append_child(_input)

    # -----------------------------------------------------------------------

    def __append_kept(self, fieldset: TagNode) -> None:
        """Append the choice of the pronunciations of the extracted tokens which are kept.

        :param fieldset: (TagNode) The group of the criteria

        """
        _group = swappToggleSection(fieldset.identifier, None, "tailorphon_kept", MSG_KEPT)
        fieldset.append_child(_group)

        _kept = self._extras[tailorphon_extras.proposed]["kept"]
        for _choice in MSG_KEPT_CHOICES:
            _group.append_choice("tailorphon_kept_" + _choice, _choice, MSG_KEPT_CHOICES[_choice],
                                 _choice == _kept, {"form": "tailorphon_form"})

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_item(line: TagNode, width: str) -> TagNode:
        """Append a part of the line of a criterion, and return it.

        :param line: (TagNode) The line
        :param width: (str) The class of Whakerexa which gives its width
        :return: (TagNode)

        """
        _item = TagNode(line.identifier, None, "div", attributes={"class": "flex-item " + width})
        line.append_child(_item)

        return _item

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_choice(line: TagNode, name: str, label: str, texts: dict, relevant: list, chosen: str) -> None:
        """Append a choice to the line of a criterion.

        :param line: (TagNode) The line
        :param name: (str) Name of the field
        :param label: (str) What is chosen
        :param texts: (dict) What can be chosen, in words
        :param relevant: (list of str) What is not disabled
        :param chosen: (str) What is chosen at first

        """
        _item = swappCriteriaView.__append_item(line, "width_30")
        _select = swappTailorphonTags.create_select(_item.identifier, name)
        _select.add_attribute("aria-label", label)
        _item.append_child(_select)

        for _value in texts:
            swappTailorphonTags.append_option(_select, _value, texts[_value], _value == chosen, _value in relevant)
