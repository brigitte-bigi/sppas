"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_choicefield.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A field of the Tailorphon application the user chooses a value in.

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

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from ..types.tailorphon_identifiers import swappIdentifiers

# ---------------------------------------------------------------------------


class swappChoiceField(TagNode):
    """A field the user chooses a value in, which the form of Tailorphon sends.

    Its name is also its identifier.

    """

    def __init__(self, parent: str, name: str):
        """Create a field, with no choice.

        :param parent: (str) Identifier of the node the field is appended to
        :param name: (str) The name of the field, one of swappFields

        """
        super(swappChoiceField, self).__init__(parent, name, "select",
                                               attributes={"id": name, "name": name, "form": swappIdentifiers.FORM})

    # -----------------------------------------------------------------------

    def append_choice(self, value: str, text: str, chosen: bool = False, relevant: bool = True) -> None:
        """Append a choice.

        :param value: (str) The value of the field when this choice is the one of the user
        :param text: (str) What the choice says
        :param chosen: (bool) It is the one which is chosen at first
        :param relevant: (bool) False if it can't be chosen

        """
        _option = HTMLNode(self.identifier, None, "option", value=html.escape(text),
                           attributes={"value": html.escape(value, quote=True)})
        if chosen is True:
            _option.add_attribute("selected", None)
        if relevant is False:
            _option.add_attribute("disabled", None)
        self.append_child(_option)

    # -----------------------------------------------------------------------

    def append_values(self, values: list, chosen: str = "") -> None:
        """Append one choice per value, which says this value.

        :param values: (list of str) The values
        :param chosen: (str) The one which is chosen at first, empty if none

        """
        for _value in values:
            self.append_choice(_value, _value, _value == chosen)
