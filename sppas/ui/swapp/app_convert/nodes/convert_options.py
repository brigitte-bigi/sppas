"""
:filename: sppas.ui.swapp.app_convert.nodes.convert_options.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The general options of the Convert application, and the form of the conversion.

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

from ...nodes import swappActionButton
from ...nodes import swappSwitchLabel

# ---------------------------------------------------------------------------

# The form of the conversion: every field of a decision belongs to it.
ID_FORM = "convert_form"

MSG_OVERRIDE = _("Replace an output file that already exists")
MSG_HEURISTIC = _("Guess the format of a file whose extension is unknown")
MSG_CONVERT = _("Let's go!")
MSG_RESET = _("Reset")

# The two general options, by the name the page sends them under, which is
# also the identifier of the field.
GENERAL_OPTIONS = (("convert_override", MSG_OVERRIDE), ("convert_heuristic", MSG_HEURISTIC))

# ---------------------------------------------------------------------------


class swappGeneralPanel(TagNode):
    """The general options, and the form of the conversion.

    Every field of a decision belongs to that form, wherever it stands in the
    page: Convert sends them all, and Reset puts them all back.

    """

    def __init__(self, parent: str, override: bool, heuristic: bool):
        """Create the panel of the general options.

        :param parent: (str) Identifier of the node the panel is appended to
        :param override: (bool) An existing output file may be replaced
        :param heuristic: (bool) The format of an unknown extension may be detected

        """
        super(swappGeneralPanel, self).__init__(parent, None, "section")

        _form = TagNode(self.identifier, ID_FORM, "form", attributes={"id": ID_FORM, "method": "post"})
        self.append_child(_form)

        _values = {"convert_override": override, "convert_heuristic": heuristic}
        for _field, _text in GENERAL_OPTIONS:
            _p = TagNode(_form.identifier, None, "p")
            _form.append_child(_p)
            _switch = swappSwitchLabel(_p.identifier, _field, _values[_field])
            _p.append_child(_switch)
            # The text is a label of its own: the switch is of a fixed width
            # and holds nothing but its slider, so what names the checkbox
            # stands beside it. A label, and not a span: it says the name
            # once instead of twice, and clicking the text switches it.
            _p.append_child(_switch.get_text_label(_text))

        _form.append_child(swappActionButton(_form.identifier, None, MSG_CONVERT,
                                             {"type": "submit", "name": "event_bake", "value": "convert"}))
        # A reset is a reset: the decisions and the files go together, so it
        # is asked of the server -- the files are its to take back. A reset
        # of the browser would put the fields of this form back and leave
        # the files where they are.
        _form.append_child(HTMLNode(_form.identifier, None, "button", value=MSG_RESET,
                                    attributes={"type": "submit", "name": "event_bake",
                                                "value": "reset"}))
