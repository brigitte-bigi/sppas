"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_dictionarytable.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The table of the dictionary of the Tailorphon application.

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

from sppas.ui import _

from ..types.tailorphon_columns import swappColumns

from .tailorphon_resulttable import swappResultTable

# ---------------------------------------------------------------------------

MSG_PRONUNCIATIONS = _("The tokens and their pronunciations")
MSG_SYLLABIFIED = _("The tokens and their pronunciations, syllabified")
MSG_SYLLABLE_CLASSES = _("Syllable classes")
MSG_SYLLABLE_STRUCTURES = _("Syllable structures")

# ---------------------------------------------------------------------------


class swappDictionaryTable(swappResultTable):
    """The tokens of the dictionary and their pronunciations, with their syllables if they are shown."""

    ID = "tailorphon_dictionary_table"

    def __init__(self, parent: str, rows: list, syllabified: bool):
        """Create the table of the dictionary.

        :param parent: (str) Identifier of the node the table is appended to
        :param rows: (list of tuple) One string per column each
        :param syllabified: (bool) The syllables, their classes and their structures are shown

        """
        _names = swappColumns()
        _caption = MSG_PRONUNCIATIONS
        _columns = (_names.get_text(swappColumns.TOKEN), _names.get_text(swappColumns.PRONUNCIATION))
        if syllabified is True:
            _caption = MSG_SYLLABIFIED
            _columns += (_names.get_text(swappColumns.SYLLABLES), MSG_SYLLABLE_CLASSES, MSG_SYLLABLE_STRUCTURES)

        super(swappDictionaryTable, self).__init__(parent, _caption, _columns, rows)
        self.add_attribute("id", swappDictionaryTable.ID)
