"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_resulttable.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A table of the Tailorphon application.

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
from collections.abc import Iterable
import html

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

# ---------------------------------------------------------------------------


class swappResultTable(TagNode):
    """The dictionary, or what the last action found in it.

    A table, with the rows and the columns the action gives; the dictionary
    has one row per pronunciation. The first cell of a row is its header.

    """

    def __init__(self, parent: str, caption: str, columns: tuple, rows: list):
        """Create the table.

        :param parent: (str) Identifier of the node the table is appended to
        :param caption: (str) What the table shows
        :param columns: (tuple of str) The names of the columns
        :param rows: (list of tuple) One string per column each

        """
        super(swappResultTable, self).__init__(parent, None, "table")
        self.append_child(HTMLNode(self.identifier, None, "caption", value=caption))

        _head = TagNode(self.identifier, None, "thead")
        self.append_child(_head)
        _names = TagNode(_head.identifier, None, "tr")
        _head.append_child(_names)
        for _column in columns:
            _names.append_child(HTMLNode(_names.identifier, None, "th", value=_column, attributes={"scope": "col"}))

        self.append_child(HTMLNode(self.identifier, None, "tbody", value=swappResultTable.write_rows(rows)))

    # -----------------------------------------------------------------------

    @staticmethod
    def write_rows(rows: Iterable) -> str:
        """Return the rows of a table, in HTML.

        A dictionary has hundreds of thousands of rows: they are written in
        the body of the table, and not as one node per cell.

        :param rows: (iterable of tuple) One string per column each
        :return: (str) One row per line, empty if there is none

        """
        _written = list()
        for _row in rows:
            _cells = '<th scope="row">' + html.escape(_row[0]) + "</th>"
            for _value in _row[1:]:
                _cells += "<td>" + html.escape(_value) + "</td>"
            _written.append("<tr>" + _cells + "</tr>")

        return "\n".join(_written)
