"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_produced.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A file written for the user by the Tailorphon application.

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

import os

# ---------------------------------------------------------------------------


class swappProducedFile:
    """A file which was written for the user."""

    def __init__(self, filename: str, address: str):
        """Create a file which was written.

        :param filename: (str) Name of the file, with its path
        :param address: (str) The address it is downloaded at, empty when the server is the local one

        """
        self.__filename = filename
        self.__address = address

    # -----------------------------------------------------------------------

    def get_filename(self) -> str:
        """Return the name of the file, with its path (str)."""
        return self.__filename

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the file, without its path (str)."""
        return os.path.basename(self.__filename)

    # -----------------------------------------------------------------------

    def get_address(self) -> str:
        """Return the address the file is downloaded at (str)."""
        return self.__address

    # -----------------------------------------------------------------------

    def is_downloaded(self) -> bool:
        """Return True if the user downloads the file (bool)."""
        return len(self.__address) > 0
