"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_criterion.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A criterion of the Tailorphon application.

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
from sppas.src.filters import sppasBaseFilters
from sppas.src.filters import sppasStringComparator
from sppas.ui import _

from .tailorphon_columns import swappColumns
from .tailorphon_functions import swappFunctions

# ---------------------------------------------------------------------------


class swappCriterion:
    """What a pronunciation is compared with: a column, a function, a value.

    The comparison is the one of the filters of sppas: the name of a negated
    function has their prefix.

    :example:
    >>> criterion = swappCriterion("pronunciation", "contains", "@", negated=True)
    >>> criterion.get_arguments()
    {"not_contains": "@"}

    """

    # What the filters of sppas expect before the name of a negated function.
    __NEGATED = "not_"

    def __init__(self, column: str = swappColumns.TOKEN, function: str = "exact", value: str = "",
                 negated: bool = False):
        """Create a criterion.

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

        self.__column = column
        self.__function = function
        self.__value = value
        self.__negated = negated

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(column: str, predicate: str, value: str) -> swappCriterion:
        """Return the criterion whose function is written as the filters of sppas do.

        :param column: (str) What the criterion bears on
        :param predicate: (str) The name of the function, with its prefix if it is negated
        :param value: (str) The value to compare with
        :return: (swappCriterion)

        """
        _function = predicate.removeprefix(swappCriterion.__NEGATED)

        return swappCriterion(column, _function, value, _function != predicate)

    # -----------------------------------------------------------------------

    def get_column(self) -> str:
        """Return what the criterion bears on (str)."""
        return self.__column

    # -----------------------------------------------------------------------

    def get_function(self) -> str:
        """Return the name of the function (str)."""
        return self.__function

    # -----------------------------------------------------------------------

    def get_value(self) -> str:
        """Return the value to compare with (str)."""
        return self.__value

    # -----------------------------------------------------------------------

    def is_negated(self) -> bool:
        """Return True if the result of the function is negated (bool)."""
        return self.__negated

    # -----------------------------------------------------------------------

    def get_predicate(self) -> str:
        """Return the function as the filters of sppas expect it (str)."""
        if self.__negated is True:
            return swappCriterion.__NEGATED + self.__function

        return self.__function

    # -----------------------------------------------------------------------

    def get_arguments(self) -> dict:
        """Return the arguments the filters of sppas expect.

        :return: (dict) key=function, value=the value to compare with

        """
        return {self.get_predicate(): self.__value}

    # -----------------------------------------------------------------------

    def test(self) -> None:
        """Raise an exception if nothing can be compared with the criterion.

        :raises: sppasKeyError: What it bears on is unknown, or its function is
        :raises: sppasValueError: Its regular expression is not valid

        """
        if self.__column not in swappColumns().get_compared(syllabified=True):
            raise sppasKeyError("column", self.__column)

        _comparator = sppasStringComparator()
        sppasBaseFilters.test_args(_comparator, **self.get_arguments())
        _comparator.match("", sppasBaseFilters.fix_functions(_comparator, **self.get_arguments()))

    # -----------------------------------------------------------------------

    def get_text(self) -> str:
        """Return the criterion in words.

        :raises: sppasKeyError: What it bears on is unknown, or its function is
        :return: (str)

        """
        _text = _("{:s} {:s} \"{:s}\"").format(swappColumns().get_text(self.__column),
                                               swappFunctions().get_text(self.__function), self.__value)
        if self.__negated is True:
            _text = _("not ({:s})").format(_text)

        return _text
