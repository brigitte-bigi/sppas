"""
:filename: sppas.ui.swapp.app_tailorphon.records.resources.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What SPPAS and the computer provide to load a dictionary.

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


class swappResources:
    """What SPPAS and the computer provide to load a dictionary.

    """

    def __init__(self, languages: list, has_file_chooser: bool):
        """Create the object.

        :param languages: (list) The languages SPPAS provides a dictionary for
        :param has_file_chooser: (bool) The computer has a window to choose a file
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(languages, list) is False:
            raise sppasTypeError(languages, "list")

        if isinstance(has_file_chooser, bool) is False:
            raise sppasTypeError(has_file_chooser, "bool")

        self.__languages = languages
        self.__has_file_chooser = has_file_chooser

    # -----------------------------------------------------------------------

    def get_languages(self) -> list:
        """Return the languages SPPAS provides a dictionary for (list)."""
        return self.__languages

    # -----------------------------------------------------------------------

    def has_file_chooser(self) -> bool:
        """Return True if the computer has a window to choose a file (bool)."""
        return self.__has_file_chooser
