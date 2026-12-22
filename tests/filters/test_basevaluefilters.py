# -*- coding: UTF-8 -*-
"""
:filename: tests.filters.test_basevaluefilters.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test sppasBaseValueFilters().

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

from sppas.src.filters import sppasBaseFilters
from sppas.src.filters import sppasBaseValueFilters
from sppas.src.filters import sppasNumericComparator
from sppas.src.filters import sppasStringComparator

# ---------------------------------------------------------------------------


class TestBaseValueFilters(unittest.TestCase):
    """Test the values representing the functions of a filter."""

    def test_init(self):
        """It is a filter system, with the object to be filtered."""
        obj = ["a", "b"]
        filters = sppasBaseValueFilters(obj)
        self.assertIsInstance(filters, sppasBaseFilters)
        self.assertIs(obj, filters._obj)

    # -----------------------------------------------------------------------

    def test_fix_function_values(self):
        """The name of each function is given with the expected value."""
        sc = sppasStringComparator()
        self.assertEqual(list(), sppasBaseValueFilters.fix_function_values(sc))
        self.assertEqual(["exact = \xea"], sppasBaseValueFilters.fix_function_values(sc, exact="\xea"))
        self.assertEqual(["startswith = a", "endswith = b"],
                         sppasBaseValueFilters.fix_function_values(sc, startswith="a", logic_bool="or", endswith="b"))
        self.assertEqual(["not_exact = a", "endswith = b"],
                         sppasBaseValueFilters.fix_function_values(sc, not_exact="a", endswith="b"))
        self.assertEqual(list(), sppasBaseValueFilters.fix_function_values(sc, not_logic_bool="and", unknown="a"))
        nc = sppasNumericComparator()
        self.assertEqual(["ge = 1", "le = 4.0"], sppasBaseValueFilters.fix_function_values(nc, ge=1, le=4.))
