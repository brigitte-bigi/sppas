"""
:filename: sppas.ui.swapp.app_tailorphon.models.criteria.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the pronunciations of a dictionary are compared with.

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

from __future__ import annotations

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.filters import sppasBaseFilters
from sppas.src.filters import sppasStringComparator

from .columns import tailorphon_columns

# ---------------------------------------------------------------------------


class swappCriteria:
    """The criteria the user writes to select pronunciations of the dictionary.

    A criterion has three parts:

        - what it bears on: the token, the pronunciation or its syllables;
        - the function which compares, like "exact", "startswith" or "contains";
        - the value to compare with.

    The functions are the ones of sppasStringComparator, with the prefix "not_"
    for a negated one. The criteria are combined with "and" or with "or".

    This class only holds the criteria and verifies them: they are applied to a
    dictionary by swappPronunciationFilters. They are serialized into strings
    because they are transmitted by the page, and written with the result of the
    search, which has to say what was searched.

    :example:
    >>> criteria = swappCriteria("and")
    >>> criteria.append("token", "startswith", "p")
    >>> criteria.append("pronunciation", "contains", "@", negated=True)
    >>> criteria.get_all()
    [("token", "startswith", "p"), ("pronunciation", "not_contains", "@")]

    """

    def __init__(self, logic_bool: str = "and"):
        """Create criteria, with none in them.

        :param logic_bool: (str) "and" or "or", as the filters of sppas expect it
        :raises: sppasTypeError: The logic is not a string
        :raises: sppasValueError: The logic is neither "and" nor "or"

        """
        if isinstance(logic_bool, str) is False:
            raise sppasTypeError(logic_bool, "str")

        if logic_bool not in ("and", "or"):
            raise sppasValueError("logic_bool", logic_bool)

        self.__logic_bool = logic_bool
        self.__criteria = list()

    # -----------------------------------------------------------------------

    @staticmethod
    def get_columns(syllabified: bool) -> list:
        """Return what a criterion can bear on.

        :param syllabified: (bool) The dictionary has its syllables
        :return: (list of str)

        """
        if syllabified is True:
            return [tailorphon_columns.token, tailorphon_columns.pronunciation, tailorphon_columns.syllables]

        return [tailorphon_columns.token, tailorphon_columns.pronunciation]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_functions() -> list:
        """Return the functions which compare a text (list of str)."""
        return sppasStringComparator().get_function_names()

    # -----------------------------------------------------------------------

    def append(self, column: str, function: str, value: str, negated: bool = False) -> None:
        """Append a criterion.

        :param column: (str) What the criterion bears on
        :param function: (str) The name of the function
        :param value: (str) The value to compare with
        :param negated: (bool) The result of the function is negated
        :raises: sppasTypeError: One of them is of a wrong type

        """
        for _given in (column, function, value):
            if isinstance(_given, str) is False:
                raise sppasTypeError(_given, "str")

        if isinstance(negated, bool) is False:
            raise sppasTypeError(negated, "bool")

        if negated is True:
            function = "not_" + function

        self.__criteria.append((column, function, value))

    # -----------------------------------------------------------------------

    def get_all(self) -> list:
        """Return the criteria.

        :return: (list of tuple) What is compared, the function, with its prefix if it is negated, and the value each

        """
        return list(self.__criteria)

    # -----------------------------------------------------------------------

    def get_logic_bool(self) -> str:
        """Return "and" if all the criteria have to be met, and "or" if one of them is enough (str)."""
        return self.__logic_bool

    # -----------------------------------------------------------------------

    def bears_on(self, column: str) -> bool:
        """Return True if one criterion at least bears on a column.

        :param column: (str) A column
        :return: (bool)

        """
        return any(_column == column for _column, _function, _value in self.__criteria)

    # -----------------------------------------------------------------------

    def test(self) -> None:
        """Raise an exception if one of the criteria can't be compared.

        :raises: sppasKeyError: There is no criterion, one bears on something unknown, or a function is unknown
        :raises: sppasValueError: A regular expression is not valid

        """
        if len(self.__criteria) == 0:
            raise sppasKeyError("criteria", "")

        # The functions on the syllables have the same names as the ones on a string: a single comparator
        # is enough to verify all the criteria.
        _comparator = sppasStringComparator()
        for _column, _function, _value in self.__criteria:
            if _column not in swappCriteria.get_columns(syllabified=True):
                raise sppasKeyError("column", _column)

            sppasBaseFilters.test_args(_comparator, **{_function: _value})

            # A regular expression is only compiled when it is applied: it is applied to an empty string, to
            # know whether it is valid before the dictionary is searched.
            _functions = sppasBaseFilters.fix_functions(_comparator, **{_function: _value})
            _comparator.match("", _functions)

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return the criteria as strings.

        :return: (dict) The logic, then the column, the function and the value of each criterion, by their number

        """
        _data = {"logic": self.__logic_bool}

        # The strings are given to the fields of a form, whose names have to be unique: the criteria are
        # numbered.
        for _i, (_column, _function, _value) in enumerate(self.__criteria, 1):
            _number = str(_i)
            _data["column_" + _number] = _column
            _data["function_" + _number] = _function
            _data["value_" + _number] = _value

        return _data

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(data: dict) -> swappCriteria:
        """Return the criteria of the given strings.

        :param data: (dict) As serialize() returns it
        :raises: sppasValueError: The logic is missing, or is unknown
        :return: (swappCriteria)

        """
        _criteria = swappCriteria(data.get("logic", ""))
        _i = 1

        # The number of criteria is not transmitted: they are read until one is missing.
        while "column_" + str(_i) in data:
            _number = str(_i)
            _column = data["column_" + _number]
            _function = data.get("function_" + _number, "")
            _value = data.get("value_" + _number, "")

            _criteria.append(_column, _function, _value)
            _i += 1

        return _criteria
