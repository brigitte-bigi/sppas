"""
:filename: sppas.ui.swapp.app_tailorphon.records.dictionary_footer.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the footer of the dictionary says.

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


class swappDictionaryFooter:
    """What the footer of the dictionary says: its file, and whether it is saved.

    """

    def __init__(self, filename: str, is_saved: bool):
        """Create the object.

        :param filename: (str) The name of its file, empty if it has none
        :param is_saved: (bool) What the user sees is saved
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(filename, str) is False:
            raise sppasTypeError(filename, "str")

        if isinstance(is_saved, bool) is False:
            raise sppasTypeError(is_saved, "bool")

        self.__filename = filename
        self.__is_saved = is_saved

    # -----------------------------------------------------------------------

    def get_filename(self) -> str:
        """Return the name of the file of the dictionary, empty if it has none (str)."""
        return self.__filename

    # -----------------------------------------------------------------------

    def is_saved(self) -> bool:
        """Return True if what the user sees is saved (bool)."""
        return self.__is_saved
