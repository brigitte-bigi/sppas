"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_actionbar.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The actions on the dictionary of the Tailorphon application.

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

from sppas.ui import _

from ..types.tailorphon_actions import swappActions
from ..types.tailorphon_events import swappEvents
from ..types.tailorphon_identifiers import swappIdentifiers

# ---------------------------------------------------------------------------

MSG_ACTION_BAR = _("Actions on the dictionary")

# ---------------------------------------------------------------------------


class swappActionBar(TagNode):
    """The actions on the dictionary, just above its table.

    One button for each functional domain, then the actions of each domain,
    which are hidden until the user clicks the button of the domain. This
    button is a disclosure button: it names the actions it shows, and says
    whether they are shown. The actions of the domain of the one the user
    asked for stay shown. An action that is not relevant is disabled.

    The button of an action which is given something asks for its form, and
    the one of an action which is given nothing sends the task itself: the
    page stays the same.

    """

    ID = "tailorphon_action_bar"

    def __init__(self, parent: str, relevant: list, asked: str, shown: bool):
        """Create the actions on the dictionary.

        :param parent: (str) Identifier of the node the actions are appended to
        :param relevant: (list of str) The tasks of the actions which are relevant
        :param asked: (str) The task of the action the user asked for, empty if none
        :param shown: (bool) A dictionary is open

        """
        super(swappActionBar, self).__init__(parent, swappActionBar.ID, "section",
                                             attributes={"id": swappActionBar.ID, "aria-label": MSG_ACTION_BAR})
        if shown is False:
            self.add_attribute("hidden", None)

        _actions = swappActions()
        _shown_domain = _actions.get_domain_of(asked)
        _domains = TagNode(self.identifier, None, "div", attributes={"class": "wrap-panel"})
        self.append_child(_domains)
        for _domain in _actions:
            _domains.append_child(HTMLNode(_domains.identifier, None, "button", value=_actions.get_text(_domain),
                                           attributes={"type": "button",
                                                       "aria-expanded": str(_domain == _shown_domain).lower(),
                                                       "aria-controls": swappActionBar.__get_identifier(_domain)}))
        for _domain in _actions:
            self.__append_actions(_actions, _domain, relevant, _domain == _shown_domain)

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_identifier(domain: str) -> str:
        """Return the identifier of the actions of a domain.

        :param domain: (str) The domain
        :return: (str)

        """
        return swappActionBar.ID + "_" + domain

    # -----------------------------------------------------------------------

    def __append_actions(self, actions: swappActions, domain: str, relevant: list, shown: bool) -> None:
        """Append the actions of a domain.

        :param actions: (swappActions) The actions of each domain
        :param domain: (str) The domain
        :param relevant: (list of str) The tasks of the actions which are relevant
        :param shown: (bool) The user asked for one of them

        """
        _identifier = swappActionBar.__get_identifier(domain)
        _section = TagNode(self.identifier, _identifier, "section",
                           attributes={"id": _identifier, "aria-label": actions.get_text(domain)})
        if shown is False:
            _section.add_attribute("hidden", None)
        self.append_child(_section)

        _buttons = TagNode(_section.identifier, None, "div", attributes={"class": "wrap-panel"})
        _section.append_child(_buttons)
        for _action in actions.get_actions(domain):
            _button = HTMLNode(_buttons.identifier, None, "button", value=_action.get_text(),
                               attributes={"type": "submit", "form": swappIdentifiers.FORM,
                                           "name": swappEvents.CHANGE, "value": _action.get_button_task()})
            if _action.get_name() not in relevant:
                _button.add_attribute("disabled", None)
            _buttons.append_child(_button)
