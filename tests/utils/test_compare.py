# -*- coding:utf-8 -*-
"""
:filename: tests.utils.test_compare.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Test for compare.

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

import collections
import unittest

from sppas.src.utils.compare import sppasCompare
from sppas.src.utils.datatype import bidict

# ---------------------------------------------------------------------------


class TestCompare(unittest.TestCase):

    def setUp(self):
        self.cmp = sppasCompare(verbose=False, case_sensitive=False)

    def test_equals_items(self):
        # Compare numeric values
        self.assertTrue(self.cmp.equals_items(5, 5))
        self.assertTrue(self.cmp.equals_items(5, 5.0))
        self.assertFalse(self.cmp.equals_items(4, 4.1))
        self.assertTrue(self.cmp.equals_items(4.00001, 4.00002))

        # Compare strings
        self.assertTrue(self.cmp.equals_items("aéè", "aéè"))
        self.assertTrue(self.cmp.equals_items("Aéè", "aéè"))
        self.cmp.set_case_sensitive(True)
        self.assertFalse(self.cmp.equals_items("Aéè", "aéè"))
        self.assertFalse(self.cmp.equals_items(u"Aéè", u"aéè"))
        self.cmp.set_case_sensitive(False)
        self.assertTrue(self.cmp.equals_items(u"Aéè", u"aéè"))
        #self.assertTrue(self.cmp.equals_items("Aéè", u"aéè"))

    def test_equals_lists(self):
        l1 = [1, 2, 3, 4]
        l2 = [1, 3, 4, 2]
        self.assertTrue(self.cmp.equals_lists(l1, l1))
        self.assertTrue(self.cmp.equals_lists(l2, l2))
        self.assertFalse(self.cmp.equals_lists(l1, l2))

    def test_equals_dicts(self):
        d1 = {1: "one", 2: "two"}
        d2 = {2: "TWO", 1: "ONE"}
        self.assertTrue(self.cmp.equals(d1, d2))

    # -----------------------------------------------------------------------

    def test_contains(self):
        list1 = ["a", "b", "c", "d", "e", "f"]
        list2 = ["c", "d", "e"]
        list3 = [1, 21, 23]
        list4 = []
        tuple1 = ("b", "c", "d")
        list5 = [("a", "b"), ("c", "d"), ("e", "f")]
        list6 = [("c", "d")]
        list7 = ["a", "b", "c", "z"]
        list8 = ["b", "a"]

        self.assertTrue(sppasCompare.contains(list1, list2))
        self.assertFalse(sppasCompare.contains(list1, list3))
        # /!\ an empty list is always contained in an other list
        self.assertTrue(sppasCompare.contains(list1, list4))
        self.assertTrue(sppasCompare.contains(list5, list6))
        self.assertFalse(sppasCompare.contains(list1, tuple1))
        self.assertFalse(sppasCompare.contains(list1, list7))
        self.assertFalse(sppasCompare.contains(list1, list8))

    # -----------------------------------------------------------------------

    def test_options(self):
        """The options are the same ones when they are given to the constructor or set after."""
        for value in (False, 0, None):
            self.assertTrue(sppasCompare(case_sensitive=value).equals("A", "a"))
            self.cmp.set_case_sensitive(value)
            self.assertTrue(self.cmp.equals("A", "a"))
        for value in (True, 1):
            self.assertFalse(sppasCompare(case_sensitive=value).equals("A", "a"))
            self.cmp.set_case_sensitive(value)
            self.assertFalse(self.cmp.equals("A", "a"))

            with self.assertLogs(level="INFO") as logs:
                sppasCompare(verbose=value).equals([1], [1, 2])
                self.cmp.set_verbose(value)
                self.cmp.equals([1], [1, 2])
            self.assertEqual(2, len(logs.output))

    # -----------------------------------------------------------------------

    def test_verbose(self):
        """The reason of each difference is logged."""
        self.cmp.set_verbose(True)
        for data1, data2 in (
                (None, 1), ([1], (1,)), ([1], [1, 2]), ({1: 2}, [1]), ({1: 2}, {2: 2}), (1.5, 1.6), (1.5, "a"), (1, 2),
                ("a", 1), ("a", "b")):
            with self.assertLogs(level="INFO") as logs:
                self.assertFalse(self.cmp.equals(data1, data2))
            self.assertEqual(1, len(logs.output), logs.output)

        with self.assertLogs(level="INFO") as logs:
            self.assertFalse(self.cmp.equals_lists(None, [1]))
            self.assertFalse(self.cmp.equals_dictionaries({}, None))
        self.assertIn("lists", logs.output[0])
        self.assertIn("dictionaries", logs.output[1])

    # -----------------------------------------------------------------------

    def test_equals(self):
        """Any type of data can be compared to any other one."""
        self.assertFalse(self.cmp.equals(None, None))
        data = (1, 1.5, "a", [1], (1,), {1: "a"}, "yes")
        for i, data1 in enumerate(data):
            for j, data2 in enumerate(data):
                self.assertEqual(i == j, self.cmp.equals(data1, data2), (data1, data2))

    # -----------------------------------------------------------------------

    def test_equals_nested(self):
        """The lists and the dictionaries are compared at any level."""
        data = {"a": [1, {"b": [2., "C"]}], "d": {"e": None}}
        self.assertTrue(self.cmp.equals(data, {"d": {"e": None}, "a": [1, {"b": [2.00001, "c"]}]}))
        self.assertFalse(self.cmp.equals(data, {"d": {"e": None}, "a": [1, {"b": [2.1, "c"]}]}))
        self.assertFalse(self.cmp.equals(data, {"d": {"e": 1}, "a": [1, {"b": [2., "c"]}]}))
        self.assertFalse(self.cmp.equals(data, {"d": ["e"], "a": [1, {"b": [2., "c"]}]}))
        self.assertFalse(self.cmp.equals([[1, 2], [3]], [[1, 2], 3]))

    # -----------------------------------------------------------------------

    def test_equals_dictionaries(self):
        """The dictionaries have the same keys, whatever their type."""
        self.assertFalse(self.cmp.equals_dictionaries({1: "a"}, {2: "a"}))
        self.assertFalse(self.cmp.equals_dictionaries({1: "a", 2: "b"}, {1: "a", 3: "b"}))
        self.assertFalse(self.cmp.equals_dictionaries({1: "a"}, {1: "a", 2: "b"}))
        self.assertFalse(self.cmp.equals_dictionaries({1: "a", 2: "b"}, {1: "a"}))
        self.assertTrue(self.cmp.equals_dictionaries({}, {}))
        self.assertTrue(self.cmp.equals({"a": 1}, collections.OrderedDict({"a": 1})))
        self.assertTrue(self.cmp.equals(bidict({"a": 1}), {"a": 1, 1: "A"}))

    # -----------------------------------------------------------------------

    def test_equals_float(self):
        """A float is compared to any number, and it is different of anything else."""
        self.assertTrue(self.cmp.equals_items(5., 5))
        self.assertFalse(self.cmp.equals_items(5., 6))
        for item in ("5.0", None, [5.], b"5"):
            self.assertFalse(self.cmp.equals_items(5., item))
            self.assertFalse(self.cmp.equals_items(item, 5.))

    # -----------------------------------------------------------------------

    def test_equals_strings(self):
        """The bytes are the ones of a text, with the encoding of SPPAS."""
        self.assertTrue(self.cmp.equals_strings("é", "é".encode("utf-8")))
        self.assertTrue(self.cmp.equals_strings("É".encode("utf-8"), "é"))
        self.assertTrue(self.cmp.equals_strings(b"abc", b"ABC"))
        self.assertFalse(self.cmp.equals_strings(b"abc", b"abd"))
        self.assertFalse(self.cmp.equals_strings("a", 1))
        self.assertFalse(self.cmp.equals_strings(1, "a"))

        # Some bytes which are not the ones of a text
        self.assertTrue(self.cmp.equals_strings(b"\xff", b"\xff"))
        self.assertFalse(self.cmp.equals_strings(b"\xff", b"\xfe"))
