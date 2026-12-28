"""
:filename: sppas.ui.swapp.app_tailorphon.views.nodes.column_chooser_node.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The choice of the visible columns of a table.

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

from whakerpy.htmlmaker import TagNode

# ---------------------------------------------------------------------------


class swappColumnChooserNode(TagNode):
    """Choose the visible columns of a table of pronunciations.

    It is for the table in which the pronunciations are written with the
    representations and the phonetic features of the phonemes. The user chooses the
    columns to be shown, with one box for each.

    This table is not available yet: NotImplementedError is raised.

    """

    def __init__(self, parent: str):
        """Create the choice of the visible columns.

        :param parent: (str) Identifier of the parent node
        :raises: NotImplementedError

        """
        raise NotImplementedError
