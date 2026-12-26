# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.nodes.buttons.hbutton.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A button node with easy access to icons.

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

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLButtonNode

from ...swapp_core.swapp_utils import swappImagesAccess
from .hlink import swappLink

# ---------------------------------------------------------------------------


class swappHTMLButton(HTMLButtonNode):
    """Represent a button element.

    Overridden for an easier icon access.

    """

    def __init__(self, parent, identifier, attributes=dict()):
        """Create a button node. Default type is 'button'.

        """
        super(swappHTMLButton, self).__init__(parent, identifier, attributes=attributes)

    # -----------------------------------------------------------------------

    def set_icon(self, icon_name, attributes=dict()):
        """Override. Set an icon to the button from its name in the app.

        :param icon_name: (str) Name of an icon in the app.
        :param attributes: (dict).

        """
        icon = swappImagesAccess.get_image_filename(name=icon_name)
        node = HTMLButtonNode.set_icon(self, icon, attributes)
        return node

# ---------------------------------------------------------------------------


class swappHTMLLink(swappLink):
    """Represent a link element carrying the content of a button.

    A card of the Dashboard leads to a page: it is a link, and it holds
    what a button holds -- an icon and a text.

    """

    def __init__(self, parent, identifier, attributes=dict()):
        """Create a link node.

        """
        super(swappHTMLLink, self).__init__(parent, identifier, None, attributes=attributes)

        if self.has_attribute("id") is False:
            self.set_attribute("id", self.identifier)

    # -----------------------------------------------------------------------

    def set_icon(self, icon_name, attributes=dict()):
        """Set an icon to the link from its name in the app.

        :param icon_name: (str) Name of an icon in the app.
        :param attributes: (dict).

        """
        icon = swappImagesAccess.get_image_filename(name=icon_name)
        node = EmptyNode(self.identifier, None, "img")
        node.set_attribute("src", icon)
        node.set_attribute("alt", "")
        for key in attributes:
            node.set_attribute(key, attributes[key])
        self.append_child(node)
        return node

    # -----------------------------------------------------------------------

    def set_text(self, ident, text, attributes=dict()):
        """Set a text to the link.

        :param ident: (str) Identifier for the span text.
        :param text: (str) Link text.
        :param attributes: (dict)

        """
        node = HTMLNode(self.identifier, ident, "span", value=text, attributes=attributes)
        if ident is not None:
            node.set_attribute("id", ident)
            self.set_attribute("aria-labelledby", node.identifier)
        self.append_child(node)
        return node
