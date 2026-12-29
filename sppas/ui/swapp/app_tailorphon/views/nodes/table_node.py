"""
:filename: sppas.ui.swapp.app_tailorphon.views.nodes.table_node.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A table: the dictionary, what an action found in it, or the removed tokens.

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

from sppas.core.coreutils import sppasTypeError

from .tags import swappTailorphonTags

# ---------------------------------------------------------------------------


class swappTableNode(TagNode):
    """An HTML table of strings, with a caption and the names of its columns.

    It is used for the dictionary, for the results of the searches and for the removed
    tokens. The first cell of each row is its header, for a screen reader.

    """

    def __init__(self, parent: str, caption: str, columns: tuple, rows: Iterable):
        """Create the table.

        :param parent: (str) Identifier of the parent node
        :param caption: (str) What the table shows
        :param columns: (tuple of str) The names of the columns
        :param rows: (iterable of tuple) One string per column each
        :raises: sppasTypeError: One of them is of a wrong type
        :raises: sppasValueError: The identifier is empty, or it has a whitespace

        """
        swappTailorphonTags.test_identifier(parent)

        if isinstance(caption, str) is False:
            raise sppasTypeError(caption, "str")

        if isinstance(columns, tuple) is False:
            raise sppasTypeError(columns, "tuple")

        if isinstance(rows, Iterable) is False:
            raise sppasTypeError(rows, "Iterable")

        super(swappTableNode, self).__init__(parent, None, "table")

        _caption = HTMLNode(self.identifier, None, "caption", value=caption)
        self.append_child(_caption)

        _head = TagNode(self.identifier, None, "thead")
        self.append_child(_head)

        _names = TagNode(_head.identifier, None, "tr")
        _head.append_child(_names)

        for _column in columns:
            _name = HTMLNode(_names.identifier, None, "th", value=_column, attributes={"scope": "col"})
            _names.append_child(_name)

        _rows = swappTableNode.write_rows(rows)
        _body = HTMLNode(self.identifier, None, "tbody", value=_rows)
        self.append_child(_body)

    # -----------------------------------------------------------------------

    @staticmethod
    def write_rows(rows: Iterable) -> str:
        """Return the rows of a table, in HTML.

        A dictionary has hundreds of thousands of rows: they are written in
        the body of the table, and not as one node per cell.

        :param rows: (iterable of tuple) One string per column each
        :return: (str)

        """
        # The strings are joined at the end: it is far shorter than extending a text at each row.
        _written = list()
        for _row in rows:
            _cells = '<th scope="row">' + html.escape(_row[0]) + "</th>"
            for _value in _row[1:]:
                _cells += "<td>" + html.escape(_value) + "</td>"

            _written.append("<tr>" + _cells + "</tr>")

        return "\n".join(_written)
