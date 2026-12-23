# -*- coding: UTF-8 -*-
"""
:filename: tests.filters.test_filterset.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Filters tests of the result of a filter.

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
from dataclasses import dataclass

from sppas.src.filters import sppasFilteredSet

# ---------------------------------------------------------------------------


class TestFilterSet(unittest.TestCase):
    """Test filter result."""

    def setUp(self):
        self.s1 = "toto"
        self.s2 = "titi"
        self.s3 = "moi"

    # -----------------------------------------------------------------------

    def test_append(self):
        """Append an item and values."""

        d = sppasFilteredSet()
        self.assertEqual(0, len(d))

        # append an entry
        d.append(self.s1)
        self.assertEqual(1, len(d))

        # do not append the same entry twice
        d.append(self.s1)
        self.assertEqual(1, len(d))

        # append a different one
        d.append(self.s2)
        self.assertEqual(2, len(d))

    # -----------------------------------------------------------------------

    def test_remove(self):
        """Remove an item."""
        d = sppasFilteredSet()
        d.append(self.s1)
        d.append(self.s2)

        self.assertTrue(d.remove(self.s1))
        self.assertEqual([self.s2], list(d))
        self.assertFalse(self.s1 in d)

        # an item which is not in the set
        self.assertFalse(d.remove(self.s3))
        self.assertEqual(1, len(d))

    # -----------------------------------------------------------------------

    def test_remove_in_loop(self):
        """All the items can be removed during the iteration."""
        d = sppasFilteredSet()
        for i in range(6):
            d.append(i)
        items = list()
        for item in d:
            items.append(item)
            d.remove(item)
        self.assertEqual([0, 1, 2, 3, 4, 5], items)
        self.assertEqual(0, len(d))

    # -----------------------------------------------------------------------

    def test_copy(self):
        """Test the copy of a data set."""

        d = sppasFilteredSet()
        d.append(self.s1)
        d.append(self.s2)

        dc = d.copy()
        self.assertEqual(len(d), len(dc))

    # -----------------------------------------------------------------------

    def test_or(self):
        """Test logical "or" between two data sets."""

        d1 = sppasFilteredSet()
        d2 = sppasFilteredSet()

        d1.append(self.s1)
        d2.append(self.s1)

        res = d1 | d2
        self.assertEqual(1, len(res))

        d2.append(self.s1)
        res = d1 | d2
        self.assertEqual(1, len(res))

        d2.append(self.s2)
        res = d1 | d2
        self.assertEqual(2, len(res))

        d2.append(self.s2)
        res = d1 | d2
        self.assertEqual(2, len(res))

        d1.append(self.s3)
        res = d1 | d2
        self.assertEqual(3, len(res))

    # -----------------------------------------------------------------------

    def test_and(self):
        """Test logical "and" between two data sets."""

        d1 = sppasFilteredSet()
        d2 = sppasFilteredSet()
        d1.append(self.s1)
        d2.append(self.s1)

        result = d1 & d2
        self.assertEqual(1, len(result))

        # Nothing changed. s2 is only in d1.
        d1.append(self.s2)
        result = d1 & d2
        self.assertEqual(1, len(result))

        # OK. Add s2 in d2 too...
        d2.append(self.s2)
        result = d1 & d2
        self.assertEqual(2, len(result))

    # -----------------------------------------------------------------------

    def test_eq(self):
        """Test equality between two data sets."""

        d1 = sppasFilteredSet()
        d2 = sppasFilteredSet()
        d1.append(self.s1)
        d2.append(self.s1)
        self.assertEqual(d1, d2)
        self.assertEqual(d2, d1)

        d1.append(self.s2)
        d2.append(self.s3)
        self.assertNotEqual(d1, d2)

        d1.append(self.s3)
        d2.append(self.s2)
        self.assertEqual(d1, d2)

        # same content, sorted differently
        d1 = sppasFilteredSet()
        d2 = sppasFilteredSet()
        d1.append(self.s1)
        d1.append(self.s2)
        d2.append(self.s2)
        d2.append(self.s1)
        self.assertEqual(d1, d2)

    # -----------------------------------------------------------------------

    def test_eq_with_other_types(self):
        """Test equality with something else than a data set."""
        d = sppasFilteredSet()
        self.assertFalse(d == None)
        self.assertFalse(d == 0)

        # a list with the same content is equal
        self.assertTrue(d == list())
        self.assertFalse(d == [self.s1])
        d.append(self.s1)
        d.append(self.s2)
        self.assertTrue(d == [self.s1, self.s2])
        self.assertTrue(d == [self.s2, self.s1])
        self.assertFalse(d == [self.s1, self.s3])
        self.assertFalse(d == list())

    # -----------------------------------------------------------------------

    def test_eq_with_objects(self):
        """Test equality between two data sets."""
        @dataclass
        class Data:
            filename: str
            def __hash__(self):
                return hash(self.filename)

        data1 = Data('toto')
        data2 = Data('toto')

        d1 = sppasFilteredSet()
        d2 = sppasFilteredSet()
        d1.append(data1)
        d2.append(data1)
        self.assertEqual(d1, d2)
        self.assertEqual(d2, d1)

        # d1 == d2 because their data contents are equals.
        d1.append(data1)
        d2.append(data2)
        self.assertEqual(d1, d2)
        # however, d1 is not d2.
        self.assertFalse(d1 is d2)
