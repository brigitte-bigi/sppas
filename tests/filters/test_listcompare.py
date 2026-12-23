# -*- coding: UTF-8 -*-
"""
:filename: tests.filters.test_listcompare.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test sppasListComparator().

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
from sppas.core.coreutils import sppasValueError
from sppas.src.filters import sppasListComparator

# ---------------------------------------------------------------------------


class TestListComparator(unittest.TestCase):
    """Test the comparison of the number of elements of a list."""

    def setUp(self):
        self.lc = sppasListComparator()
        self.elements = ["a", "b", "c"]

    # -----------------------------------------------------------------------

    def test_members(self):
        """Each function is given by its name."""
        self.assertEqual(["leq", "lne", "lgt", "llt", "lle", "lge"], self.lc.get_function_names())
        self.assertEqual(self.lc.leq, self.lc.get("leq"))
        self.assertEqual(self.lc.lne, self.lc.get("lne"))
        self.assertEqual(self.lc.lgt, self.lc.get("lgt"))
        self.assertEqual(self.lc.llt, self.lc.get("llt"))
        self.assertEqual(self.lc.lle, self.lc.get("lle"))
        self.assertEqual(self.lc.lge, self.lc.get("lge"))
        with self.assertRaises(sppasValueError):
            self.lc.get("eq")

    # -----------------------------------------------------------------------

    def test_compare(self):
        """Compare the number of elements with a lower, an equal and a greater number."""
        expected = {
            "leq": (False, True, False),
            "lne": (True, False, True),
            "lgt": (True, False, False),
            "llt": (False, False, True),
            "lle": (False, True, True),
            "lge": (True, True, False)
        }
        for name in expected:
            with self.subTest(name=name):
                function = self.lc.get(name)
                self.assertEqual(expected[name], tuple(function(self.elements, x) for x in (2, 3, 4)))

    # -----------------------------------------------------------------------

    def test_decimal_numbers(self):
        """The number is not truncated, even if it is given in a string."""
        expected = {
            "leq": (False, False),
            "lne": (True, True),
            "lgt": (True, False),
            "llt": (False, True),
            "lle": (False, True),
            "lge": (True, False)
        }
        for name in expected:
            with self.subTest(name=name):
                function = self.lc.get(name)
                self.assertEqual(expected[name], (function(self.elements, 2.5), function(self.elements, 3.5)))
                self.assertEqual(expected[name], (function(self.elements, "2.5"), function(self.elements, "3.5")))
                self.assertEqual(function(self.elements, 3), function(self.elements, "3.0"))
                with self.assertRaises(sppasTypeError):
                    function(self.elements, "\xbd")

    # -----------------------------------------------------------------------

    def test_types(self):
        """The elements are in a list or in a tuple, and the number can be in a string."""
        for name in self.lc.get_function_names():
            with self.subTest(name=name):
                function = self.lc.get(name)
                expected = function(self.elements, 3)
                self.assertEqual(expected, function(tuple(self.elements), 3))
                self.assertEqual(expected, function(self.elements, 3.))
                self.assertEqual(expected, function(self.elements, "3"))
                with self.assertRaises(sppasTypeError):
                    function("abc", 3)
                with self.assertRaises(sppasTypeError):
                    function(self.elements, "three")
                with self.assertRaises(sppasTypeError):
                    function(self.elements, None)
