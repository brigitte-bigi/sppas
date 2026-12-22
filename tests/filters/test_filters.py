# -*- coding: UTF-8 -*-
"""
:filename: tests.filters.test_filters.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Filters tests for the base filters system.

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

import unittest

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.src.filters import sppasBaseComparator
from sppas.src.filters import sppasStringComparator
from sppas.src.filters import sppasBaseFilters
from sppas.src.filters import sppasFilteredSet

# ---------------------------------------------------------------------------


class TestBaseFilters(unittest.TestCase):

    def test_instantiation(self):
        """Test sppasBaseFilters init."""
        obj = object()
        base_filters = sppasBaseFilters(obj)
        self.assertEqual(base_filters._obj, obj)

    # -----------------------------------------------------------------------

    def test_test_args(self):
        comparator = sppasBaseComparator()
        with self.assertRaises(sppasKeyError):
            sppasBaseFilters.test_args(comparator, invalid_arg=1)

        # valid arguments
        comparator = sppasStringComparator()
        sppasBaseFilters.test_args(comparator, exact="a", not_exact="b", logic_bool="or")

        # the logic bool can't be reversed
        with self.assertRaises(sppasKeyError):
            sppasBaseFilters.test_args(comparator, exact="a", not_logic_bool="or")

    # -----------------------------------------------------------------------

    def test_fix_logic_bool(self):
        result = sppasBaseFilters.fix_logic_bool()
        self.assertEqual(result, "and")

        kwargs = {"logic_bool": "and"}
        result = sppasBaseFilters.fix_logic_bool(**kwargs)
        self.assertEqual(result, "and")

        kwargs = {"logic_bool": "invalid"}
        with self.assertRaises(sppasValueError):
            sppasBaseFilters.fix_logic_bool(**kwargs)

    # -----------------------------------------------------------------------

    def test_fix_functions(self):
        """Test sppasBaseFilters fix_functions."""
        # no kwargs
        comparator = sppasBaseComparator()
        result = sppasBaseFilters.fix_functions(comparator)
        self.assertEqual(result, [])

        # valid non-empty kwargs
        comparator = sppasStringComparator()
        kwargs = {'exact': "10", 'contains': "0"}
        result = sppasBaseFilters.fix_functions(comparator, **kwargs)
        self.assertEqual(
            result,
            [(comparator.get('exact'), "10", False), (comparator.get('contains'), "0", False)])

        # valid non-empty kwargs with 'not'
        kwargs = {'not_exact': "10", 'contains': "0"}
        result = sppasBaseFilters.fix_functions(comparator, **kwargs)
        self.assertEqual(
            result,
            [(comparator.get('exact'), "10", True), (comparator.get('contains'), "0", False)])

        # an invalid function name is ignored
        kwargs = {'invalid': "10"}
        result = sppasBaseFilters.fix_functions(comparator, **kwargs)
        self.assertEqual(result, [])

        # an invalid function value is not controlled
        kwargs = {'exact': 10}
        result = sppasBaseFilters.fix_functions(comparator, **kwargs)
        self.assertEqual(result, [(comparator.get('exact'), 10, False)])

# ---------------------------------------------------------------------------


class NameFilters(sppasBaseFilters):
    """Filter a list of names."""

    def name(self, **kwargs) -> sppasFilteredSet:
        """Return the names matching the given predicates."""
        comparator = sppasStringComparator()
        sppasBaseFilters.test_args(comparator, **kwargs)
        logic_bool = sppasBaseFilters.fix_logic_bool(**kwargs)
        functions = sppasBaseFilters.fix_functions(comparator, **kwargs)

        data = sppasFilteredSet()
        for item in self._obj:
            if comparator.match(item, functions, logic_bool) is True:
                data.append(item)
        return data

# ---------------------------------------------------------------------------


class TestFiltering(unittest.TestCase):
    """Test a complete filter: predicates, comparator and filtered set."""

    def setUp(self):
        self.filters = NameFilters(["Paul", "Paola", "Tao", "Hélène"])

    # -----------------------------------------------------------------------

    def test_one_predicate(self):
        self.assertEqual(["Paul", "Paola"], list(self.filters.name(startswith="Pa")))
        self.assertEqual(["Tao", "Hélène"], list(self.filters.name(not_startswith="Pa")))
        self.assertEqual(["Hélène"], list(self.filters.name(aexact="helene")))
        self.assertEqual([], list(self.filters.name(exact="helene")))

    # -----------------------------------------------------------------------

    def test_several_predicates(self):
        self.assertEqual(["Paul"], list(self.filters.name(startswith="Pa", not_endswith="a")))
        self.assertEqual(
            ["Paul", "Paola", "Tao"],
            list(self.filters.name(startswith="Pa", endswith="o", logic_bool="or")))

    # -----------------------------------------------------------------------

    def test_operators(self):
        starts = self.filters.name(startswith="Pa")
        contains = self.filters.name(contains="ao")
        self.assertEqual(["Paul", "Paola", "Tao"], list(starts | contains))
        self.assertEqual(["Paola"], list(starts & contains))
