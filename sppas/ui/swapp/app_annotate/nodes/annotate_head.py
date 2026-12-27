"""
:filename: sppas.ui.swapp.app_annotate.nodes.annotate_head.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The head of a panel of the Annotate application, with the way back to the six steps.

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

# ---------------------------------------------------------------------------

MSG_BACK = _("Back")

# ---------------------------------------------------------------------------


def append_head(panel: TagNode, title_id: str, title: str, available: bool = True) -> None:
    """Append the button which comes back to the six steps, and the title of a panel.

    :param panel: (TagNode) The panel
    :param title_id: (str) Identifier of the title
    :param title: (str) The title
    :param available: (bool) The way back is available; it is offered and not available otherwise

    """
    _head = TagNode(panel.identifier, None, "div", attributes={"class": "annotate-head"})
    panel.append_child(_head)
    _attributes = {"type": "submit", "form": "annotate_form", "name": "event_bake",
                   "value": "annotate_steps", "data-icon": "arrow-up"}
    if available is False:
        _attributes["disabled"] = None
    _back = TagNode(_head.identifier, None, "button", attributes=_attributes)
    _head.append_child(_back)
    _back.append_child(HTMLNode(_back.identifier, None, "span", value=MSG_BACK))
    _head.append_child(HTMLNode(_head.identifier, None, "h3", value=title, attributes={"id": title_id}))
