# -*- coding: UTF-8 -*-
"""
:filename: tests.filters.test_compare.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Filters tests, for comparator systems.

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

import datetime
import unittest

from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.filters import sppasBaseComparator
from sppas.src.filters import sppasStringComparator
from sppas.src.filters import sppasDatetimeComparator
from sppas.src.filters import sppasNumericComparator

# ---------------------------------------------------------------------------


class TestBaseComparator(unittest.TestCase):

    def test_instantiation(self):
        """Test sppasBaseComparator init."""
        comparator = sppasBaseComparator()
        self.assertIsInstance(comparator, sppasBaseComparator)
        self.assertEqual(comparator._methods, {})

        # callable values
        comparator._methods['method1'] = lambda: None
        self.assertTrue(callable(comparator._methods['method1']))

    def test_get_function_names(self):
        """Test sppasBaseComparator get_function_names."""
        comparator = sppasBaseComparator()
        self.assertEqual(comparator.get_function_names(), [])

    def test_get(self):
        """Test sppasBaseComparator get."""
        comparator = sppasBaseComparator()

        # existing function
        comparator._methods['method1'] = lambda: None
        self.assertEqual(comparator.get('method1'), comparator._methods['method1'])

        # non-existing function
        with self.assertRaises(sppasValueError):
            comparator.get('method2')

    def test_match_invalid_functions(self):
        """Test sppasBaseComparator match with invalid functions."""
        # not a list nor a tuple
        with self.assertRaises(sppasTypeError):
            sppasBaseComparator.match("abc", "exact")

        # not enough values in the tuple
        with self.assertRaises(sppasTypeError):
            sppasBaseComparator.match("abc", [("exact", "abc")])

    def test_match_invalid_logic_bool(self):
        """Test sppasBaseComparator match with an invalid logic_bool."""
        for logic_bool in ("AND", "xor", "", None):
            with self.assertRaises(sppasValueError):
                sppasBaseComparator.match("abc", [], logic_bool)

    def test_match(self):
        """Test the result of sppasBaseComparator match."""
        sc = sppasStringComparator()
        true_function = (sc.exact, "abc", False)
        false_function = (sc.exact, "xyz", False)

        # one function
        self.assertTrue(sppasBaseComparator.match("abc", [true_function]))
        self.assertFalse(sppasBaseComparator.match("abc", [false_function]))

        # logical not
        self.assertFalse(sppasBaseComparator.match("abc", [(sc.exact, "abc", True)]))
        self.assertTrue(sppasBaseComparator.match("abc", [(sc.exact, "xyz", True)]))

        # logical "and", which is the default
        self.assertTrue(sppasBaseComparator.match("abc", [true_function, true_function]))
        self.assertFalse(sppasBaseComparator.match("abc", [true_function, false_function]))
        self.assertFalse(sppasBaseComparator.match("abc", [true_function, false_function], "and"))

        # logical "or"
        self.assertTrue(sppasBaseComparator.match("abc", [true_function, false_function], "or"))
        self.assertFalse(sppasBaseComparator.match("abc", [false_function, false_function], "or"))

    def test_subclassing(self):
        """Test sppasBaseComparator subclass."""
        class SubComparator(sppasBaseComparator):
            pass
        sub_comparator = SubComparator()
        sub_comparator._methods['method1'] = lambda: None
        self.assertEqual(sub_comparator.get_function_names(), ['method1'])
        self.assertIsInstance(sub_comparator, sppasBaseComparator)
        self.assertIsInstance(sub_comparator, SubComparator)

# ---------------------------------------------------------------------------


class TestStringComparator(unittest.TestCase):

    def setUp(self):
        self.expected_methods = {
            'exact': sppasStringComparator.exact,
            'iexact': sppasStringComparator.iexact,
            'aexact': sppasStringComparator.aexact,
            'startswith': sppasStringComparator.startswith,
            'astartswith': sppasStringComparator.astartswith,
            'istartswith': sppasStringComparator.istartswith,
            'endswith': sppasStringComparator.endswith,
            'iendswith': sppasStringComparator.iendswith,
            'aendswith': sppasStringComparator.aendswith,
            'contains': sppasStringComparator.contains,
            'icontains': sppasStringComparator.icontains,
            'acontains': sppasStringComparator.acontains,
            'regexp': sppasStringComparator.regexp
        }

    def test_instantiation(self):
        """Test sppasStringComparator init."""
        sc = sppasStringComparator()
        self.assertIsInstance(sc, sppasStringComparator)
        self.assertIsInstance(sc, sppasBaseComparator)
        self.assertEqual(sc._methods, self.expected_methods)

    def test_check_string(self):
        """Test sppasStringComparator check_string."""
        sc = sppasStringComparator()
        with self.assertRaises(sppasTypeError):
            sc._check_string(None)
        with self.assertRaises(sppasTypeError):
            sc._check_string(123)
        with self.assertRaises(TypeError):
            sc._check_string(bytes('12'))
        self.assertIsNone(sc._check_string("toto"))

    def test_get(self):
        """Test sppasStringComparator inherited get."""
        sc = sppasStringComparator()
        with self.assertRaises(sppasValueError):
            sc.get('invalid_function')

    def test_get_function_names(self):
        """Test sppasStringComparator inherited get_function_names."""
        sc = sppasStringComparator()
        self.assertEqual(sorted(sc.get_function_names()), sorted(self.expected_methods.keys()))

    def test_exact(self):
        """Test sppasStringComparator exact."""
        sc = sppasStringComparator()

        # valid parameters
        result = sc.exact("abc", "abc")
        self.assertTrue(result)
        result = sc.exact("abc", "ABC")
        self.assertFalse(result)
        result = sc.exact("", "")
        self.assertTrue(result)

        # invalid parameters
        with self.assertRaises(sppasTypeError):
            sc.exact(123, "abc")
        with self.assertRaises(sppasTypeError):
            sc.exact("abc", 123)
        with self.assertRaises(sppasTypeError):
            sc.exact(None, "abc")

    def test_aexact(self):
        """Test sppasStringComparator aexact."""
        sc = sppasStringComparator()

        # valid parameters
        result = sc.aexact("abcé", "abce")
        self.assertTrue(result)
        result = sc.aexact("àéçè", "aece")
        self.assertTrue(result)
        result = sc.aexact("", "")
        self.assertTrue(result)

        # invalid parameters
        with self.assertRaises(sppasTypeError):
            sc.aexact(123, "abc")
        with self.assertRaises(sppasTypeError):
            sc.aexact("abc", 123)
        with self.assertRaises(sppasTypeError):
            sc.aexact(None, "abc")

    def test_diacritics_with_latin_letters(self):
        """Test the diacritics-insensitive methods with œ, æ, ø and ß."""
        self.assertTrue(sppasStringComparator.aexact("Cœur", "coeur"))
        self.assertTrue(sppasStringComparator.acontains("Straße", "ss"))
        self.assertTrue(sppasStringComparator.astartswith("Ærø", "aer"))
        self.assertTrue(sppasStringComparator.aendswith("Ærø", "ro"))

    def test_diacritics_with_other_scripts(self):
        """Test the diacritics-insensitive methods with non-latin scripts."""
        self.assertTrue(sppasStringComparator.aexact("日本語", "日本語"))
        self.assertFalse(sppasStringComparator.aexact("日本語", "中文"))
        self.assertFalse(sppasStringComparator.acontains("bonjour", "日本語"))
        self.assertFalse(sppasStringComparator.astartswith("bonjour", "日本語"))
        self.assertFalse(sppasStringComparator.aendswith("bonjour", "日本語"))

    def test_astartswith(self):
        """Test sppasStringComparator astartswith."""
        self.assertTrue(sppasStringComparator.astartswith("Éléphant", "ele"))
        self.assertFalse(sppasStringComparator.astartswith("Éléphant", "phant"))

    def test_aendswith(self):
        """Test sppasStringComparator aendswith."""
        self.assertTrue(sppasStringComparator.aendswith("Le Café", "cafe"))
        self.assertFalse(sppasStringComparator.aendswith("Le Café", "le"))

    def test_iexact(self):
        """Test sppasStringComparator iexact."""
        sc = sppasStringComparator()

        # valid parameters
        result = sc.iexact("abc", "abc")
        self.assertTrue(result)
        result = sc.iexact("abc", "ABC")
        self.assertTrue(result)
        result = sc.iexact("", "")
        self.assertTrue(result)

        # invalid parameters
        with self.assertRaises(sppasTypeError):
            sc.iexact(123, "abc")
        with self.assertRaises(sppasTypeError):
            sc.iexact("abc", 123)
        with self.assertRaises(sppasTypeError):
            sc.iexact(None, "abc")

    def test_startswith(self):
        """Test sppasStringComparator startswith."""
        s1 = "Hello World"

        # True conditions
        s2 = "Hello"
        result = sppasStringComparator.startswith(s1, s2)
        self.assertTrue(result)

        s2 = ""
        result = sppasStringComparator.startswith(s1, s2)
        self.assertTrue(result)

        s2 = "Hello World"
        result = sppasStringComparator.startswith(s1, s2)
        self.assertTrue(result)

        # False conditions
        s2 = "World"
        result = sppasStringComparator.startswith(s1, s2)
        self.assertFalse(result)

        s2 = "HELLO World"
        result = sppasStringComparator.startswith(s1, s2)
        self.assertFalse(result)

        # Invalid parameters
        s1 = 123
        s2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.startswith(s1, s2)
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.startswith(s2, s1)
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.startswith(b"hello", b"hello")

    def test_istartswith(self):
        """Test sppasStringComparator istartswith."""
        s1 = "Hello World"

        # True conditions
        s2 = "Hello"
        result = sppasStringComparator.istartswith(s1, s2)
        self.assertTrue(result)

        s2 = ""
        result = sppasStringComparator.istartswith(s1, s2)
        self.assertTrue(result)

        s2 = "Hello World"
        result = sppasStringComparator.istartswith(s1, s2)
        self.assertTrue(result)

        s2 = "HELLO World"
        result = sppasStringComparator.istartswith(s1, s2)
        self.assertTrue(result)

        # False conditions
        s2 = "World"
        result = sppasStringComparator.istartswith(s1, s2)
        self.assertFalse(result)

        # Invalid parameters
        s1 = 123
        s2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.istartswith(s1, s2)
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.istartswith(s2, s1)
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.istartswith(b"hello", b"hello")

    def test_endswith(self):
        """Test sppasStringComparator endswith."""
        s1 = "Hello World"

        # True conditions
        s2 = "World"
        result = sppasStringComparator.endswith(s1, s2)
        self.assertTrue(result)

        s2 = ""
        result = sppasStringComparator.endswith(s1, s2)
        self.assertTrue(result)

        # False conditions
        s2 = "WORLD"
        result = sppasStringComparator.endswith(s1, s2)
        self.assertFalse(result)

        s2 = "Foo"
        result = sppasStringComparator.endswith(s1, s2)
        self.assertFalse(result)

        # Invalid parameters
        s1 = 123
        s2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.endswith(s1, s2)
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.endswith(s2, s1)

    def test_iendswith(self):
        """Test sppasStringComparator iendswith."""
        s1 = "Hello World"

        # True conditions
        s2 = "World"
        result = sppasStringComparator.iendswith(s1, s2)
        self.assertTrue(result)

        s2 = ""
        result = sppasStringComparator.iendswith(s1, s2)
        self.assertTrue(result)

        s2 = "WORLD"
        result = sppasStringComparator.iendswith(s1, s2)
        self.assertTrue(result)

        # False conditions
        s2 = "Foo"
        result = sppasStringComparator.iendswith(s1, s2)
        self.assertFalse(result)

        # Invalid parameters
        s1 = 123
        s2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.iendswith(s1, s2)
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.iendswith(s2, s1)

    def test_contains(self):
        """Test sppasStringComparator contains."""
        s1 = ""
        s2 = ""
        result = sppasStringComparator.contains(s1, s2)
        self.assertTrue(result)

        s1 = "Hello World"

        # True conditions
        s2 = "World"
        result = sppasStringComparator.contains(s1, s2)
        self.assertTrue(result)

        s2 = ""
        result = sppasStringComparator.contains(s1, s2)
        self.assertTrue(result)

        # False conditions
        s2 = "Foo"
        result = sppasStringComparator.contains(s1, s2)
        self.assertFalse(result)

        s2 = "HELLO"
        result = sppasStringComparator.contains(s1, s2)
        self.assertFalse(result)

        # Invalid parameters
        s1 = 123
        s2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.contains(s1, s2)
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.contains(s2, s1)

    def test_acontains(self):
        """Test sppasStringComparator acontains."""
        s1 = ""
        s2 = ""
        result = sppasStringComparator.acontains(s1, s2)
        self.assertTrue(result)

        s1 = "héllô Wörld"

        # True conditions
        s2 = "World"
        result = sppasStringComparator.acontains(s1, s2)
        self.assertTrue(result)

        s2 = ""
        result = sppasStringComparator.acontains(s1, s2)
        self.assertTrue(result)

        # False conditions
        s2 = "Foo"
        result = sppasStringComparator.acontains(s1, s2)
        self.assertFalse(result)

        s2 = "nöt_fôünd"
        result = sppasStringComparator.acontains(s1, s2)
        self.assertFalse(result)

        # Invalid parameters
        s1 = 123
        s2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.acontains(s1, s2)
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.acontains(s2, s1)

    def test_icontains(self):
        """Test sppasStringComparator icontains."""
        s1 = "Hello World"

        # True conditions
        s2 = "World"
        result = sppasStringComparator.icontains(s1, s2)
        self.assertTrue(result)

        s2 = ""
        result = sppasStringComparator.icontains(s1, s2)
        self.assertTrue(result)

        s2 = "HELLO"
        result = sppasStringComparator.icontains(s1, s2)
        self.assertTrue(result)

        # False conditions
        s2 = "Foo"
        result = sppasStringComparator.icontains(s1, s2)
        self.assertFalse(result)

        # Invalid parameters
        s1 = 123
        s2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.icontains(s1, s2)
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.icontains(s2, s1)

    def test_regexp(self):
        """Test sppasStringComparator regexp."""
        sc = sppasStringComparator()
        s = "Hello World"

        # True conditions
        pattern = "Hello"
        result = sc.regexp(s, pattern)
        self.assertTrue(result)

        pattern = "^H"
        result = sc.regexp(s, pattern)
        self.assertTrue(result)

        # The pattern is not at the beginning of the string
        self.assertTrue(sc.regexp(s, "World"))
        self.assertTrue(sc.regexp("hello123", r"\d+"))

        # False conditions
        self.assertFalse(sc.regexp(s, "^World"))

        pattern = "[0-9]"
        result = sc.regexp(s, pattern)
        self.assertFalse(result)

        # Invalid parameters
        s1 = 123
        s2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.regexp(s1, s2)
        with self.assertRaises(sppasTypeError):
            sppasStringComparator.regexp(s2, s1)
        with self.assertRaises(sppasValueError):
            sppasStringComparator.regexp(s, "(")

# ---------------------------------------------------------------------------


class TestDatetimeComparator(unittest.TestCase):

    def setUp(self):
        self.expected_methods = {
            'equal': sppasDatetimeComparator.equal,
            'gt': sppasDatetimeComparator.gt,
            'ge': sppasDatetimeComparator.ge,
            'le': sppasDatetimeComparator.le,
            'lt': sppasDatetimeComparator.lt,
            'before': sppasDatetimeComparator.le,
            'after': sppasDatetimeComparator.ge
        }

    def test_instantiation(self):
        """Test sppasDatetimeComparator init."""

        sc = sppasDatetimeComparator()
        self.assertIsInstance(sc, sppasDatetimeComparator)
        self.assertIsInstance(sc, sppasBaseComparator)
        self.assertEqual(sc._methods, self.expected_methods)

    def test_check_date(self):
        """Test DateComparator check_date."""
        sc = sppasDatetimeComparator()
        with self.assertRaises(sppasTypeError):
            sc._check_date(None)
        with self.assertRaises(sppasTypeError):
            sc._check_date(123)
        with self.assertRaises(TypeError):
            sc._check_date(bytes('12'))
        self.assertIsNone(sc._check_date(datetime.date(1997, 8, 29)))

    def test_equal(self):
        """Test sppasDatetimeComparator equal."""
        tc = sppasDatetimeComparator()

        # With datetime.date
        d1 = datetime.date(2021, 10, 15)
        d2 = datetime.date(2021, 10, 15)
        result = tc.equal(d1, d2)
        self.assertTrue(result)

        d2 = datetime.date(2022, 10, 15)
        result = tc.equal(d1, d2)
        self.assertFalse(result)

        # With datetime.datetime
        d1 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        d2 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        result = tc.equal(d1, d2)
        self.assertTrue(result)

        d2 = datetime.datetime(2022, 10, 15, hour=5, minute=5, second=5)
        result = tc.equal(d1, d2)
        self.assertFalse(result)

        # Invalid parameters
        d1 = datetime.date(2021, 10, 15)
        d2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.equal(d1, d2)
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.equal(d2, d1)
        d2 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.equal(d1, d2)

    def test_timezones(self):
        """Test sppasDatetimeComparator with and without timezone."""
        d1 = datetime.datetime(2021, 10, 15)
        d2 = datetime.datetime(2021, 10, 15, tzinfo=datetime.timezone.utc)
        d3 = datetime.datetime(2021, 10, 16, tzinfo=datetime.timezone.utc)
        for name in ("lt", "le", "gt", "ge", "before", "after"):
            compare = sppasDatetimeComparator().get(name)
            with self.assertRaises(sppasTypeError):
                compare(d1, d2)
            with self.assertRaises(sppasTypeError):
                compare(d2, d1)

        # Both have a timezone
        self.assertTrue(sppasDatetimeComparator.lt(d2, d3))
        self.assertTrue(sppasDatetimeComparator.le(d2, d3))
        self.assertFalse(sppasDatetimeComparator.gt(d2, d3))
        self.assertFalse(sppasDatetimeComparator.ge(d2, d3))

    def test_lt(self):
        """Test sppasDatetimeComparator lt."""
        tc = sppasDatetimeComparator()

        # With datetime.date
        d1 = datetime.date(2021, 10, 14)
        d2 = datetime.date(2021, 10, 15)
        result = tc.lt(d1, d2)
        self.assertTrue(result)

        result = tc.lt(d2, d1)
        self.assertFalse(result)

        # With datetime.datetime
        d1 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        d2 = datetime.datetime(2021, 10, 15, hour=5, minute=15, second=15)
        result = tc.lt(d1, d2)
        self.assertTrue(result)

        result = tc.lt(d2, d1)
        self.assertFalse(result)

        # Invalid parameters
        d1 = datetime.date(2021, 10, 15)
        d2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.lt(d1, d2)
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.lt(d2, d1)
        d2 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.lt(d1, d2)

    # -----------------------------------------------------------------------

    def test_gt(self):
        """Test sppasDatetimeComparator gt."""
        tc = sppasDatetimeComparator()

        # With datetime.date
        d1 = datetime.date(2021, 10, 14)
        d2 = datetime.date(2021, 10, 15)
        result = tc.gt(d2, d1)
        self.assertTrue(result)

        result = tc.gt(d1, d2)
        self.assertFalse(result)

        # With datetime.datetime
        d1 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        d2 = datetime.datetime(2021, 10, 15, hour=5, minute=15, second=15)
        result = tc.gt(d2, d1)
        self.assertTrue(result)

        result = tc.gt(d1, d2)
        self.assertFalse(result)

        # Invalid parameters
        d1 = datetime.date(2021, 10, 15)
        d2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.gt(d1, d2)
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.gt(d2, d1)
        d2 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.gt(d1, d2)

    # -----------------------------------------------------------------------

    def test_le_before(self):
        """Test sppasDatetimeComparator le and before."""
        tc = sppasDatetimeComparator()

        # With datetime.date
        d1 = datetime.date(2021, 10, 14)
        d2 = datetime.date(2021, 10, 15)
        result = tc.le(d1, d2)
        self.assertTrue(result)
        result = tc._methods['before'](d1, d2)
        self.assertTrue(result)

        result = tc.le(d2, d1)
        self.assertFalse(result)

        d1 = datetime.date(2021, 10, 15)
        d2 = datetime.date(2021, 10, 15)
        result = tc.le(d2, d1)
        self.assertTrue(result)

        # With datetime.datetime
        d1 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        d2 = datetime.datetime(2021, 10, 15, hour=5, minute=15, second=15)
        result = tc.le(d1, d2)
        self.assertTrue(result)

        result = tc.le(d2, d1)
        self.assertFalse(result)

        # Invalid parameters
        d1 = datetime.date(2021, 10, 15)
        d2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.le(d1, d2)
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.le(d2, d1)
        d2 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.le(d1, d2)

    # -----------------------------------------------------------------------

    def test_ge_after(self):
        """Test sppasDatetimeComparator ge and after."""
        tc = sppasDatetimeComparator()

        # With datetime.date
        d1 = datetime.date(2021, 10, 14)
        d2 = datetime.date(2021, 10, 15)
        result = tc.ge(d2, d1)
        self.assertTrue(result)
        result = tc._methods["after"](d2, d1)
        self.assertTrue(result)

        result = tc.ge(d1, d2)
        self.assertFalse(result)

        d1 = datetime.date(2021, 10, 15)
        d2 = datetime.date(2021, 10, 15)
        result = tc.ge(d2, d1)
        self.assertTrue(result)

        # With datetime.datetime
        d1 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        d2 = datetime.datetime(2021, 10, 15, hour=5, minute=15, second=15)
        result = tc.ge(d2, d1)
        self.assertTrue(result)

        result = tc.ge(d1, d2)
        self.assertFalse(result)

        # Invalid parameters
        d1 = datetime.date(2021, 10, 15)
        d2 = "Hello"
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.ge(d1, d2)
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.ge(d2, d1)
        d2 = datetime.datetime(2021, 10, 15, hour=5, minute=5, second=5)
        with self.assertRaises(sppasTypeError):
            sppasDatetimeComparator.ge(d1, d2)

# ---------------------------------------------------------------------------


class TestNumericComparator(unittest.TestCase):

    def setUp(self):
        self.expected_methods = {
            'equal': sppasNumericComparator.equal,
            'gt': sppasNumericComparator.gt,
            'ge': sppasNumericComparator.ge,
            'le': sppasNumericComparator.le,
            'lt': sppasNumericComparator.lt
        }

    def test_instantiation(self):
        """Test sppasDatetimeComparator init."""
        sc = sppasNumericComparator()
        self.assertIsInstance(sc, sppasNumericComparator)
        self.assertIsInstance(sc, sppasBaseComparator)
        self.assertEqual(sc._methods, self.expected_methods)

    def test_equal(self):
        """Test sppasNumericComparator equal."""
        tc = sppasNumericComparator()

        # With int
        d1 = 15
        result = tc.equal(d1, 15)
        self.assertTrue(result)

        result = tc.equal(d1, 22)
        self.assertFalse(result)

        # With float
        d1 = 2.0
        result = tc.equal(d1, 2.0)
        self.assertTrue(result)

        result = tc.equal(d1, 1.9999999)
        self.assertFalse(result)

        # Invalid parameters
        with self.assertRaises(sppasTypeError):
            sppasNumericComparator.equal(1, 1.0)
        with self.assertRaises(sppasTypeError):
            sppasNumericComparator.equal(1, "1")

    def test_lt(self):
        """Test sppasNumericComparator lt."""
        tc = sppasNumericComparator()

        # With int
        d1 = 15
        result = tc.lt(d1, 30)
        self.assertTrue(result)

        result = tc.lt(30, d1)
        self.assertFalse(result)

        # With float
        d1 = 15.0
        result = tc.lt(d1, 30.0)
        self.assertTrue(result)

        result = tc.lt(30.0, d1)
        self.assertFalse(result)

        # Invalid parameters
        with self.assertRaises(sppasTypeError):
            sppasNumericComparator.lt(15, 15.0)
        with self.assertRaises(sppasTypeError):
            sppasNumericComparator.lt(15, "15")

    # -----------------------------------------------------------------------

    def test_gt(self):
        """Test sppasNumericComparator gt."""
        tc = sppasNumericComparator()

        # With int
        d1 = 15
        result = tc.gt(d1, 10)
        self.assertTrue(result)

        result = tc.gt(10, d1)
        self.assertFalse(result)

        # With float
        d1 = 15.
        result = tc.gt(d1, 10.)
        self.assertTrue(result)

        result = tc.gt(10., d1)
        self.assertFalse(result)

        # Invalid parameters
        with self.assertRaises(sppasTypeError):
            sppasNumericComparator.gt(15, 15.)
        with self.assertRaises(sppasTypeError):
            sppasNumericComparator.gt(15, "15")

    # -----------------------------------------------------------------------

    def test_le(self):
        """Test sppasNumericComparator le."""
        tc = sppasNumericComparator()

        # With int
        d1 = 15
        result = tc.le(d1, 15)
        self.assertTrue(result)
        result = tc.le(d1, 20)
        self.assertTrue(result)

        result = tc.le(20, d1)
        self.assertFalse(result)

        # With float
        d1 = 15.
        result = tc.le(d1, 15.)
        self.assertTrue(result)
        result = tc.le(d1, 20.)
        self.assertTrue(result)

        result = tc.le(20., d1)
        self.assertFalse(result)

        # Invalid parameters
        with self.assertRaises(sppasTypeError):
            sppasNumericComparator.le(15, 15.0)
        with self.assertRaises(sppasTypeError):
            sppasNumericComparator.le(15, "15")

    # -----------------------------------------------------------------------

    def test_ge_after(self):
        """Test sppasDatetimeComparator ge and after."""
        tc = sppasNumericComparator()

        # With int
        d1 = 15
        result = tc.ge(15, 15)
        self.assertTrue(result)
        result = tc.ge(15, 10)
        self.assertTrue(result)

        result = tc.ge(10, d1)
        self.assertFalse(result)

        # With float
        d1 = 15.
        result = tc.ge(15., 15.)
        self.assertTrue(result)
        result = tc.ge(15., 10.)
        self.assertTrue(result)

        result = tc.ge(10., d1)
        self.assertFalse(result)

        # Invalid parameters
        with self.assertRaises(sppasTypeError):
            sppasNumericComparator.ge(15, 15.0)
        with self.assertRaises(sppasTypeError):
            sppasNumericComparator.ge(15, "15")
