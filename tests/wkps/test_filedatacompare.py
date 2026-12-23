# -*- coding: UTF-8 -*-
"""
:filename: tests.wkps.test_filedatacompare.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the comparators of files and references.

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
import os
from random import randint

from sppas.core.coreutils import sppasTypeError, sppasValueError
from sppas.core.coreutils import u
from sppas.src.wkps import FileName, FileRoot, FilePath, sppasCatReference, sppasRefAttribute
from sppas.src.wkps.filedatacompare import sppasFileBaseCompare
from sppas.src.wkps.filedatacompare import sppasFileNameCompare
from sppas.src.wkps.filedatacompare import sppasFileExtCompare
from sppas.src.wkps.filedatacompare import sppasFileRefCompare
from sppas.src.wkps.filedatacompare import sppasFileStateCompare
from sppas.src.wkps.filedatacompare import sppasRefAttributeCompare
from sppas.src.wkps.filebase import States


class TestFileDataCompare(unittest.TestCase):

    def setUp(self):
        # for FileNameCompare
        self.cmpFileName = sppasFileNameCompare()
        self.filename = u('test_filedatacompare')

        # for FileNameExtensionCompare
        self.cmpFileNameExtension = sppasFileExtCompare()
        self.extenstion = u(os.path.splitext(__file__)[1].upper())

        # for FilePathCompare
        self.cmpPath = sppasFileBaseCompare()

        # for FileRootComapre
        self.cmpRoot = sppasFileBaseCompare()

    def test_exact_fn(self):
        d = __file__
        fp = FileName(d)
        # fp exactly equals d
        self.assertTrue(fp.match([(self.cmpFileName.exact, self.filename, False)]))

    def test_iexact_fn(self):
        d = __file__
        fp = FileName(d)
        # fp matches with upper case d
        self.assertFalse(fp.match([(self.cmpFileName.iexact, self.filename.upper(), True)]))

    def test_startswith_fn(self):
        d = __file__
        fp = FileName(d)
        # fp begins with d's first character
        self.assertTrue(fp.match([(self.cmpFileName.startswith, self.filename[0], False)]))

    def test_istartswith_fn(self):
        d = __file__
        fp = FileName(d)
        # fp starts with d's first character in any case
        self.assertTrue(fp.match([(self.cmpFileName.istartswith, self.filename[0].upper(), False)]))

    def test_endswith_fn(self):
        d = __file__
        fp = FileName(d)
        # fp finishes with d's last character
        self.assertFalse(fp.match([(self.cmpFileName.endswith, self.filename[-1], True)]))

    def test_iendswith_fn(self):
        d = __file__
        fp = FileName(d)
        # fp finishes with d's last character in any case
        self.assertFalse(fp.match([(self.cmpFileName.iendswith, self.filename[-1].upper(), True)]))

    def test_contains_fn(self):
        d = __file__
        fp = FileName(d)
        # fp contains any d's character
        self.assertTrue(fp.match([(self.cmpFileName.contains, self.filename[randint(0, len(self.filename) - 1)], False)]))

    def test_regexp_fn(self):
        d = __file__
        fp = FileName(d)
        # fp looks like the regex
        self.assertFalse(fp.match([(self.cmpFileName.regexp, "^[a-z]", True)]))

    def test_exact_fe(self):
        d = __file__
        fp = FileName(d)
        # fp exactly equals d
        self.assertTrue(fp.match([(self.cmpFileNameExtension.exact, self.extenstion, False)]))

    def test_iexact_fe(self):
        d = __file__
        fp = FileName(d)
        # fp matches with upper case d
        self.assertFalse(fp.match([(self.cmpFileNameExtension.iexact, self.extenstion.lower(), True)]))

    def test_startswith_fe(self):
        d = __file__
        fp = FileName(d)
        # fp begins with d's first character
        self.assertTrue(fp.match([(self.cmpFileNameExtension.startswith, self.extenstion[0], False)]))

    def test_istartswith_fe(self):
        d = __file__
        fp = FileName(d)
        # fp starts with d's first character in any case
        self.assertTrue(fp.match([(self.cmpFileNameExtension.istartswith, self.extenstion[0].lower(), False)]))

    def test_endswith_fe(self):
        d = __file__
        fp = FileName(d)
        # fp finishes with d's last character
        self.assertFalse(fp.match([(self.cmpFileNameExtension.endswith, self.extenstion[-1], True)]))

    def test_iendswith_fe(self):
        d = __file__
        fp = FileName(d)
        # fp finishes with d's last character in any case
        self.assertFalse(fp.match([(self.cmpFileNameExtension.iendswith, self.extenstion[-1].lower(), True)]))

    def test_contains_fe(self):
        d = __file__
        fp = FileName(d)
        # fp contains any d's character
        self.assertTrue(fp.match([(self.cmpFileNameExtension.contains, self.extenstion[randint(0, len(self.extenstion) - 1)], False)]))

    def test_regexp_fe(self):
        d = __file__
        fp = FileName(d)
        # fp looks like the regex
        self.assertFalse(fp.match([(self.cmpFileNameExtension.regexp, "^\.", True)]))

    def test_match_fp(self):
        d = u(os.path.dirname(__file__))
        fp = FilePath(d)

        # fp.id is matching dirname
        self.assertTrue(fp.match([(self.cmpPath.exact, d, False)]))

        # fp.id is not matching dirname
        self.assertFalse(fp.match([(self.cmpPath.exact, d, True)]))

        # fp.id is matching dirname and path is checked
        self.assertTrue(fp.match(
            [(self.cmpPath.exact, d, False),
             (self.cmpPath.check, False, False)]))

        # fp is checked
        self.assertFalse(fp.match([(self.cmpPath.check, True, False)]))

        # fp.id ends with 'wkps' (the name of the package)!
        self.assertTrue(fp.match([(self.cmpPath.endswith, u("wkps"), False)]))

    def test_exact_fr(self):
        d = u(os.path.splitext(__file__)[0])
        fp = FileRoot(d)
        # fp exactly equals d
        self.assertTrue(fp.match([(self.cmpRoot.exact, d, False)]))

    def test_iexact_fr(self):
        d = u(os.path.splitext(__file__)[0])
        fp = FileRoot(d)
        # fp matches with upper case d
        self.assertFalse(fp.match([(self.cmpRoot.iexact, d.upper(), True)]))

    def test_startswith_fr(self):
        d = u(os.path.splitext(__file__)[0])
        fp = FileRoot(d)
        # fp begins with d's first character
        self.assertTrue(fp.match([(self.cmpRoot.startswith, d[0], False)]))

    def test_istartswith_fr(self):
        d = u(os.path.splitext(__file__)[0])
        fp = FileRoot(d)
        # fp starts with d's first character in any case
        self.assertTrue(fp.match([(self.cmpRoot.istartswith, d[0].upper(), False)]))

    def test_endswith_fr(self):
        d = u(os.path.splitext(__file__)[0])
        fp = FileRoot(d)
        # fp finishes with d's last character
        self.assertFalse(fp.match([(self.cmpRoot.endswith, d[-1], True)]))

    def test_iendswith_fr(self):
        d = u(os.path.splitext(__file__)[0])
        fp = FileRoot(d)
        # fp finishes with d's last character in any case
        self.assertFalse(fp.match([(self.cmpRoot.iendswith, d[-1].upper(), True)]))

    def test_contains_fr(self):
        d = u(os.path.splitext(__file__)[0])
        fp = FileRoot(d)
        # fp contains any d's character
        self.assertTrue(fp.match([(self.cmpRoot.contains, d[randint(0, len(d) - 1)], False)]))

    def test_regexp_fr(self):
        d = u(os.path.splitext(__file__)[0])
        fp = FileRoot(d)
        # fp looks like the regex
        self.assertFalse(fp.match([(self.cmpRoot.regexp, "[^a-z]", True)]))

    def test_check_fr(self):
        d = u(os.path.splitext(__file__)[0])
        fp = FileRoot(d)
        # fp isn't checked
        self.assertTrue(fp.match([(self.cmpRoot.check, False, False)]))


class TestFileDataReferencesCompare(unittest.TestCase):

    def setUp(self):
        self.micros = sppasCatReference('microphone')
        self.micros.append(sppasRefAttribute('mic1', 'Bird UM1', None, '最初のインタビューで使えていましたマイク'))
        self.micros.add('mic2', 'AKG D5')
        self.id_cmp = sppasFileRefCompare()

    def test_exact_id(self):
        self.assertTrue(self.micros.match([(self.id_cmp.exact, u('microphone'), False)]))

    def test_iexact_id(self):
        name = u('microphone')
        self.assertFalse(self.micros.match([(self.id_cmp.iexact, name.upper(), True)]))

    def test_startswith_id(self):
        name = u('microphone')
        self.assertTrue(self.micros.match([(self.id_cmp.startswith, name[0], False)]))

    def test_istartswith_id(self):
        name = u('microphone')
        self.assertFalse(self.micros.match([(self.id_cmp.istartswith, name[0].upper(), True)]))

    def test_endswith_id(self):
        name = u('microphone')
        self.assertTrue(self.micros.match([(self.id_cmp.endswith, name[-1], False)]))

    def test_iendswith_id(self):
        name = u('microphone')
        self.assertFalse(self.micros.match([(self.id_cmp.iendswith, name[-1].upper(), True)]))

    def test_contains_id(self):
        name = u('microphone')
        self.assertTrue(self.micros.match([(self.id_cmp.contains, name[randint(0, len(name) - 1)], False)]))

    def test_regexp_id(self):
        regexp = '[^*_ç]'
        self.assertTrue(self.micros.match([(self.id_cmp.regexp, regexp, False)]))

# ---------------------------------------------------------------------------


class TestCompareStrings(unittest.TestCase):
    """Test the comparisons with a string of each comparator."""

    # name of the function, a value which is matching "Abc-xyz", a value which is not
    FUNCTIONS = (
        ("exact", "Abc-xyz", "abc-xyz"),
        ("iexact", "ABC-XYZ", "abc"),
        ("startswith", "Abc", "abc"),
        ("istartswith", "aBC", "xyz"),
        ("endswith", "xyz", "XYZ"),
        ("iendswith", "XYZ", "abc"),
        ("contains", "c-x", "C-X"),
        ("icontains", "C-X", "c_x"),
        ("regexp", "c.x", "^xyz")
    )

    def __check(self, comparator, item):
        """Compare an item, whose content is "Abc-xyz", with each function."""
        for name, matching, different in self.FUNCTIONS:
            with self.subTest(comparator=comparator.__class__.__name__, name=name):
                function = comparator.get(name)
                self.assertTrue(function(item, matching))
                self.assertFalse(function(item, different))
                with self.assertRaises(TypeError):
                    function("Abc-xyz", matching)
                if name != "regexp":
                    with self.assertRaises(TypeError):
                        function(item, 3)

    # -----------------------------------------------------------------------

    def test_reference(self):
        self.__check(sppasFileRefCompare(), sppasCatReference("Abc-xyz"))

    # -----------------------------------------------------------------------

    def test_attribute(self):
        self.__check(sppasRefAttributeCompare(), sppasRefAttribute("name", "Abc-xyz"))

    # -----------------------------------------------------------------------

    def test_base(self):
        self.__check(sppasFileBaseCompare(), sppasCatReference("Abc-xyz"))

    # -----------------------------------------------------------------------

    def test_name_and_extension(self):
        """Compare the name and the extension of this file."""
        filename = FileName(__file__)
        for comparator, content in ((sppasFileNameCompare(), "test_filedatacompare"),
                                    (sppasFileExtCompare(), ".PY")):
            for name in comparator.get_function_names():
                with self.subTest(comparator=comparator.__class__.__name__, name=name):
                    function = comparator.get(name)
                    self.assertTrue(function(filename, content))
                    self.assertFalse(function(filename, "abc"))
                    with self.assertRaises(TypeError):
                        function(content, content)
                    if name != "regexp":
                        with self.assertRaises(TypeError):
                            function(filename, 3)
            self.assertTrue(comparator.icontains(filename, content.lower()))
            self.assertTrue(comparator.icontains(filename, content.upper()))

    # -----------------------------------------------------------------------

    def test_get_function_names(self):
        names = [function[0] for function in self.FUNCTIONS]
        self.assertEqual(names + ["state", "check", "lock"], sppasFileBaseCompare().get_function_names())
        self.assertEqual(names, sppasFileRefCompare().get_function_names())
        self.assertEqual(names + ["equal", "iequal", "fequal", "gt", "ge", "lt", "le"],
                         sppasRefAttributeCompare().get_function_names())
        self.assertEqual(["state"], sppasFileStateCompare().get_function_names())
        for comparator in (sppasFileBaseCompare(), sppasFileNameCompare(), sppasFileExtCompare(),
                           sppasFileRefCompare(), sppasRefAttributeCompare(), sppasFileStateCompare()):
            with self.assertRaises(ValueError):
                comparator.get("unknown")

# ---------------------------------------------------------------------------


class TestRegexp(unittest.TestCase):
    """Test the comparisons with a regular expression."""

    def test_regexp(self):
        """The pattern is searched anywhere, except if it is anchored."""
        filename = FileName(__file__)
        for comparator, data in ((sppasFileBaseCompare(), filename), (sppasFileNameCompare(), filename),
                                 (sppasFileRefCompare(), sppasCatReference("ref_data")),
                                 (sppasRefAttributeCompare(), sppasRefAttribute("name", "my data"))):
            with self.subTest(comparator=comparator.__class__.__name__):
                self.assertTrue(comparator.regexp(data, "dat[a-z]"))
                self.assertFalse(comparator.regexp(data, "^dat[a-z]"))
                self.assertFalse(comparator.regexp(data, "dat[0-9]"))

        comparator = sppasFileExtCompare()
        self.assertTrue(comparator.regexp(filename, "(?i)py$"))
        self.assertFalse(comparator.regexp(filename, "(?i)^py"))

    # -----------------------------------------------------------------------

    def test_invalid_regexp(self):
        filename = FileName(__file__)
        for comparator, data in ((sppasFileBaseCompare(), filename), (sppasFileNameCompare(), filename),
                                 (sppasFileExtCompare(), filename), (sppasFileRefCompare(), sppasCatReference("ref")),
                                 (sppasRefAttributeCompare(), sppasRefAttribute("name", "Toto"))):
            self.assertIsInstance(comparator.regexp(data, ".*"), bool)
            with self.assertRaises(sppasValueError):
                comparator.regexp(data, "(")

# ---------------------------------------------------------------------------


class TestRefAttributeCompare(unittest.TestCase):
    """Test the comparisons of an attribute with a number."""

    def setUp(self):
        self.cmp = sppasRefAttributeCompare()
        self.age = sppasRefAttribute("age", "20", "int")

    # -----------------------------------------------------------------------

    def test_numbers(self):
        """Compare the attribute with a lower, an equal and a greater number."""
        expected = {
            "equal": (False, True, False),
            "iequal": (False, True, False),
            "gt": (True, False, False),
            "ge": (True, True, False),
            "lt": (False, False, True),
            "le": (False, True, True)
        }
        for name in expected:
            with self.subTest(name=name):
                function = self.cmp.get(name)
                self.assertEqual(expected[name], tuple(function(self.age, x) for x in (19, 20, 21)))
                with self.assertRaises(TypeError):
                    function(20, 20)
                with self.assertRaises(TypeError):
                    function(self.age, "20")

    # -----------------------------------------------------------------------

    def test_float(self):
        size = sppasRefAttribute("size", "1.8", "float")
        self.assertTrue(self.cmp.fequals(size, 1.75, precision=0.1))
        self.assertFalse(self.cmp.fequals(size, 1.6, precision=0.1))
        self.assertTrue(self.cmp.fequals(size, 1.8))
        self.assertFalse(self.cmp.fequals(size, 1.81))
        self.assertTrue(self.cmp.equals(size, 1.8))
        with self.assertRaises(TypeError):
            self.cmp.iequals(size, 1.8)
        with self.assertRaises(TypeError):
            self.cmp.fequals(size, 2)
        with self.assertRaises(TypeError):
            self.cmp.fequals(1.8, 1.8)

# ---------------------------------------------------------------------------


class TestStateCompare(unittest.TestCase):
    """Test the comparisons of a state."""

    def setUp(self):
        self.cmp = sppasFileBaseCompare()
        self.ref = sppasCatReference("ref")

    # -----------------------------------------------------------------------

    def test_state(self):
        for comparator in (self.cmp, sppasFileStateCompare()):
            self.ref.set_state(States().UNUSED)
            self.assertTrue(comparator.state(self.ref, States().UNUSED))
            self.assertFalse(comparator.state(self.ref, States().CHECKED))
            self.ref.set_state(States().CHECKED)
            self.assertTrue(comparator.state(self.ref, States().CHECKED))
            with self.assertRaises(TypeError):
                comparator.state("ref", States().CHECKED)
            with self.assertRaises(TypeError):
                comparator.state(self.ref, "CHECKED")

    # -----------------------------------------------------------------------

    def test_check(self):
        self.assertTrue(self.cmp.check(self.ref, False))
        self.assertFalse(self.cmp.check(self.ref, True))
        self.ref.set_state(States().CHECKED)
        self.assertTrue(self.cmp.check(self.ref, True))
        with self.assertRaises(TypeError):
            self.cmp.check("ref", True)

    # -----------------------------------------------------------------------

    def test_lock(self):
        filename = FileName(__file__)
        self.assertTrue(self.cmp.lock(filename, False))
        filename.set_state(States().LOCKED)
        self.assertTrue(self.cmp.lock(filename, True))
        self.assertFalse(self.cmp.lock(filename, False))
        with self.assertRaises(TypeError):
            self.cmp.lock("ref", True)

# ---------------------------------------------------------------------------


class TestWrongTypes(unittest.TestCase):
    """Any function refuses what it can't compare, and says what is expected."""

    # comparator, item it compares, name of the type of this item
    COMPARATORS = (
        (sppasFileBaseCompare(), FileName(__file__), "FileBase"),
        (sppasFileStateCompare(), FileName(__file__), "FileBase"),
        (sppasFileNameCompare(), FileName(__file__), "FileName"),
        (sppasFileExtCompare(), FileName(__file__), "FileName"),
        (sppasFileRefCompare(), sppasCatReference("spk1"), "Reference"),
        (sppasRefAttributeCompare(), sppasRefAttribute("age"), "sppasRefAttribute")
    )

    STRINGS = ("exact", "iexact", "startswith", "istartswith", "endswith", "iendswith", "contains", "icontains")
    # name of the function, name of the expected type of the value
    VALUES = dict([(name, "<class 'str'>") for name in STRINGS] +
                  [("state", "States"), ("iequal", "int"), ("fequal", "float")] +
                  [(name, "int, float") for name in ("equal", "gt", "ge", "lt", "le")])

    # -----------------------------------------------------------------------

    def test_wrong_item(self):
        for comparator, item, expected in self.COMPARATORS:
            for name in comparator.get_function_names():
                with self.subTest(comparator=type(comparator).__name__, name=name):
                    with self.assertRaises(sppasTypeError) as e:
                        comparator.get(name)("wrong item", "value")
                    self.assertIn("wrong item", str(e.exception))
                    self.assertIn("'{:s}'".format(expected), str(e.exception))

    # -----------------------------------------------------------------------

    def test_wrong_value(self):
        for comparator, item, expected in self.COMPARATORS:
            for name in comparator.get_function_names():
                if name not in self.VALUES:
                    continue
                with self.subTest(comparator=type(comparator).__name__, name=name):
                    with self.assertRaises(sppasTypeError) as e:
                        comparator.get(name)(item, ["wrong value"])
                    self.assertIn("wrong value", str(e.exception))
                    self.assertIn("'{:s}'".format(self.VALUES[name]), str(e.exception))

    # -----------------------------------------------------------------------

    def test_function_names(self):
        for comparator in (sppasFileNameCompare(), sppasFileExtCompare(), sppasFileRefCompare()):
            self.assertEqual(sorted(self.STRINGS + ("regexp",)), sorted(comparator.get_function_names()))
