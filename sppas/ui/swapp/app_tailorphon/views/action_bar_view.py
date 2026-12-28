"""
:filename: sppas.ui.swapp.app_tailorphon.views.action_bar_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The actions on the dictionary, above its table.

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

from ..tailorphon_msg import MSG_ACTION_BAR
from ..tailorphon_msg import MSG_ACTIONS
from ..tailorphon_msg import MSG_DOMAINS

from .base_part_view import swappBasePartView

# ---------------------------------------------------------------------------


class swappActionBarView(swappBasePartView):
    """The buttons of the actions on the dictionary, above its table.

    The actions are grouped by domain: consultation, modification, verification,
    and so on. There is a first row with one button for each domain, then one
    section for each domain, with the buttons of its actions. A section is hidden
    until the user clicks the button of its domain.

    The button of an action sends the task itself, or asks for a form if the action
    requires something of the user. In both cases, the page stays the same. The
    button of an action which is not available is disabled, and it is never removed.

    The whole part is hidden while no dictionary is open.

    """

    def create(self) -> TagNode:
        """Return the actions, hidden while no dictionary is open (TagNode)."""
        _bar = TagNode(self._parent, "tailorphon_action_bar", "section",
                       attributes={"id": "tailorphon_action_bar", "aria-label": MSG_ACTION_BAR})
        if self._record.is_open() is False:
            _bar.add_attribute("hidden", None)
        # The buttons of the domains are all together, before the sections they show.
        _domains = TagNode(_bar.identifier, None, "div", attributes={"class": "wrap-panel"})
        _bar.append_child(_domains)
        for _domain in MSG_DOMAINS:
            # The section stays open if the current action is one of this domain.
            _shown = self._extras["asked"] in swappActionBarView.__get_tasks(_domain)
            _domains.append_child(HTMLNode(_domains.identifier, None, "button", value=MSG_DOMAINS[_domain],
                                           attributes={"type": "button", "aria-expanded": str(_shown).lower(),
                                                       "aria-controls": "tailorphon_action_bar_" + _domain}))
        for _domain in MSG_DOMAINS:
            _bar.append_child(self.__create_domain(_bar.identifier, _domain))
        return _bar

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __get_tasks(domain: str) -> tuple:
        """Return the tasks of the actions of a domain, in the order they are shown.

        :param domain: (str) The functional domain
        :return: (tuple of str)

        """
        return {
            "consultation": ("look_up", "extract", "syllabify", "rewrite", "distribution", "homophones",
                             "minimal_pairs", "orthographic_neighbors", "pronunciation_neighbors"),
            "modification": ("add_token", "remove_token", "remove_tokens", "add_pronunciation",
                             "change_pronunciation", "remove_pronunciation", "remove_pronunciations", "restore"),
            "verification": ("suspicious_pronunciations", "words_without_pronunciation"),
            "suggestion": ("suggest",),
            "rules": ("write_rule", "apply_rules"),
            "corpus": ("missing_tokens", "faked_spellings", "chosen_variants")
        }[domain]

    # -----------------------------------------------------------------------

    def __create_domain(self, parent: str, domain: str) -> TagNode:
        """Return the actions of a domain, hidden unless the user asked for one of them.

        :param parent: (str) Identifier of the parent node
        :param domain: (str) The functional domain
        :return: (TagNode)

        """
        _identifier = "tailorphon_action_bar_" + domain
        _section = TagNode(parent, _identifier, "section",
                           attributes={"id": _identifier, "aria-label": MSG_DOMAINS[domain]})
        if self._extras["asked"] not in swappActionBarView.__get_tasks(domain):
            _section.add_attribute("hidden", None)
        _buttons = TagNode(_section.identifier, None, "div", attributes={"class": "wrap-panel"})
        _section.append_child(_buttons)
        for _task in swappActionBarView.__get_tasks(domain):
            _button = HTMLNode(_buttons.identifier, None, "button", value=MSG_ACTIONS[_task],
                               attributes={"type": "submit", "form": "tailorphon_form", "name": "event_name",
                                           "value": self._record.get_button_task(_task)})
            if _task not in self._extras["relevant"]:
                _button.add_attribute("disabled", None)
            _buttons.append_child(_button)
        return _section
