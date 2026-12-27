"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_inputfield.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A field of the Tailorphon application the user writes in.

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


class swappInputField(EmptyNode):
    """A field the user writes in, which the form of Tailorphon sends.

    Its name is also its identifier.

    """

    # What the user writes: a text, or a number, whatever its decimals.
    TEXT = "text"
    NUMBER = "number"

    def __init__(self, parent: str, name: str, value: str, input_type: str = TEXT):
        """Create a field.

        :param parent: (str) Identifier of the node the field is appended to
        :param name: (str) The name of the field, one of swappFields
        :param value: (str) What the field holds at first
        :param input_type: (str) TEXT or NUMBER

        """
        super(swappInputField, self).__init__(parent, name, "input",
                                              attributes={"id": name, "type": input_type, "name": name,
                                                          "form": swappIdentifiers.FORM,
                                                          "value": html.escape(value, quote=True)})
        if input_type == swappInputField.NUMBER:
            self.add_attribute("step", "any")
