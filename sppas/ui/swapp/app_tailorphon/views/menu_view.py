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

from ..tailorphon_msg import MSG_MENU
from ..tailorphon_msg import MSG_MENU_ACTIONS

from .base_part_view import swappBasePartView
from .nodes.tags import swappTailorphonTags

# ---------------------------------------------------------------------------


class swappMenuView(swappBasePartView):
    """The menu of Tailorphon: import, open, create, save and export a dictionary.

    These five buttons are always visible, at the top of the page. The ones to
    import, to open and to create show the form of their action, and hide it with a
    second click. The other ones do their action. The button of an action which is
    not available is disabled.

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
        # An action which imports or exports is answered with the whole page.
        self.__append_button(_menu, "import", "import", "event_bake",
                             "tailorphon_files_panel tailorphon_import_panel")
        self.__append_button(_menu, "open", "open", "event_name", "tailorphon_open_panel")
        self.__append_button(_menu, "create", "add", "event_name", "tailorphon_create_panel")
        self.__append_button(_menu, "save", "save", "event_name")
        self.__append_button(_menu, "export", "export", "event_bake")
        # The server keeps nothing between two requests: the page transmits the folder of the session, and
        # what it shows.
        _carried = self._record.serialize_page()
        for _name in _carried:
            _menu.append_child(swappTailorphonTags.create_hidden(_menu.identifier, _name, _carried[_name]))
        return _menu

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_button(self, menu: TagNode, task: str, icon: str, event: str, controls: str = "") -> None:
        """Append the button of an action.

        :param menu: (TagNode) The menu
        :param task: (str) The task of the action
        :param icon: (str) The name of the icon of Whakerexa
        :param event: (str) The event under which the task is sent
        :param controls: (str) The identifiers of the parts of the page the button shows, empty if none

        """
        _button = swappActionButton(menu.identifier, None, MSG_MENU_ACTIONS[task],
                                    {"type": "submit", "name": event, "value": task, "data-icon": icon})
        # A screen reader needs to know which part of the page the button shows, and if it is visible.
        if len(controls) > 0:
            _button.add_attribute("aria-controls", controls)
            _button.add_attribute("aria-expanded", str(self._extras["asked"] == task).lower())
        if task not in self._extras["relevant"]:
            _button.add_attribute("disabled", None)
            # The page has a text which says why no dictionary can be opened.
            if task == "open":
                _button.add_attribute("aria-describedby", "tailorphon_open_state")
        menu.append_child(_button)
