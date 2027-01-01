"""
:filename: sppas.ui.swapp.app_tailorphon.records.criteria_form.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form of the criteria.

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

from ..models.criteria import swappCriteria
from ..models.kept_prons import swappKeptProns
from ..models.logic_bool import swappLogicBool

from .choice_field import swappChoiceField
from .criterion_line import swappCriterionLine

# ---------------------------------------------------------------------------


class swappCriteriaForm:
    """The form of the criteria: one line each, and the pronunciations to keep.

    It also has what the lines can be made of, which the controller gives: what a
    criterion can bear on, and the functions.

    """

    def __init__(self):
        """Create the form, without any line."""
        self.__lines = list()
        self.__kept_prons = swappChoiceField("tailorphon_kept", swappKeptProns())
        self.__columns = list()
        self.__functions = list()

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in the form with what a page sent: the lines are read until one is missing.

        :param data: (dict) What a page sent

        """
        self.__kept_prons.parse(data)
        self.__lines = list()

        _line = swappCriterionLine(1)
        while _line.is_sent(data) is True:
            _line.parse(data)
            self.__lines.append(_line)
            _line = swappCriterionLine(len(self.__lines) + 1)

    # -----------------------------------------------------------------------

    def add_line(self) -> None:
        """Add a line to write one more criterion, with the first column and the first function, if any."""
        _line = swappCriterionLine(len(self.__lines) + 1)

        if len(self.__columns) > 0:
            _line.column.value = self.__columns[0]

        if len(self.__functions) > 0:
            _line.function.value = self.__functions[0]

        self.__lines.append(_line)

    # -----------------------------------------------------------------------

    def get_criteria(self, logic_bool: swappLogicBool) -> swappCriteria:
        """Return the criteria the user wrote.

        :param logic_bool: (swappLogicBool) The way they are combined
        :return: (swappCriteria)

        """
        _criteria = swappCriteria(logic_bool)
        for _line in self.__lines:
            _criteria.append(_line.column.value, _line.function.value, _line.value.value, _line.is_negated())

        return _criteria

    # -----------------------------------------------------------------------

    def get_lines(self) -> list:
        """Return the lines (list)."""
        return self.__lines

    # -----------------------------------------------------------------------

    def get_kept_prons(self) -> swappChoiceField:
        """Return the field of the pronunciations to keep (swappChoiceField)."""
        return self.__kept_prons

    # -----------------------------------------------------------------------

    def get_columns(self) -> list:
        """Return what a criterion can bear on (list)."""
        return self.__columns

    # -----------------------------------------------------------------------

    def set_columns(self, columns: list) -> None:
        """Set what a criterion can bear on.

        :param columns: (list of str) Their names
        :raises: sppasTypeError: It is not a list

        """
        if isinstance(columns, list) is False:
            raise sppasTypeError(columns, "list")

        self.__columns = columns

    # -----------------------------------------------------------------------

    def get_functions(self) -> list:
        """Return the functions which can compare (list)."""
        return self.__functions

    # -----------------------------------------------------------------------

    def set_functions(self, functions: list) -> None:
        """Set the functions which can compare.

        :param functions: (list of str) Their names
        :raises: sppasTypeError: It is not a list

        """
        if isinstance(functions, list) is False:
            raise sppasTypeError(functions, "list")

        self.__functions = functions

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    lines = property(get_lines, None)
    kept_prons = property(get_kept_prons, None)
    columns = property(get_columns, set_columns)
    functions = property(get_functions, set_functions)
