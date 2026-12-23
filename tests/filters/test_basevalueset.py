# -*- coding: UTF-8 -*-
"""
:filename: tests.filters.test_basevalueset.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test sppasBaseValueSet().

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

from sppas.core.coreutils import sppasTypeError
from sppas.src.filters import sppasFilteredSet
from sppas.src.filters import sppasBaseValueSet

# ---------------------------------------------------------------------------


class TestBaseValueSet(unittest.TestCase):
    """Test the set of data, each one with its values."""

    def test_append(self):
        """Append a data and its values."""
        d = sppasBaseValueSet()
        self.assertEqual(0, len(d))
        self.assertIsNone(d.get_value("a"))

        d.append("a", ["exact = a"])
        self.assertEqual(1, len(d))
        self.assertEqual(["exact = a"], d.get_value("a"))

        # the values of a data which is already in the set are merged
        d.append("a", ["exact = a", "contains = a"])
        self.assertEqual(1, len(d))
        self.assertEqual(["exact = a", "contains = a"], d.get_value("a"))

        # a data can have no value
        d.append("b", list())
        self.assertEqual(2, len(d))
        self.assertEqual(list(), d.get_value("b"))

    # -----------------------------------------------------------------------

    def test_append_type(self):
        """The values are in a list."""
        d = sppasBaseValueSet()
        for value in (None, "exact = a", ("exact = a", ), {"exact = a"}):
            with self.subTest(value=value):
                with self.assertRaises(sppasTypeError):
                    d.append("a", value)
        self.assertEqual(0, len(d))

    # -----------------------------------------------------------------------

    def test_append_keeps_given_values(self):
        """The list which was given is not modified."""
        values = ["exact = a"]
        d = sppasBaseValueSet()
        d.append("a", values)
        d.append("a", ["contains = a"])
        self.assertEqual(["exact = a"], values)

    # -----------------------------------------------------------------------

    def test_remove(self):
        """Remove a data, or do nothing if it is not in the set."""
        d = sppasBaseValueSet()
        d.append("a", ["exact = a"])
        d.remove("b")
        self.assertEqual(1, len(d))
        d.remove("a")
        self.assertEqual(0, len(d))
        self.assertIsNone(d.get_value("a"))

    # -----------------------------------------------------------------------

    def test_copy(self):
        """A change in the copy does not change the initial set."""
        d = sppasBaseValueSet()
        d.append("a", ["exact = a"])
        c = d.copy()
        self.assertIsInstance(c, sppasBaseValueSet)
        self.assertEqual(d, c)
        c.append("a", ["contains = a"])
        c.append("b", ["exact = b"])
        self.assertEqual(1, len(d))
        self.assertEqual(["exact = a"], d.get_value("a"))

    # -----------------------------------------------------------------------

    def test_iter(self):
        """The data are in the order in which they were appended."""
        d = sppasBaseValueSet()
        for data in ("c", "a", "b", "a"):
            d.append(data, ["exact = " + data])
        self.assertEqual(["c", "a", "b"], list(d))

        # a data can be removed during the iteration
        for data in d:
            d.remove(data)
        self.assertEqual(0, len(d))

    # -----------------------------------------------------------------------

    def test_contains(self):
        d = sppasBaseValueSet()
        d.append("a", ["exact = a"])
        self.assertTrue("a" in d)
        self.assertFalse("b" in d)

    # -----------------------------------------------------------------------

    def test_hashable(self):
        """Only a hashable data can be appended."""
        d = sppasBaseValueSet()
        with self.assertRaises(TypeError):
            d.append(["a"], ["exact = a"])

    # -----------------------------------------------------------------------

    def test_eq(self):
        """Two sets are equal if they have the same data with the same values."""
        d1 = sppasBaseValueSet()
        d2 = sppasBaseValueSet()
        self.assertTrue(d1 == d2)

        d1.append("a", ["exact = a", "contains = a"])
        self.assertFalse(d1 == d2)
        d2.append("a", ["exact = a"])
        self.assertFalse(d1 == d2)

        # the order of the values does not matter
        d2.append("a", ["contains = a"])
        self.assertTrue(d1 == d2)

        # the order of the data does not matter
        d1.append("b", ["exact = b"])
        d1.append("c", ["exact = c"])
        d2.append("c", ["exact = c"])
        d2.append("b", ["exact = b"])
        self.assertTrue(d1 == d2)

        # same length but not the same data
        d1.append("d", ["exact = d"])
        d2.append("e", ["exact = d"])
        self.assertFalse(d1 == d2)

    # -----------------------------------------------------------------------

    def test_or(self):
        """The data of any of the sets, with the values of both."""
        d1 = sppasBaseValueSet()
        d1.append("a", ["exact = a"])
        d1.append("b", ["exact = b"])
        d2 = sppasBaseValueSet()
        d2.append("c", ["exact = c"])
        d2.append("a", ["contains = a"])

        res = d1 | d2
        self.assertIsInstance(res, sppasBaseValueSet)
        self.assertEqual(["a", "b", "c"], list(res))
        self.assertEqual(["exact = a", "contains = a"], res.get_value("a"))
        self.assertEqual(["exact = b"], res.get_value("b"))
        self.assertEqual(["exact = c"], res.get_value("c"))

        # the sets which are combined are not modified
        self.assertEqual(["a", "b"], list(d1))
        self.assertEqual(["exact = a"], d1.get_value("a"))
        self.assertEqual(["c", "a"], list(d2))
        self.assertEqual(["contains = a"], d2.get_value("a"))

    # -----------------------------------------------------------------------

    def test_and(self):
        """The data which are in both sets, with the values of both."""
        d1 = sppasBaseValueSet()
        d1.append("a", ["exact = a"])
        d1.append("b", ["exact = b"])
        d2 = sppasBaseValueSet()
        d2.append("c", ["exact = c"])

        self.assertEqual(0, len(d1 & d2))

        d2.append("a", ["contains = a"])
        res = d1 & d2
        self.assertIsInstance(res, sppasBaseValueSet)
        self.assertEqual(["a"], list(res))
        self.assertEqual(["exact = a", "contains = a"], res.get_value("a"))

        # the sets which are combined are not modified
        self.assertEqual(["exact = a"], d1.get_value("a"))
        self.assertEqual(["contains = a"], d2.get_value("a"))

    # -----------------------------------------------------------------------

    def test_values_are_not_shared(self):
        """The values of a data are not the ones of another data nor of a copy."""
        values = ["exact = a"]
        d = sppasBaseValueSet()
        d.append("a", values)
        d.append("b", values)
        c = d.copy()
        d.get_value("a").append("contains = a")
        self.assertEqual(["exact = a", "contains = a"], d.get_value("a"))
        self.assertEqual(["exact = a"], d.get_value("b"))
        self.assertEqual(["exact = a"], c.get_value("a"))
        self.assertEqual(["exact = a"], values)

    # -----------------------------------------------------------------------

    def test_operators_without_values(self):
        """The data of a set without values have an empty list of values."""
        d = sppasBaseValueSet()
        d.append("a", ["exact = a"])
        d.append("b", ["exact = b"])
        other = sppasFilteredSet()
        other.append("a")
        other.append("c")

        res = d | other
        self.assertIsInstance(res, sppasBaseValueSet)
        self.assertEqual(["a", "b", "c"], list(res))
        self.assertEqual(["exact = a"], res.get_value("a"))
        self.assertEqual(list(), res.get_value("c"))

        res = d & other
        self.assertIsInstance(res, sppasBaseValueSet)
        self.assertEqual(["a"], list(res))
        self.assertEqual(["exact = a"], res.get_value("a"))

    # -----------------------------------------------------------------------

    def test_filtered_set(self):
        """It is a filtered set, and it says what is added and removed."""
        d = sppasBaseValueSet()
        self.assertIsInstance(d, sppasFilteredSet)
        self.assertTrue(d.append("a", ["exact = a"]))
        self.assertFalse(d.append("a", ["contains = a"]))
        self.assertTrue(d.remove("a"))
        self.assertFalse(d.remove("a"))

    # -----------------------------------------------------------------------

    def test_eq_without_values(self):
        """The values are ignored if the other one has no values."""
        d = sppasBaseValueSet()
        self.assertFalse(d == None)
        self.assertFalse(d == 0)
        self.assertTrue(d == list())

        d.append("a", ["exact = a"])
        self.assertTrue(d == ["a"])
        self.assertFalse(d == ["b"])
        fs = sppasFilteredSet()
        fs.append("a")
        self.assertTrue(d == fs)
        self.assertTrue(fs == d)

    # -----------------------------------------------------------------------

    def test_same_content(self):
        """Two data with the same content but not the same hash are distinct."""
        class Data:
            def __init__(self, identifier):
                self.identifier = identifier

            def __hash__(self):
                return hash(self.identifier)

            def __eq__(self, other):
                return True

        d1 = Data(1)
        d2 = Data(2)
        d = sppasBaseValueSet()
        self.assertTrue(d.append(d1, ["exact = a"]))
        self.assertTrue(d.append(d2, ["exact = a"]))
        self.assertEqual(2, len(d))
