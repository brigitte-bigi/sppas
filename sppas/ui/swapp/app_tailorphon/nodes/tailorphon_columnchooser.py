"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_columnchooser.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The choice of the visible columns of the Tailorphon application.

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

from whakerpy.htmlmaker import TagNode

# ---------------------------------------------------------------------------


class swappColumnChooser(TagNode):
    """The visible columns of the table of the pronunciations in the representations.

    One box per column the phonemes provide, and the button that applies
    them. The table of the pronunciations written in the representations and
    by the phonetic features is then a SortaTable of Whakerexa.

    """

    def __init__(self, parent: str):
        """Create the choice of the visible columns.

        :param parent: (str) Identifier of the node the choice is appended to
        :raises: NotImplementedError

        """
        raise NotImplementedError
