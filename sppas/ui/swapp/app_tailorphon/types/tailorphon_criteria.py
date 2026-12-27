"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_criteria.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The criteria of the Tailorphon application.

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
from sppas.ui import _

from .tailorphon_criterion import swappCriterion

# ---------------------------------------------------------------------------


class swappCriteria:
    """Some criteria, which all have to be met, or one of them at least.

    :example:
    >>> criteria = swappCriteria(swappCriteria.ALL)
    >>> criteria.append(swappCriterion("token", "startswith", "p"))

    """

    ALL = "and"
    ANY = "or"

    def __init__(self, logic_bool: str = ALL):
        """Create criteria, with none in them.

        :param logic_bool: (str) ALL or ANY, as the filters of sppas expect it

        """
        self.__logic_bool = logic_bool
        self.__criteria = list()

    # -----------------------------------------------------------------------

    def append(self, criterion: swappCriterion) -> None:
        """Append a criterion.

        :param criterion: (swappCriterion) The criterion
        :raises: sppasTypeError: It is not a swappCriterion

        """
        if isinstance(criterion, swappCriterion) is False:
            raise sppasTypeError(criterion, "swappCriterion")

        self.__criteria.append(criterion)

    # -----------------------------------------------------------------------

    def get_logic_bool(self) -> str:
        """Return ALL or ANY (str)."""
        return self.__logic_bool

    # -----------------------------------------------------------------------

    def bears_on(self, column: str) -> bool:
        """Return True if one criterion at least bears on a column.

        :param column: (str) A column
        :return: (bool)

        """
        for _criterion in self.__criteria:
            if _criterion.get_column() == column:
                return True

        return False

    # -----------------------------------------------------------------------

    def test(self) -> None:
        """Raise an exception if one of the criteria can't be compared.

        :raises: sppasKeyError: There is no criterion, one bears on something unknown, or a function is unknown
        :raises: sppasValueError: A regular expression is not valid, or the logic is unknown

        """
        sppasBaseFilters.fix_logic_bool(logic_bool=self.__logic_bool)
        if len(self.__criteria) == 0:
            raise sppasKeyError("criteria", "")
        for _criterion in self.__criteria:
            _criterion.test()

    # -----------------------------------------------------------------------

    def get_text(self) -> str:
        """Return the criteria in words (str)."""
        _joined = _("{:s} and {:s}")
        if self.__logic_bool == swappCriteria.ANY:
            _joined = _("{:s} or {:s}")

        _text = ""
        for _criterion in self.__criteria:
            if len(_text) == 0:
                _text = _criterion.get_text()
            else:
                _text = _joined.format(_text, _criterion.get_text())

        return _text

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return the criteria as strings.

        :return: (dict) The logic, then the column, the function and the value of each criterion, by their number

        """
        _data = {"logic": self.__logic_bool}
        for _i, _criterion in enumerate(self.__criteria, 1):
            _data["column_{:d}".format(_i)] = _criterion.get_column()
            _data["function_{:d}".format(_i)] = _criterion.get_predicate()
            _data["value_{:d}".format(_i)] = _criterion.get_value()

        return _data

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(data: dict) -> swappCriteria:
        """Return the criteria of the given strings.

        :param data: (dict) As serialize() returns it
        :return: (swappCriteria)

        """
        _criteria = swappCriteria(data.get("logic", ""))
        _i = 1
        while "column_{:d}".format(_i) in data:
            _criteria.append(swappCriterion.parse(data["column_{:d}".format(_i)],
                                                  data.get("function_{:d}".format(_i), ""),
                                                  data.get("value_{:d}".format(_i), "")))
            _i += 1

        return _criteria

    # -----------------------------------------------------------------------

    def __iter__(self):
        """Browse the criteria."""
        return iter(self.__criteria)

    # -----------------------------------------------------------------------

    def __len__(self) -> int:
        """Return the number of criteria."""
        return len(self.__criteria)
