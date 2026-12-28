"""
:filename: sppas.ui.swapp.app_convert.nodes.convert_compare.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The comparison of the formats of the Convert application.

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

from ...nodes import swappStatusIcon

from .convert_destination import MSG_FORMAT
from .convert_destination import get_format_name
from .convert_destination import get_property_name

# ---------------------------------------------------------------------------

ID_COMPARE_OPEN = "convert_compare_open"
ID_COMPARE_DIALOG = "convert_compare_dialog"
ID_COMPARE_COLUMNS = "convert_compare_columns"
ID_COMPARE_APPLY = "convert_compare_apply"
ID_COMPARE_TABLE = "convert_compare_table"

MSG_SUPPORTED = _("supported")
MSG_NOT_SUPPORTED = _("not supported")
MSG_COMPARE = _("Compare the formats")
MSG_COMPARE_CAPTION = _("Formats and the properties each supports")
MSG_COLUMNS = _("Columns visibility:")
MSG_TOGGLE_COLUMNS = _("Toggle columns visibility")
MSG_SHOW_HIDE = _("Show/Hide {}")
MSG_APPLY = _("Apply")

# ---------------------------------------------------------------------------


def get_support_icon(parent: str, supported: bool) -> HTMLNode:
    """Return the icon saying whether a property is supported, with its text.

    :param parent: (str) Identifier of the node the icon is appended to
    :param supported: (bool) The property is supported
    :return: (HTMLNode)

    """
    if supported is True:
        return swappStatusIcon(parent, None, "ok", MSG_SUPPORTED)
    return HTMLNode(parent, None, "span", value="",
                    attributes={"data-icon": "no", "role": "img", "aria-label": MSG_NOT_SUPPORTED})

# ---------------------------------------------------------------------------


class swappComparePanel(TagNode):
    """The formats by properties, one against another, in a modal dialog.

    A button opens the dialog. The table sorts on any of its columns, and
    the columns of the properties which are shown are chosen in a list.

    """

    def __init__(self, parent: str, formats: list):
        """Create the panel which compares the formats.

        :param parent: (str) Identifier of the node the panel is appended to
        :param formats: (list of swappFormat) The formats which can be written

        """
        super(swappComparePanel, self).__init__(parent, None, "div")

        self.append_child(HTMLNode(self.identifier, None, "button", value=MSG_COMPARE,
                                   attributes={"type": "button", "id": ID_COMPARE_OPEN,
                                               "aria-haspopup": "dialog", "aria-controls": ID_COMPARE_DIALOG}))

        _dialog = TagNode(self.identifier, ID_COMPARE_DIALOG, "dialog",
                          attributes={"id": ID_COMPARE_DIALOG, "class": "hidden-alert",
                                      "aria-labelledby": ID_COMPARE_DIALOG + "_h"})
        self.append_child(_dialog)
        _dialog.append_child(HTMLNode(_dialog.identifier, None, "h2", value=MSG_COMPARE,
                                      attributes={"id": ID_COMPARE_DIALOG + "_h"}))

        _properties = list()
        if len(formats) > 0:
            _properties = list(formats[0].properties.keys())

        swappComparePanel.__append_columns(_dialog, _properties)
        swappComparePanel.__append_table(_dialog, formats, _properties)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __append_columns(dialog: TagNode, properties: list) -> None:
        """Append the list which chooses the columns shown, and its button.

        :param dialog: (TagNode) The dialog
        :param properties: (list of str) Identifiers of the properties

        """
        _panel = TagNode(dialog.identifier, None, "div", attributes={"class": "wrap-panel"})
        dialog.append_child(_panel)

        _details = TagNode(_panel.identifier, ID_COMPARE_COLUMNS, "details",
                           attributes={"id": ID_COMPARE_COLUMNS, "class": "wrap-item width_30"})
        _panel.append_child(_details)
        _summary = TagNode(_details.identifier, None, "summary", attributes={"class": "summary-choice"})
        _details.append_child(_summary)
        _summary.append_child(HTMLNode(_summary.identifier, None, "span", value=MSG_COLUMNS))
        _toggle = TagNode(_summary.identifier, None, "button",
                          attributes={"type": "button", "class": "accordion-action", "data-toggle": None,
                                      "aria-label": MSG_TOGGLE_COLUMNS})
        _summary.append_child(_toggle)
        _toggle.append_child(EmptyNode(_toggle.identifier, None, "img", attributes={"src": "", "alt": ""}))

        _div = TagNode(_details.identifier, None, "div")
        _details.append_child(_div)
        _ul = TagNode(_div.identifier, None, "ul")
        _div.append_child(_ul)
        for _identifier in properties:
            _id = "convert_column_" + _identifier
            _li = TagNode(_ul.identifier, None, "li", attributes={"class": "check-item"})
            _ul.append_child(_li)
            _li.append_child(EmptyNode(_li.identifier, None, "input",
                                       attributes={"id": _id, "type": "checkbox", "aria-labelledby": _id + "_l",
                                                   "checked": None, "data-toggle": _identifier}))
            _text = MSG_SHOW_HIDE.format(get_property_name(_identifier))
            _li.append_child(HTMLNode(_li.identifier, None, "label", value=_text,
                                      attributes={"for": _id, "id": _id + "_l"}))

        _panel.append_child(HTMLNode(_panel.identifier, None, "button", value=MSG_APPLY,
                                     attributes={"type": "button", "class": "wrap-item", "id": ID_COMPARE_APPLY}))

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_table(dialog: TagNode, formats: list, properties: list) -> None:
        """Append the table of formats by properties, sortable on each column.

        :param dialog: (TagNode) The dialog
        :param formats: (list of swappFormat) The formats which can be written
        :param properties: (list of str) Identifiers of the properties

        """
        _div = TagNode(dialog.identifier, None, "div", attributes={"class": "scrolled-panel"})
        dialog.append_child(_div)
        _table = TagNode(_div.identifier, ID_COMPARE_TABLE, "table", attributes={"id": ID_COMPARE_TABLE})
        _div.append_child(_table)
        _table.append_child(HTMLNode(_table.identifier, None, "caption", value=MSG_COMPARE_CAPTION))

        _head = TagNode(_table.identifier, None, "thead")
        _table.append_child(_head)
        _tr = TagNode(_head.identifier, None, "tr")
        _head.append_child(_tr)
        _th = TagNode(_tr.identifier, None, "th", attributes={"scope": "col"})
        _tr.append_child(_th)
        _th.append_child(HTMLNode(_th.identifier, None, "button", value=MSG_FORMAT,
                                  attributes={"type": "button", "class": "sortatable", "data-sort": "format"}))
        for _identifier in properties:
            _th = TagNode(_tr.identifier, None, "th", attributes={"scope": "col"})
            _tr.append_child(_th)
            _th.append_child(HTMLNode(_th.identifier, None, "button", value=get_property_name(_identifier),
                                      attributes={"type": "button", "class": "sortatable",
                                                  "data-sort": _identifier}))

        _body = TagNode(_table.identifier, None, "tbody")
        _table.append_child(_body)
        for _format in formats:
            _tr = TagNode(_body.identifier, None, "tr")
            _body.append_child(_tr)
            _tr.append_child(HTMLNode(_tr.identifier, None, "th", value=get_format_name(_format.extension),
                                      attributes={"scope": "row"}))
            for _identifier in properties:
                _supported = _format.holds(_identifier)
                _value = "0"
                if _supported is True:
                    _value = "1"
                _td = TagNode(_tr.identifier, None, "td", attributes={"data-sort-value": _value})
                _tr.append_child(_td)
                _td.append_child(get_support_icon(_td.identifier, _supported))
