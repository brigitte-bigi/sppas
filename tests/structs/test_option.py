# -*- coding: UTF-8 -*-
"""
:filename: tests.structs.test_option.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the options.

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

from sppas.src.structs.baseoption import sppasBaseOption, sppasOption
from sppas.src.structs.baseoption import strtobool

# ---------------------------------------------------------------------------


class TestOption(unittest.TestCase):

    def test_init_(self):
        sppasBaseOption("int", 3)
        sppasOption("three", "int", 3)

    def test_baseoption_get(self):
        o = sppasBaseOption("integer", "3")
        self.assertEqual(o.get_value(), 3)
        self.assertEqual(o.get_untypedvalue(), "3")
        self.assertEqual(o.get_type(), "int")
        self.assertEqual(o.get_name(), "")
        self.assertEqual(o.get_text(), "")
        self.assertEqual(o.get_description(), "")

        o = sppasBaseOption("toto", "3")
        self.assertEqual(o.get_value(), "3")
        self.assertEqual(o.get_untypedvalue(), "3")
        self.assertEqual(o.get_type(), "str")

    def test_option(self):
        o = sppasBaseOption("opt")
        self.assertEqual(o.get_value(), "")
        self.assertEqual(o.get_untypedvalue(), "")
        self.assertEqual(o.get_type(), "str")
        self.assertEqual(o.get_name(), "")
        self.assertEqual(o.get_text(), "")
        self.assertEqual(o.get_description(), "")

    def test_option_encoding(self):
        o = sppasBaseOption("str", "çéùàï")
        self.assertEqual(o.get_value(), u"çéùàï")
        self.assertEqual(o.get_untypedvalue(), "çéùàï")
        self.assertEqual(o.get_type(), "str")
        self.assertEqual(o.get_name(), "")
        self.assertEqual(o.get_text(), "")
        self.assertEqual(o.get_description(), "")

        o = sppasBaseOption("str", 3)
        self.assertEqual(o.get_value(), "3")

    # -----------------------------------------------------------------------

    def test_set_type(self):
        """The name of a type is normalized; an unknown one is a string."""
        for name, expected in (
                ("bool", "bool"), ("Boolean", "bool"), ("int", "int"), ("INTEGER", "int"), ("long", "int"),
                ("short", "int"), ("float", "float"), ("double", "float"), ("filename", "filename"),
                ("file_name", "filename"), ("filepath", "filepath")):
            o = sppasBaseOption("str")
            self.assertTrue(o.set_type(name))
            self.assertEqual(expected, o.get_type())
        for name in ("str", "string", "anything", "", None, 3):
            o = sppasBaseOption("int")
            self.assertFalse(o.set_type(name))
            self.assertEqual("str", o.get_type())

    # -----------------------------------------------------------------------

    def test_strtobool(self):
        for value in ("y", "yes", "t", "true", "on", "1", "True", "YES"):
            self.assertEqual(1, strtobool(value))
        for value in ("n", "no", "f", "false", "off", "0", "False", "NO"):
            self.assertEqual(0, strtobool(value))
        for value in ("", "foo", "2"):
            self.assertEqual(-1, strtobool(value))

    # -----------------------------------------------------------------------

    def test_bool(self):
        """All the ways to write a true value are the ones of strtobool()."""
        for value in (True, "True", "true", "TRUE", "yes", "y", "t", "on", "1", 1, " true "):
            self.assertIs(sppasBaseOption("bool", value).get_value(), True, value)
        for value in (False, "False", "no", "n", "f", "off", "0", 0, "", "foo", None):
            self.assertIs(sppasBaseOption("bool", value).get_value(), False, value)

    # -----------------------------------------------------------------------

    def test_numbers(self):
        self.assertEqual(3, sppasBaseOption("int", " 3 ").get_value())
        self.assertEqual(0.5, sppasBaseOption("float", "0.5").get_value())
        self.assertEqual(-1., sppasBaseOption("float", -1).get_value())
        for option_type in ("int", "float"):
            for value in ("", "foo"):
                with self.assertRaises(ValueError):
                    sppasBaseOption(option_type, value).get_value()

    # -----------------------------------------------------------------------

    def test_str(self):
        """The value of a string or of a file is a string."""
        for option_type in ("str", "filename", "filepath"):
            self.assertEqual("été", sppasBaseOption(option_type, "été").get_value())
            self.assertEqual("été", sppasBaseOption(option_type, "été".encode("utf-8")).get_value())
            self.assertEqual("0.5", sppasBaseOption(option_type, 0.5).get_value())

    # -----------------------------------------------------------------------

    def test_type_mappings(self):
        """Each type an option can have is converted, from a string, into the value of the option."""
        for option_type, value in (
                ("bool", "yes"), ("bool", "False"), ("int", "3"), ("float", "0.5"), ("str", "abc"),
                ("filename", "f.txt"), ("filepath", "folder")):
            o = sppasBaseOption(option_type, value)
            self.assertEqual(o.get_value(), o.type_mappings[o.get_type()](value))

    # -----------------------------------------------------------------------

    def test_set(self):
        """Everything is set from the other option, except the key."""
        other = sppasOption("other", "int", "3")
        other.set_name("name")
        other.set_text("text")
        other.set_description("description")

        o = sppasOption("key")
        self.assertEqual("str", o.get_type())
        self.assertEqual("", o.get_value())
        o.set(other)
        self.assertEqual("key", o.get_key())
        self.assertEqual("int", o.get_type())
        self.assertEqual("3", o.get_untypedvalue())
        self.assertEqual(3, o.get_value())
        self.assertEqual("name", o.get_name())
        self.assertEqual("text", o.get_text())
        self.assertEqual("description", o.get_description())

        o.set_value(5)
        self.assertEqual(5, o.get_value())
        self.assertEqual(3, other.get_value())
