"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_menu.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The menu of the Tailorphon application.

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

from ...nodes import swappActionButton

from ..types.tailorphon_identifiers import swappIdentifiers
from ..types.tailorphon_menuactions import swappMenuActions
from ..types.tailorphon_tasks import swappTasks

# ---------------------------------------------------------------------------

MSG_MENU = _("Menu of Tailorphon")

# ---------------------------------------------------------------------------


class swappTailorphonMenu(TagNode):
    """The menu of Tailorphon, which is not the nav of swapp.

    Five actions: the one to import a dictionary, which stands anywhere on
    the disk, and which shows the section of the files, where the user gives
    it, and the form to know its language; the one to open a dictionary of
    SPPAS, which shows the form to know its language; the one to create a
    dictionary, which shows the form to know what it is created from; the
    one to save the dictionary; and the one to export it, which shows the
    form to know how to export it. An action that is not relevant is
    disabled. The menu is the form which carries the record of Tailorphon,
    named for a screen reader, and the row of the buttons, a wrap-panel of
    Whakerexa. The browser does not validate the fields of this form, which
    are the ones of every action: the server says what is refused. Each
    button says what it does and holds the icon of Whakerexa it asks for by
    its name.

    A button which shows a part of the page is a disclosure button: it names
    that part, and says whether it is shown. A second click hides it, and
    sends nothing. The buttons to open a dictionary and to create one ask for
    their form: it is answered alone, and the page stays the same. So does the
    one to save the dictionary, which is answered with a dialog. The one to
    import a dictionary shows the section of the files: it is answered with
    the page.

    """

    def __init__(self, parent: str, relevant: list, asked: str, explained: bool):
        """Create the menu.

        :param parent: (str) Identifier of the node the menu is appended to
        :param relevant: (list of str) The tasks of the actions which are relevant
        :param asked: (str) The task the user asked for, empty if none
        :param explained: (bool) The page says why no dictionary can be opened, in the node OPEN_STATE

        """
        super(swappTailorphonMenu, self).__init__(parent, swappIdentifiers.FORM, "form",
                                                  attributes={"id": swappIdentifiers.FORM, "method": "post",
                                                              "class": "wrap-panel", "aria-label": MSG_MENU,
                                                              "novalidate": None})
        for _task in swappMenuActions():
            _button = self.__create_button(_task, _task == asked)
            if _task not in relevant:
                _button.add_attribute("disabled", None)
            if _task == swappTasks.OPEN and explained is True:
                _button.add_attribute("aria-describedby", swappIdentifiers.OPEN_STATE)
            self.append_child(_button)

    # -----------------------------------------------------------------------

    def __create_button(self, task: str, shown: bool) -> swappActionButton:
        """Return the button of an action.

        :param task: (str) The task the button sends
        :param shown: (bool) What the button shows, if anything, is shown
        :return: (swappActionButton)

        """
        _actions = swappMenuActions()
        _button = swappActionButton(self.identifier, None, _actions.get_text(task),
                                    {"type": "submit", "name": _actions.get_event(task), "value": task,
                                     "data-icon": _actions.get_icon(task)})
        if len(_actions.get_controls(task)) > 0:
            _button.add_attribute("aria-controls", _actions.get_controls(task))
            _button.add_attribute("aria-expanded", str(shown).lower())

        return _button
