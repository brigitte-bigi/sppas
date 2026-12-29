"""
:filename: sppas.ui.swapp.app_tailorphon.views.dictionary_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The table of the dictionary, and the footer which says whether it is saved.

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
import html

from whakerpy.htmlmaker import HTMLNode

from ..models.actions import tailorphon_actions
from ..models.columns import tailorphon_columns
from ..tailorphon_extras import tailorphon_extras
from ..tailorphon_msg import MSG_COLUMNS
from ..tailorphon_msg import MSG_NOT_SAVED
from ..tailorphon_msg import MSG_PRONUNCIATIONS
from ..tailorphon_msg import MSG_SAVED
from ..tailorphon_msg import MSG_SYLLABIFIED
from ..tailorphon_msg import MSG_SYLLABLE_CLASSES
from ..tailorphon_msg import MSG_SYLLABLE_STRUCTURES

from .base_part_view import swappBasePartView
from .nodes.table_node import swappTableNode

# ---------------------------------------------------------------------------


class swappDictionaryView(swappBasePartView):
    """The open dictionary: its table and its footer.

    The table has one row for each pronunciation: the token and the pronunciation,
    then the syllables, their classes and their structures if the dictionary is shown
    with its syllables. The rows of a single token can be written alone, to replace
    them in the page when this token has changed.

    The footer is the name of the file of the dictionary, and whether the changes are
    saved.

    """

    def create_table(self) -> swappTableNode:
        """Return the tokens and their pronunciations, with their syllables if they are shown (swappTableNode)."""
        _caption = MSG_PRONUNCIATIONS
        _columns = (MSG_COLUMNS[tailorphon_columns.token], MSG_COLUMNS[tailorphon_columns.pronunciation])

        if self._record.shown_task == tailorphon_actions.syllabify.get_name():
            _caption = MSG_SYLLABIFIED
            _columns += (MSG_COLUMNS[tailorphon_columns.syllables], MSG_SYLLABLE_CLASSES, MSG_SYLLABLE_STRUCTURES)

        _table = swappTableNode(self._parent, _caption, _columns, self._extras[tailorphon_extras.pronunciations])
        _table.add_attribute("id", "tailorphon_dictionary_table")

        return _table

    # -----------------------------------------------------------------------

    def write_rows(self) -> str:
        """Return the rows of the token which changed, in HTML (str)."""
        return swappTableNode.write_rows(self._extras[tailorphon_extras.rows]["rows"])

    # -----------------------------------------------------------------------

    def create_footer(self) -> HTMLNode:
        """Return the footer: the name of the file of the dictionary, and whether what the user sees is saved.

        There is nothing in it while no dictionary is open.

        :return: (HTMLNode)

        """
        _footer = HTMLNode(self._parent, None, "p", attributes={"id": "tailorphon_dictionary_footer"})
        _footer.set_value(self.write_state())

        return _footer

    # -----------------------------------------------------------------------

    def write_state(self) -> str:
        """Return what the footer says, in HTML, empty while no dictionary is open (str)."""
        # No dictionary is open.
        if tailorphon_extras.state not in self._extras:
            return ""

        _message = MSG_NOT_SAVED

        if self._extras[tailorphon_extras.state]["saved"] is True:
            _message = MSG_SAVED

        return _message.format(html.escape(self._extras[tailorphon_extras.state]["filename"]))
