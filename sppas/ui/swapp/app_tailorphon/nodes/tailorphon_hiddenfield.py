"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_hiddenfield.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A hidden field of the Tailorphon application.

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

import html

from whakerpy.htmlmaker import EmptyNode

from ..types.tailorphon_identifiers import swappIdentifiers

# ---------------------------------------------------------------------------


class swappHiddenField(EmptyNode):
    """A field the user does not see, which the form of Tailorphon sends."""

    def __init__(self, parent: str, name: str, value: str):
        """Create a hidden field.

        :param parent: (str) Identifier of the node the field is appended to
        :param name: (str) The name of the field
        :param value: (str) What the field holds

        """
        super(swappHiddenField, self).__init__(parent, None, "input",
                                               attributes={"type": "hidden", "form": swappIdentifiers.FORM,
                                                           "name": name, "value": html.escape(value, quote=True)})
