"""
:filename: sppas.ui.swapp.app_tailorphon.records.file_form.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The fields of a file to write: its path and its name.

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

from .field import swappField

# ---------------------------------------------------------------------------


class swappFileForm:
    """The fields of a file to write: its path and its name.

    The path is only given locally: online, the file is downloaded, and the user only
    chooses its name.

    """

    def __init__(self, path: swappField, name: swappField):
        """Create the fields of a file.

        :param path: (swappField) The field of the path
        :param name: (swappField) The field of the name
        :raises: sppasTypeError: One of them is not a field

        """
        for _field in (path, name):
            if isinstance(_field, swappField) is False:
                raise sppasTypeError(_field, "swappField")

        self.__path = path
        self.__name = name
        self.__has_path = True

    # -----------------------------------------------------------------------

    def get_path(self) -> swappField:
        """Return the field of the path (swappField)."""
        return self.__path

    # -----------------------------------------------------------------------

    def get_name(self) -> swappField:
        """Return the field of the name (swappField)."""
        return self.__name

    # -----------------------------------------------------------------------

    def has_path(self) -> bool:
        """Return True if the user gives the path (bool)."""
        return self.__has_path

    # -----------------------------------------------------------------------

    def set_has_path(self, has_path: bool) -> None:
        """Set whether the user gives the path.

        :param has_path: (bool) True if they give it
        :raises: sppasTypeError: It is not a boolean

        """
        if isinstance(has_path, bool) is False:
            raise sppasTypeError(has_path, "bool")

        self.__has_path = has_path

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in the fields with what a page sent.

        :param data: (dict) What a page sent

        """
        self.__path.parse(data)
        self.__name.parse(data)

    # -----------------------------------------------------------------------

    def get_given_path(self) -> str:
        """Return the path the user gave, without the spaces around it (str)."""
        return self.__path.value.strip()

    # -----------------------------------------------------------------------

    def get_given_name(self) -> str:
        """Return the name the user gave, without the spaces around it (str)."""
        return self.__name.value.strip()

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    path = property(get_path, None)
    name = property(get_name, None)
