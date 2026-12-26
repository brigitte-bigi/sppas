# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.nodes.buttons.hlink.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A link, and where it leads.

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

# ---------------------------------------------------------------------------


class swappLink(HTMLNode):
    """Represent a link. Its role is where it leads, which its icon shows.

    The roles are:

    - None: a link with no icon;
    - "download": a file, that the browser saves;
    - "external": a page of another site;
    - "anchor": a place of a page;
    - "more": what follows, to read on.

    HTML serialized result, with the roles "download" and "external":
        <a href="/a/file.xra" download="file.xra">file.xra</a>
        <a href="https://sppas.org/" class="external-link">SPPAS</a>

    """

    ROLES = ("download", "external", "anchor", "more")

    def __init__(self, parent: str, identifier: str | None, address: str | None, text: str | None = None,
                 role: str | None = None, attributes: dict = dict()):
        """Create a link node.

        The name a file is saved under is the attribute "download". It is
        empty if it is not given: the browser then chooses the name.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str | None) Identifier of the link, None if it has none
        :param address: (str | None) Where the link leads, None if it is given afterwards
        :param text: (str | None) What the link says, None if it is in a child node
        :param role: (str | None) One of ROLES, None for a link with no icon
        :param attributes: (dict) The other attributes of the link. A class is added to its own.
        :raises: ValueError: if role is unknown

        """
        if role is not None and role not in swappLink.ROLES:
            raise ValueError("Unknown role of a link '{!s:s}'".format(role))

        super(swappLink, self).__init__(parent, identifier, "a", value=text)
        if identifier is not None:
            self.set_attribute("id", identifier)
        if address is not None:
            self.set_attribute("href", address)
        if role == "download":
            self.set_attribute("download", "")
        elif role is not None:
            self.set_attribute("class", role + "-link")

        for _key in attributes:
            if _key == "class":
                self.add_attribute("class", attributes["class"])
            else:
                self.set_attribute(_key, attributes[_key])
