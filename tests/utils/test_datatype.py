# -*- coding:utf-8 -*-
"""
:filename: tests.utils.test_datatype.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests for datatype.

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
import copy
import time
import unittest
from unittest import mock

from sppas.src.utils.datatype import bidict
from sppas.src.utils.datatype import sppasTime
from sppas.src.utils.datatype import sppasType
from sppas.src.utils.utilsexc import UtilsDataTypeError

# ---------------------------------------------------------------------------


class TestBiDict(unittest.TestCase):
    """Test bidirectional dictionary. """
    def test_create(self):
        d = bidict()
        d = bidict({'a': 1})

    def test_setitem(self):
        """Test setitem in a bidict. """
        d = bidict()
        d['a'] = 1
        self.assertTrue('a' in d)
        self.assertTrue(1 in d)
        self.assertEqual(1, d['a'])
        self.assertEqual(1, d.get('a'))
        self.assertEqual('a', d[1])

        b = bidict({'a': 1})
        self.assertTrue('a' in b)
        self.assertTrue(1 in b)
        self.assertEqual(1, b['a'])
        self.assertEqual('a', b[1])

        with self.assertRaises(KeyError):
            b[2]

    def test_delitem(self):
        """Test delitem in a bidict. """
        d = bidict({'a': 1})
        d['a'] = 2
        self.assertTrue('a' in d)
        self.assertTrue(2 in d)
        self.assertFalse(1 in d)
        self.assertNotEqual(1, d['a'])
        self.assertEqual(2, d['a'])
        self.assertEqual('a', d[2])
        del d[2]
        self.assertFalse(2 in d)
        self.assertFalse('a' in d)

    # -----------------------------------------------------------------------

    def check(self, expected, d):
        """Check the pairs of a bidict: each value is the key of its key.

        :param expected: (dict) The pairs, in only one direction
        :param d: (bidict)

        """
        pairs = dict(expected)
        pairs.update({value: key for key, value in expected.items()})
        self.assertIsInstance(d, bidict)
        self.assertEqual(pairs, dict(d))

    # -----------------------------------------------------------------------

    def test_one_to_one(self):
        """Two keys can't have the same value: the last pair replaces the ones of its key and of its value."""
        d = bidict({"a": 1, "b": 2})
        d["b"] = 1
        self.check({"b": 1}, d)
        d["c"] = "b"
        self.check({"c": "b"}, d)
        self.check({"b": 1}, bidict({"a": 1, "b": 1}))
        self.check({"b": "c"}, bidict({"a": "b", "b": "c"}))
        self.check({"a": 1}, bidict(bidict({"a": 1})))
        self.check({"a": 1, "b": 2}, bidict([("a", 1)], b=2))

    # -----------------------------------------------------------------------

    def test_same_key_and_value(self):
        """A key can be its own value."""
        d = bidict()
        d["a"] = "a"
        self.check({"a": "a"}, d)
        d["a"] = "b"
        self.check({"a": "b"}, d)
        d = bidict({"a": "a"})
        del d["a"]
        self.assertEqual(0, len(d))

    # -----------------------------------------------------------------------

    def test_not_a_key(self):
        """A value which can't be a key is refused, and nothing changes."""
        d = bidict({"a": 1})
        with self.assertRaises(TypeError):
            d["a"] = [2]
        self.check({"a": 1}, d)
        with self.assertRaises(KeyError):
            del d["b"]

    # -----------------------------------------------------------------------

    def test_update(self):
        """The pairs are added in both directions."""
        d = bidict({"a": 1})
        d.update({"b": 2}, c=3)
        self.check({"a": 1, "b": 2, "c": 3}, d)
        d |= {"d": 1}
        self.check({"d": 1, "b": 2, "c": 3}, d)
        self.assertEqual(2, d.setdefault("b", 4))
        self.assertEqual(5, d.setdefault("e", 5))
        self.check({"d": 1, "b": 2, "c": 3, "e": 5}, d)

    # -----------------------------------------------------------------------

    def test_pop(self):
        """The pairs are removed in both directions."""
        d = bidict({"a": 1, "b": 2, "c": 3})
        self.assertEqual(1, d.pop("a"))
        self.assertEqual("b", d.pop(2))
        self.check({"c": 3}, d)
        self.assertIsNone(d.pop("a", None))
        with self.assertRaises(KeyError):
            d.pop("a")
        self.assertEqual({"c", 3}, set(d.popitem()))
        self.assertEqual(0, len(d))
        with self.assertRaises(KeyError):
            d.popitem()

    # -----------------------------------------------------------------------

    def test_copy(self):
        """A copy is a bidict which does not depend on the former one."""
        d = bidict({"a": 1})
        for copied in (d.copy(), copy.copy(d), copy.deepcopy(d)):
            self.check({"a": 1}, copied)
            copied["a"] = 2
            self.check({"a": 2}, copied)
            self.check({"a": 1}, d)

