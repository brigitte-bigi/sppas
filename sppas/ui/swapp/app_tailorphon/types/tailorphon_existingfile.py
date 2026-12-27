"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_existingfile.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A file which already exists, in the Tailorphon application.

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

from .tailorphon_refusedfile import swappRefusedFile

# ---------------------------------------------------------------------------

MSG_FILE_EXISTS = _("A file named \"{:s}\" already exists there. Choose another name.")

# ---------------------------------------------------------------------------


class swappExistingFile(swappRefusedFile, FileExistsError):
    """A file which already exists is never replaced; its text says it."""

    def __init__(self, name: str):
        """Create the exception.

        :param name: (str) Name of the file, without its path

        """
        super(swappExistingFile, self).__init__(MSG_FILE_EXISTS.format(name))
