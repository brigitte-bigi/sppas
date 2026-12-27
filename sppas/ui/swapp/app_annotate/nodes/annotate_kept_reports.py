"""
:filename: sppas.ui.swapp.app_annotate.nodes.annotate_kept_reports.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The reports which are kept, in the Annotate application.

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
from whakerpy.htmlmaker import TagNode

from sppas.ui import _

# ---------------------------------------------------------------------------

MSG_REPORTS = _("Reports:")
MSG_DEL_CHECKED = _("Del checked")
MSG_DEL_ALL = _("Del all")

# ---------------------------------------------------------------------------


class swappReportsPanel(TagNode):
    """The reports which are kept, one of them checked at most, and the two buttons which delete.

    Online, there is no list of reports: the panel is collapsed, and holds
    its title only.

    """

    def __init__(self, parent: str, reports: list, checked: str, local: bool):
        """Create the panel of the reports.

        :param parent: (str) Identifier of the node the panel is appended to
        :param reports: (list of str) The names of the reports, the last one written first
        :param checked: (str) The name of the checked report, empty if none
        :param local: (bool) The server is the local one

        """
        _class = "width_30"
        if local is False:
            _class = "width_30 hidden"
        super(swappReportsPanel, self).__init__(parent, None, "section",
                                                attributes={"id": "annotate_reports_panel", "class": _class})
        self.append_child(HTMLNode(self.identifier, None, "h3", value=MSG_REPORTS,
                                   attributes={"id": "annotate_reports_h"}))
        if local is False:
            return

        _p = TagNode(self.identifier, None, "p")
        self.append_child(_p)
        for _value, _icon, _text in (("annotate_delete_checked", "delete-checked", MSG_DEL_CHECKED),
                                     ("annotate_delete_unchecked", "delete-unchecked", MSG_DEL_ALL)):
            _button = TagNode(_p.identifier, None, "button",
                              attributes={"type": "submit", "form": "annotate_form", "name": "event_bake",
                                          "value": _value, "data-icon": _icon})
            _p.append_child(_button)
            _button.append_child(HTMLNode(_button.identifier, None, "span", value=_text))

        _list = TagNode(self.identifier, None, "ul",
                        attributes={"class": "annotate-reports", "role": "radiogroup",
                                    "aria-labelledby": "annotate_reports_h"})
        self.append_child(_list)
        _number = 0
        for _name in reports:
            _number = _number + 1
            _id = "annotate_report_{:d}".format(_number)
            _li = TagNode(_list.identifier, None, "li")
            _list.append_child(_li)
            _attributes = {"type": "radio", "id": _id, "name": "annotate_report",
                           "value": _name, "form": "annotate_form"}
            if _name == checked:
                _attributes["checked"] = None
            _li.append_child(EmptyNode(_li.identifier, None, "input", attributes=_attributes))
            _li.append_child(HTMLNode(_li.identifier, None, "label", value=_name, attributes={"for": _id}))
