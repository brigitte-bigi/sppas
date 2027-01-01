"""
:filename: sppas.ui.swapp.app_tailorphon.records.field.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A field of the page, with its name and its value.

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


class swappField:
    """A field of the page, with its name and its value.

    The name is the one of the HTML element, and the page transmits the value under this
    name. The value is always a string, which is empty when nothing is transmitted.

    :example:
    >>> field = swappField("tailorphon_token")
    >>> field.parse({"tailorphon_token": "petit"})
    >>> field.value
    "petit"

    """

    def __init__(self, name: str, value: str = ""):
        """Create a field.

        :param name: (str) The name of the field in the page
        :param value: (str) Its value
        :raises: sppasTypeError: One of them is not a string

        """
        if isinstance(name, str) is False:
            raise sppasTypeError(name, "str")

        self.__name = name
        self.__value = ""

        self.set_value(value)

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the field in the page (str)."""
        return self.__name

    # -----------------------------------------------------------------------

    def get_value(self) -> str:
        """Return the value of the field, empty if there is none (str)."""
        return self.__value

    # -----------------------------------------------------------------------

    def set_value(self, value: str) -> None:
        """Set the value of the field.

        :param value: (str) The value
        :raises: sppasTypeError: It is not a string

        """
        if isinstance(value, str) is False:
            raise sppasTypeError(value, "str")

        self.__value = value

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Set the value with what a page sent, empty if it is absent or if it is not a string.

        :param data: (dict) What a page sent

        """
        _value = data.get(self.__name, "")

        # A request may not come from the page: its values are not reliable.
        if isinstance(_value, str) is False:
            _value = ""

        self.set_value(_value)

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    name = property(get_name, None)
    value = property(get_value, set_value)
