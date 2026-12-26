# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.nodes.feedback.status_icon.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The icon of a status, with the classes file-status-*.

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


class swappStatusIcon(HTMLNode):
    """Represent the icon which says the status of a file.

    The shape of the icon says the status, and never its color alone. Its
    text alternative is the word. "added" and "deposited" have no color.

    HTML serialized result, with the status "ok":
        <span class="file-status-ok" data-icon="yes" role="img" aria-label="written"></span>

    """

    # The icon of Whakerexa of each status, and the class of its color.
    STATUS_ICONS = {"added": "add", "deposited": "upload", "ok": "yes", "warning": "warning", "error": "no"}
    STATUS_CLASSES = {"ok": "file-status-ok", "warning": "file-status-warning", "error": "file-status-error"}

    def __init__(self, parent: str, identifier: str | None, status: str, text: str, attributes: dict = dict()):
        """Create the node of an icon.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str | None) Identifier of the icon, None if it has none
        :param status: (str) One of the keys of STATUS_ICONS
        :param text: (str) The word which says the status
        :param attributes: (dict) The other attributes of the icon. A class is added to its own.
        :raises: ValueError: if status is unknown

        """
        if status not in swappStatusIcon.STATUS_ICONS:
            raise ValueError("Unknown status of an icon '{!s:s}'".format(status))

        super(swappStatusIcon, self).__init__(parent, identifier, "span", value="")
        if identifier is not None:
            self.set_attribute("id", identifier)
        for _key in attributes:
            self.set_attribute(_key, attributes[_key])
        if status in swappStatusIcon.STATUS_CLASSES:
            self.add_attribute("class", swappStatusIcon.STATUS_CLASSES[status])
        self.set_attribute("data-icon", swappStatusIcon.STATUS_ICONS[status])
        self.set_attribute("role", "img")
        self.set_attribute("aria-label", text)
