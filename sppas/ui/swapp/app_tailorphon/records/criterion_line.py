"""
:filename: sppas.ui.swapp.app_tailorphon.records.criterion_line.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The fields of a criterion.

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
from .field_group import swappFieldGroup

# ---------------------------------------------------------------------------


class swappCriterionLine:
    """The fields of a criterion, which are a line of the form.

    They are what the criterion bears on, the function which compares, the value to
    compare with, and whether the criterion is negated. Their names end with the number of
    the line.

    """

    def __init__(self, number: int):
        """Create the fields of a criterion, empty.

        :param number: (int) The number of the line, the first one being 1

        """
        _end = str(number)
        self.__number = number
        self.__column = swappFieldGroup("tailorphon_criterion_column_").get_field(_end)
        self.__function = swappFieldGroup("tailorphon_criterion_function_").get_field(_end)
        self.__negation = swappFieldGroup("tailorphon_criterion_negated_").get_field(_end)
        self.__value = swappFieldGroup("tailorphon_criterion_value_").get_field(_end)
        self.__is_negated = False

    # -----------------------------------------------------------------------

    def get_number(self) -> int:
        """Return the number of the line (int)."""
        return self.__number

    # -----------------------------------------------------------------------

    def get_column(self) -> swappField:
        """Return the field of what the criterion bears on (swappField)."""
        return self.__column

    # -----------------------------------------------------------------------

    def get_function(self) -> swappField:
        """Return the field of the function which compares (swappField)."""
        return self.__function

    # -----------------------------------------------------------------------

    def get_negation(self) -> swappField:
        """Return the field which negates the criterion (swappField)."""
        return self.__negation

    # -----------------------------------------------------------------------

    def get_value(self) -> swappField:
        """Return the field of the value to compare with (swappField)."""
        return self.__value

    # -----------------------------------------------------------------------

    def is_sent(self, data: dict) -> bool:
        """Return True if a page sent this line.

        :param data: (dict) What a page sent
        :return: (bool)

        """
        return self.__column.name in data

    # -----------------------------------------------------------------------

    def is_negated(self) -> bool:
        """Return True if the criterion is negated (bool)."""
        return self.__is_negated

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in the fields with what a page sent.

        :param data: (dict) What a page sent

        """
        for _field in (self.__column, self.__function, self.__negation, self.__value):
            _field.parse(data)

        # A switch which is not on is not sent, whatever its value.
        self.__is_negated = self.__negation.name in data

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    number = property(get_number, None)
    column = property(get_column, None)
    function = property(get_function, None)
    negation = property(get_negation, None)
    value = property(get_value, None)
