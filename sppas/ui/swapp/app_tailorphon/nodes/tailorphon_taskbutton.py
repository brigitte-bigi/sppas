"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_taskbutton.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A button of the Tailorphon application which sends a task.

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

from ..types.tailorphon_events import swappEvents
from ..types.tailorphon_identifiers import swappIdentifiers

# ---------------------------------------------------------------------------


class swappTaskButton(HTMLNode):
    """The button which sends the task of a form, the page staying the same."""

    def __init__(self, parent: str, identifier: str | None, text: str, task: str):
        """Create the button of a task.

        :param parent: (str) Identifier of the node the button is appended to
        :param identifier: (str | None) Identifier of the button, None if it has none
        :param text: (str) What the button says
        :param task: (str) The task the button sends

        """
        super(swappTaskButton, self).__init__(parent, identifier, "button", value=text)
        if identifier is not None:
            self.add_attribute("id", identifier)
        self.add_attribute("type", "submit")
        self.add_attribute("form", swappIdentifiers.FORM)
        self.add_attribute("name", swappEvents.CHANGE)
        self.add_attribute("value", task)
