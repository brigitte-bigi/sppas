"""
:filename: sppas.ui.swapp.app_tailorphon.records.progress.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The progress of a long process.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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

# ---------------------------------------------------------------------------


class swappProgress:
    """The progress of a long process, and what the page asks for once it has ended.

    It is the whole page when a dictionary is loaded, and only what changed otherwise.

    """

    def __init__(self, label: str, is_whole_page: bool):
        """Create the object.

        :param label: (str) What the progress measures
        :param is_whole_page: (bool) The page is asked for whole at the end
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(label, str) is False:
            raise sppasTypeError(label, "str")

        if isinstance(is_whole_page, bool) is False:
            raise sppasTypeError(is_whole_page, "bool")

        self.__label = label
        self.__is_whole_page = is_whole_page

    # -----------------------------------------------------------------------

    def get_label(self) -> str:
        """Return what the progress measures (str)."""
        return self.__label

    # -----------------------------------------------------------------------

    def is_whole_page(self) -> bool:
        """Return True if the page is asked for whole at the end (bool)."""
        return self.__is_whole_page
