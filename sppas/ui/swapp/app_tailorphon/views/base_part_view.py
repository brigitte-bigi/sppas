"""
:filename: sppas.ui.swapp.app_tailorphon.views.base_part_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the views of the parts of the page of Tailorphon share.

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

from sppas.core.coreutils import sppasTypeError

from ..tailorphon_record import swappTailorphonRecord

from .nodes.tags import swappTailorphonTags

# ---------------------------------------------------------------------------


class swappBasePartView:
    """What is common to the views of the parts of the page.

    The page is made of several parts: the menu, the forms to load a dictionary,
    the actions, the table, the dialogs... Each one has its own view, derived from
    this class, which creates its HTML nodes from the record.

    A view of a part appends nothing to the page: it returns its nodes. They can
    then be placed in the page when it is entirely created, or be sent alone when
    only this part has changed.

    """

    def __init__(self, parent: str, record: swappTailorphonRecord):
        """Create the view of a part of the page.

        :param parent: (str) Identifier of the node this part is appended to
        :param record: (swappTailorphonRecord) What is to be shown
        :raises: sppasTypeError: One of them is of a wrong type
        :raises: sppasValueError: The identifier is empty, or it has a whitespace

        """
        swappTailorphonTags.test_identifier(parent)

        if isinstance(record, swappTailorphonRecord) is False:
            raise sppasTypeError(record, "swappTailorphonRecord")

        self._parent = parent
        self._record = record
        self._extras = record.extras
