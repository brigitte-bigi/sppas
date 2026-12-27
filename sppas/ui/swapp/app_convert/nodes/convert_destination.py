"""
:filename: sppas.ui.swapp.app_convert.nodes.convert_destination.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The formats which can be written by the Convert application, and what each one costs.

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

from .convert_options import ID_FORM

# ---------------------------------------------------------------------------

ID_FORMATS = "convert_formats_h"
ID_DESTINATION = "convert_destination"

MSG_UNSUPPORTED = _("Not supported by this format:")
MSG_FORMAT = _("Format")
MSG_SOFTWARE = _("Software")

# What is shown of each property a format may hold, by its identifier.
MSG_PROPERTIES = {
    "metadata": _("Metadata"),
    "multi_tiers": _("Multi tiers"),
    "no_tiers": _("No tier"),
    "point": _("Point"),
    "interval": _("Interval"),
    "gaps": _("Gaps"),
    "overlaps": _("Overlaps"),
    "hierarchy": _("Hierarchy"),
    "ctrl_vocab": _("Ctrl vocab"),
    "media": _("Media"),
    "radius": _("Vagueness"),
    "alt_localization": _("Alt. loc"),
    "alt_tag": _("Alt. tag"),
    "tag_types": _("Typed tags"),
    "tag_geometry": _("Geom. tags")
}

# ---------------------------------------------------------------------------


def get_property_name(identifier: str) -> str:
    """Return what is shown of a property: its text, or its identifier if it has none.

    :param identifier: (str) Identifier of a property
    :return: (str)

    """
    return MSG_PROPERTIES.get(identifier, identifier)

# ---------------------------------------------------------------------------


def get_holds_id(extension: str) -> str:
    """Return the identifier of the block which says what reaching a format costs.

    :param extension: (str) Extension of the format, its dot included
    :return: (str)

    """
    return "convert_holds_" + get_format_name(extension)

# ---------------------------------------------------------------------------


def get_unsupported_properties(destination) -> list:
    """Return the properties a format does not support, in their order.

    :param destination: (swappFormat) The format
    :return: (list of str) Identifiers of the properties

    """
    _unsupported = list()
    for _identifier in destination.properties:
        if destination.holds(_identifier) is False:
            _unsupported.append(_identifier)
    return _unsupported

# ---------------------------------------------------------------------------


def get_format_name(extension: str) -> str:
    """Return the name of a format as the page shows it: its extension, no dot.

    :param extension: (str) Extension of the format, its dot included
    :return: (str)

    """
    return extension.lstrip(".")

# ---------------------------------------------------------------------------


class swappFormatsPanel(TagNode):
    """The formats which can be written, in one list.

    A table: the software, then one radio button per format of that
    software. The chosen format is checked. A radio button belongs to the
    form of the conversion, and controls the block of its format when it
    loses something. It carries no property.

    """

    def __init__(self, parent: str, formats: list, destination: str):
        """Create the panel of the formats.

        :param parent: (str) Identifier of the node the panel is appended to
        :param formats: (list of swappFormat) The formats which can be written
        :param destination: (str) Extension of the chosen format

        """
        super(swappFormatsPanel, self).__init__(parent, None, "section",
                                                attributes={"class": "flex-item width_50",
                                                            "aria-labelledby": ID_FORMATS})

        _table = TagNode(self.identifier, None, "table", attributes={"aria-labelledby": ID_FORMATS})
        self.append_child(_table)
        _head = TagNode(_table.identifier, None, "thead")
        _table.append_child(_head)
        _tr = TagNode(_head.identifier, None, "tr")
        _head.append_child(_tr)
        _tr.append_child(HTMLNode(_tr.identifier, None, "th", value=MSG_SOFTWARE, attributes={"scope": "col"}))
        _tr.append_child(HTMLNode(_tr.identifier, None, "th", value=MSG_FORMAT, attributes={"scope": "col"}))

        # The formats of one software together, in the order the first of them comes.
        _groups = dict()
        _order = list()
        for _format in formats:
            if (_format.software in _groups) is False:
                _groups[_format.software] = list()
                _order.append(_format.software)
            _groups[_format.software].append(_format)

        for _software in _order:
            _body = TagNode(_table.identifier, None, "tbody")
            _table.append_child(_body)
            _first = True
            for _format in _groups[_software]:
                _tr = TagNode(_body.identifier, None, "tr")
                _body.append_child(_tr)
                if _first is True:
                    _tr.append_child(HTMLNode(_tr.identifier, None, "th", value=_software,
                                              attributes={"scope": "rowgroup",
                                                          "rowspan": str(len(_groups[_software]))}))
                    _first = False
                _td = TagNode(_tr.identifier, None, "td")
                _tr.append_child(_td)
                _id = "convert_dest_" + get_format_name(_format.extension)
                _attributes = {"type": "radio", "form": ID_FORM, "name": "convert_destination", "id": _id,
                               "value": _format.extension}
                if len(get_unsupported_properties(_format)) > 0:
                    _attributes["aria-controls"] = get_holds_id(_format.extension)
                if _format.extension.lower() == destination.lower():
                    _attributes["checked"] = None
                _td.append_child(EmptyNode(_td.identifier, None, "input", attributes=_attributes))
                _td.append_child(HTMLNode(_td.identifier, None, "label", value=get_format_name(_format.extension),
                                          attributes={"for": _id}))

# ---------------------------------------------------------------------------


class swappDestinationPanel(TagNode):
    """What reaching the chosen format costs, beside the table of the formats.

    The column is kept when nothing is shown in it. It holds one block per
    format which loses something: the one of the destination is shown, the
    others are in the page and hidden. What appears in it is announced to a
    screen reader, politely.

    """

    def __init__(self, parent: str, formats: list, destination: str):
        """Create the column, and the block of every format which loses something.

        :param parent: (str) Identifier of the node the panel is appended to
        :param formats: (list of swappFormat) The formats which can be written
        :param destination: (str) Extension of the format chosen

        """
        super(swappDestinationPanel, self).__init__(parent, ID_DESTINATION, "section",
                                                    attributes={"id": ID_DESTINATION,
                                                                "class": "flex-item width_50",
                                                                "aria-live": "polite"})
        for _format in formats:
            _unsupported = get_unsupported_properties(_format)
            if len(_unsupported) == 0:
                continue
            _attributes = {"id": get_holds_id(_format.extension)}
            if _format.extension.lower() != destination.lower():
                _attributes["class"] = "hidden"
            _block = TagNode(self.identifier, None, "div", attributes=_attributes)
            self.append_child(_block)
            _block.append_child(HTMLNode(_block.identifier, None, "p",
                                         value=MSG_UNSUPPORTED))
            _list = TagNode(_block.identifier, None, "ul")
            _block.append_child(_list)
            for _identifier in _unsupported:
                _list.append_child(HTMLNode(_list.identifier, None, "li",
                                            value=get_property_name(_identifier)))
