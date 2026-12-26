# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.app_dashboard.nodes.link_button_node.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The button of the Dashboard which leads to the page of an app.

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
from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLNode

# ---------------------------------------------------------------------------


class swappLinkButtonNode(HTMLNode):

    def __init__(self, parent_id, identifier: str, target_page: str):
        """Create a button to redirect to target page with data-href attribute.

        """
        super(swappLinkButtonNode, self).__init__(parent_id, identifier, "button")
        self.add_attribute("id", identifier)
        self.add_attribute("name", identifier)
        self.add_attribute("role", "link")
        self.add_attribute("type", "button")
        if len(target_page.strip()) > 0:
            self.add_attribute("data-href", target_page)

    def set_text(self, text):
        if len(text.strip()) > 0:
            _text = HTMLNode(self.identifier, None, "span", value=text)
            self.append_child(_text)

    def set_icon(self, identifier, full_path):
        _img = EmptyNode(self.identifier, identifier, "img")
        _img.set_attribute('src', full_path)
        _img.set_attribute('alt', "")
        self.append_child(_img)
        return _img
