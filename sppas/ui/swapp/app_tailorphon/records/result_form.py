"""
:filename: sppas.ui.swapp.app_tailorphon.records.result_form.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The fields of the dialog of a result.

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

from .field import swappField
from .file_form import swappFileForm

# ---------------------------------------------------------------------------


class swappResultForm:
    """The fields of the dialog of a result.

    They are the file to save the result in, and the code of the new language of the
    dictionary to create with it.

    """

    def __init__(self):
        """Create the fields, empty."""
        _path = swappField("tailorphon_path")
        _name = swappField("tailorphon_name")

        self.__file = swappFileForm(_path, _name)
        self.__code = swappField("tailorphon_new_code")

    # -----------------------------------------------------------------------

    def get_file(self) -> swappFileForm:
        """Return the file to save the result in (swappFileForm)."""
        return self.__file

    # -----------------------------------------------------------------------

    def get_code(self) -> swappField:
        """Return the field of the code of the dictionary to create (swappField)."""
        return self.__code

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in the fields with what a page sent.

        :param data: (dict) What a page sent

        """
        self.__file.parse(data)
        self.__code.parse(data)

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    file = property(get_file, None)
    code = property(get_code, None)
