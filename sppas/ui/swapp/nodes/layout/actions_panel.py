# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.nodes.layout.actions_panel.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The buttons of actions, side by side, with the class actions-panel.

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

from ..buttons.action_button import swappActionButton

# ---------------------------------------------------------------------------


class swappActionsPanel(HTMLNode):
    """Represent the buttons of actions, side by side.

    The buttons are on one line, and go to the next one if there is not
    enough room. They have the same margin, whether they send a form or not.

    HTML serialized result, with two actions:
        <section class="actions-panel">
            <button class="action-button" type="button" data-icon="cancel">Cancel</button>
            <button class="action-button" type="submit" data-icon="valid">Okay</button>
        </section>

    """

    def __init__(self, parent: str, identifier: str | None = None):
        """Create the node of a panel, with no action.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str | None) Identifier of the panel, None if it has none

        """
        super(swappActionsPanel, self).__init__(parent, identifier, "section")
        if identifier is not None:
            self.set_attribute("id", identifier)
        self.set_attribute("class", "actions-panel")

    # -----------------------------------------------------------------------

    def append_action(self, identifier: str | None, text: str, attributes: dict = dict()) -> swappActionButton:
        """Append the button of an action to the panel.

        :param identifier: (str | None) Identifier of the button, None if it has none
        :param text: (str) What the button says
        :param attributes: (dict) The other attributes of the button. A class is added to its own.
        :return: (swappActionButton) The button

        """
        _button = swappActionButton(self.identifier, identifier, text, attributes)
        self.append_child(_button)
        return _button
