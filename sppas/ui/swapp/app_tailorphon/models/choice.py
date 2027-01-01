"""
:filename: sppas.ui.swapp.app_tailorphon.models.choice.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the user chooses among known values.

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
from sppas.core.coreutils import sppasValueError

# ---------------------------------------------------------------------------


class swappChoice:
    """What the user chooses among known values.

    A choice has its possible values, in the order they are shown, and the one which is
    chosen, if any. It refuses any other value. A value can be disabled: it is shown, and
    the user can't choose it.

    It is the base class of the choices of Tailorphon. Each one has its own values, and
    methods which say what was chosen: nobody has to compare a value.

    :example:
    >>> choice = swappChoice(("first", "second"))
    >>> choice.is_chosen()
    False
    >>> choice.choose("second")
    >>> choice.get_chosen()
    "second"

    """

    def __init__(self, values: tuple, chosen: str = ""):
        """Create a choice.

        :param values: (tuple of str) The possible values, in the order they are shown
        :param chosen: (str) The one which is chosen, empty if none
        :raises: sppasTypeError: One of them is of a wrong type
        :raises: sppasValueError: What is chosen is not one of the values

        """
        if isinstance(values, tuple) is False:
            raise sppasTypeError(values, "tuple")

        for _value in values:
            if isinstance(_value, str) is False:
                raise sppasTypeError(_value, "str")

        self.__values = values
        self.__chosen = ""
        self.__disabled = list()

        self.choose(chosen)

    # -----------------------------------------------------------------------

    def get_values(self) -> tuple:
        """Return the possible values, in the order they are shown (tuple of str)."""
        return self.__values

    # -----------------------------------------------------------------------

    def get_chosen(self) -> str:
        """Return the value which is chosen, empty if none (str)."""
        return self.__chosen

    # -----------------------------------------------------------------------

    def choose(self, value: str) -> None:
        """Choose a value.

        :param value: (str) One of the values, or an empty string to choose none
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is not one of the values

        """
        if isinstance(value, str) is False:
            raise sppasTypeError(value, "str")

        if len(value) > 0 and value not in self.__values:
            raise sppasValueError("choice", value)

        self.__chosen = value

    # -----------------------------------------------------------------------

    def parse(self, value: str) -> None:
        """Choose what a page or a file has, and nothing if it is not one of the values.

        :param value: (str) What it has

        """
        self.__chosen = ""

        if value in self.__values:
            self.__chosen = value

    # -----------------------------------------------------------------------

    def is_chosen(self) -> bool:
        """Return True if a value is chosen (bool)."""
        return len(self.__chosen) > 0

    # -----------------------------------------------------------------------

    def disable(self, value: str) -> None:
        """Disable a value: the user can't choose it.

        :param value: (str) One of the values
        :raises: sppasValueError: It is not one of the values

        """
        if value not in self.__values:
            raise sppasValueError("choice", value)

        self.__disabled.append(value)

    # -----------------------------------------------------------------------

    def is_enabled(self, value: str) -> bool:
        """Return True if the user can choose a value.

        :param value: (str) One of the values
        :return: (bool)

        """
        return value in self.__values and value not in self.__disabled

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    chosen = property(get_chosen, choose)