# ---------------------------------------------------------------------------


class TestTime(unittest.TestCase):
    """Test the representation of a date and time."""

    def test_given(self):
        """The members are the ones of the given string."""
        for gmt in ("+02:00", "-03:30"):
            t = sppasTime("2018-04-09T15:01:37" + gmt)
            self.assertEqual("2018-04-09T15:01:37" + gmt, t.now)
            self.assertEqual(["2018", "04", "09"], [t.year, t.month, t.day])
            self.assertEqual(["15", "01", "37", gmt], [t.hours, t.min, t.sec, t.gmt])

    # -----------------------------------------------------------------------

    def test_bad_format(self):
        """Any other format is refused."""
        for now in ("", "2018-04-09", "15:01:37", "2018-04-09T15:01:37", "2018-04T15:01:37+02:00",
                    "2018-04-09T15:01+02:00", "2018-04-09T15:01:37+0200", "2018-04-09T15:01:37+05:1800",
                    "2018-04-09 15:01:37+02:00", "aT-:", "2018-04-09T15:01:37+02:00\n", 2018):
            with self.assertRaises(UtilsDataTypeError, msg=now):
                sppasTime(now)

    # -----------------------------------------------------------------------

    def test_now(self):
        """The current time is with its difference to the GMT, in hours and minutes."""
        for west, gmt in ((0, "+00:00"), (-3600, "+01:00"), (18000, "-05:00"), (-19800, "+05:30"), (12600, "-03:30"),
                          (-20700, "+05:45")):
            with mock.patch.multiple(time, timezone=west, daylight=0):
                t = sppasTime()
            self.assertEqual(gmt, t.gmt)
            self.assertEqual(t.now, sppasTime(t.now).now)

# ---------------------------------------------------------------------------


class TestType(unittest.TestCase):
    """Test the types of data."""

    def test_is_bool(self):
        for entry in (True, False, "True", "False"):
            self.assertTrue(sppasType.is_bool(entry))
        for entry in (1, 0, None, "true", ""):
            self.assertFalse(sppasType.is_bool(entry))

    # -----------------------------------------------------------------------

    def test_is_number(self):
        for entry in (1, 1.5, "12", " -1.5e3 ", "½", "٣", 10**400):
            self.assertTrue(sppasType.is_number(entry))
        for entry in (None, "", "a", "1,5", "1/2", [1], {}):
            self.assertFalse(sppasType.is_number(entry))

    # -----------------------------------------------------------------------

    def test_is_dict(self):
        for entry in ({}, bidict(), collections.OrderedDict(), collections.defaultdict(list), collections.Counter(),
                      collections.ChainMap(), collections.UserDict()):
            self.assertTrue(sppasType.is_dict(entry), type(entry))
        for entry in (None, "a", [], (), set(), collections.deque(), collections.UserList()):
            self.assertFalse(sppasType.is_dict(entry), type(entry))
