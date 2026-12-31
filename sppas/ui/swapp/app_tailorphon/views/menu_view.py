"""
:filename: sppas.ui.swapp.app_tailorphon.views.menu_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The menu of Tailorphon.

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

from sppas.ui.swapp.nodes import swappActionButton

from ..models.action import swappAction
from ..models.actions import tailorphon_actions
from ..tailorphon_extras import tailorphon_extras
from ..tailorphon_msg import MSG_MENU
from ..tailorphon_msg import MSG_MENU_ACTIONS

from .base_part_view import swappBasePartView
from .nodes.tags import swappTailorphonTags

# ---------------------------------------------------------------------------


class swappMenuView(swappBasePartView):
    """The menu of Tailorphon: import, open, create, save and export a dictionary.

    These five buttons are always visible, at the top of the page. The ones to
    import, to open, to create and to export show the form of their action, and hide
    it with a second click. The other one saves the dictionary. The button of an
    action which is not available is disabled.

    The menu is also the HTML form of Tailorphon. All the other fields and buttons
    belong to it, wherever they are, with their attribute "form". That's why it has the
    hidden fields with what the page has to transmit at each request.

    The browser must not verify the fields, because the ones of all the actions are
    in this form: the server says what is wrong.

    """

    def create(self) -> TagNode:
        """Return the menu, with what the page transmits (TagNode)."""
        _menu = TagNode(self._parent, "tailorphon_form", "form",
                        attributes={"id": "tailorphon_form", "method": "post", "class": "wrap-panel",
                                    "aria-label": MSG_MENU, "novalidate": None})

        # The action to import a dictionary is answered with the whole page.
        self.__append_button(_menu, tailorphon_actions.import_dictionary, "import", "event_bake",
                             "tailorphon_files_panel tailorphon_import_panel")
        self.__append_button(_menu, tailorphon_actions.open, "open", "event_name", "tailorphon_open_panel")
        self.__append_button(_menu, tailorphon_actions.create, "add", "event_name", "tailorphon_create_panel")
        self.__append_button(_menu, tailorphon_actions.save, "save", "event_name")
        self.__append_button(_menu, tailorphon_actions.export, "export", "event_name", "tailorphon_action_form")

        # The server keeps nothing between two requests: the page transmits the folder of the session, and
        # what it shows.
        _carried = self._record.serialize_page()
        for _name in _carried:
            _hidden = swappTailorphonTags.create_hidden(_menu.identifier, _name, _carried[_name])
            _menu.append_child(_hidden)

        return _menu

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_button(self, menu: TagNode, action: swappAction, icon: str, event: str,
                        controls: str = "") -> None:
        """Append the button of an action.

        :param menu: (TagNode) The menu
        :param action: (swappAction) The action
        :param icon: (str) The name of the icon of Whakerexa
        :param event: (str) The event under which the task is sent
        :param controls: (str) The identifiers of the parts of the page the button shows, empty if none

        """
        _name = action.get_name()
        _attributes = {"type": "submit", "name": event, "value": action.get_button_task(), "data-icon": icon}
        _button = swappActionButton(menu.identifier, None, MSG_MENU_ACTIONS[_name], _attributes)

        # A screen reader needs to know which part of the page the button shows, and if it is visible.
        if len(controls) > 0:
            _asked = self._extras[tailorphon_extras.asked]
            _expanded = "false"

            # The form of an action which is given something is never in a page which is asked for whole.
            if action.does(_asked) is True and action.has_form() is False:
                _expanded = "true"

            _button.add_attribute("aria-controls", controls)
            _button.add_attribute("aria-expanded", _expanded)

        if _name not in self._extras[tailorphon_extras.relevant]:
            _button.add_attribute("disabled", None)

            # The page has a text which says why no dictionary can be opened.
            if action is tailorphon_actions.open:
                _button.add_attribute("aria-describedby", "tailorphon_open_state")

        menu.append_child(_button)
