"""
:filename: sppas.ui.swapp.services.filters.filters_criterion.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: One criterion on a property of the annotations.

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

# ---------------------------------------------------------------------------


class swappFilterCriterion:
    """A condition on one property of an annotation, with its values.

    It holds what was given, as it was given: whether its values can be used
    is not said here. It can't be modified.

    """

    def __init__(self, name: str, comparison: str, values: list, negated: bool = False, case_sensitive: bool = True):
        """Create a criterion.

        :param name: (str) The property the criterion is about
        :param comparison: (str) One of the comparisons of this property
        :param values: (list of str) What the property is compared to
        :param negated: (bool) The annotation must not meet the comparison
        :param case_sensitive: (bool) Case matters in the comparison of a text

        """
        self.__name = str(name)
        self.__comparison = str(comparison)
        self.__values = tuple(str(value) for value in values)
        self.__negated = bool(negated)
        self.__case_sensitive = bool(case_sensitive)

    # -----------------------------------------------------------------------
    # Getters
    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the property the criterion is about (str)."""
        return self.__name

    def get_comparison(self) -> str:
        """Return the comparison (str)."""
        return self.__comparison

    def get_values(self) -> tuple:
        """Return what the property is compared to (tuple of str)."""
        return self.__values

    def get_negated(self) -> bool:
        """Return True if the annotation must not meet the comparison (bool)."""
        return self.__negated

    def get_case_sensitive(self) -> bool:
        """Return True if case matters in the comparison of a text (bool)."""
        return self.__case_sensitive

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    name = property(get_name, None)
    comparison = property(get_comparison, None)
    values = property(get_values, None)
    negated = property(get_negated, None)
    case_sensitive = property(get_case_sensitive, None)
