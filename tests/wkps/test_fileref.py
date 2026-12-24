# -*- coding: UTF-8 -*-
"""
:filename: tests.wkps.test_fileref.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the references and their attributes.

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

from sppas.core.config import annots
from sppas.core.coreutils import sppasIndexError, sppasTypeError
from sppas.core.coreutils import u
from sppas.src.wkps.fileref import sppasCatReference, sppasRefAttribute
from sppas.src.wkps.filebase import States
from sppas.src.wkps.wkpexc import AttributeIdValueError, AttributeTypeValueError
from sppas.src.wkps.wkpexc import FileAddValueError, FileRemoveValueError

# ---------------------------------------------------------------------------


class TestAttribute(unittest.TestCase):

    def setUp(self):
        self.valint = sppasRefAttribute('age', '12', 'int', 'speaker\'s age')
        self.valfloat = sppasRefAttribute('freq', '0.002', 'float', 'word appearance frequency')
        self.valbool = sppasRefAttribute('adult', 'false', 'bool', 'speaker is minor')
        self.valstr = sppasRefAttribute('utf', 'Hi everyone !', None, u('первый токен'))

    # ---------------------------------------------------------------------------

    def test_int(self):
        self.assertTrue(isinstance(self.valint.get_typed_value(), int))
        self.assertEqual('12', self.valint.get_value())

    # ---------------------------------------------------------------------------

    def test_float(self):
        self.assertTrue(isinstance(self.valfloat.get_typed_value(), float))
        self.assertNotEqual(0.002, self.valfloat.get_value())

    # ---------------------------------------------------------------------------

    def test_bool(self):
        self.assertFalse(self.valbool.get_typed_value())

    # ---------------------------------------------------------------------------

    def test_str(self):
        self.assertEqual('Hi everyone !', self.valstr.get_typed_value())
        self.assertEqual('Hi everyone !', self.valstr.get_value())

    # ---------------------------------------------------------------------------

    def test_repr(self):
        self.assertEqual(u('age, 12, speaker\'s age'), str(self.valint))

    # ---------------------------------------------------------------------------

    def test_set_type_value(self):
        with self.assertRaises(sppasTypeError) as error:
            self.valbool.set_value_type('sppasRefAttribute')

        self.assertTrue(isinstance(error.exception, sppasTypeError))

    # ---------------------------------------------------------------------------

    def test_get_valuetype(self):
        self.assertEqual('str', self.valstr.get_value_type())

    # ---------------------------------------------------------------------------

    def test_dynamic_sets(self):
        att = sppasRefAttribute("age")

        with self.assertRaises(AttributeTypeValueError):
            att.set_value_type("int")

        att.set_value("12")
        self.assertEqual("12", att.get_typed_value())
        att.set_value_type("int")
        self.assertEqual('int', att.get_value_type())
        self.assertEqual(12, att.get_typed_value())
        self.assertEqual("12", att.get_value())

# ---------------------------------------------------------------------------


class TestReferences(unittest.TestCase):

    def setUp(self):
        self.micros = sppasCatReference('microphone')
        self.att = sppasRefAttribute('mic1', 'Bird UM1', None, '最初のインタビューで使えていましたマイク')
        self.micros.append(self.att)
        self.micros.add('mic2', 'AKG D5')

    # ---------------------------------------------------------------------------

    def test_get_item(self):
        self.assertEqual(u('最初のインタビューで使えていましたマイク'),
                         self.micros.att('mic1').get_description())

    # ---------------------------------------------------------------------------

    def test_sppas_ref_attribute(self):
        self.assertFalse(isinstance(self.micros.att('mic2').get_typed_value(), int))

    # ---------------------------------------------------------------------------

    def test_add_key(self):
        with self.assertRaises(ValueError) as AsciiError:
            self.micros.add('i', 'Blue Yeti')

        self.assertTrue(isinstance(AsciiError.exception, ValueError))

    # ---------------------------------------------------------------------------

    def test_pop_key(self):
        self.micros.pop('mic1')
        self.assertEqual(1, len(self.micros))
        self.micros.append(self.att)
        self.micros.pop(self.att)
        self.assertEqual(1, len(self.micros))

# ---------------------------------------------------------------------------


class TestAttributeValues(unittest.TestCase):
    """The values of an attribute, their type, and the comparison of attributes."""

    def test_identifier(self):
        for wrong in ("", "a", "a" * 21, "âge", "mother_tongue", "mother tongue", "age ", "age\n", "年齢", "١٢"):
            self.assertFalse(sppasRefAttribute.validate(wrong))
            with self.assertRaises(AttributeIdValueError):
                sppasRefAttribute(wrong)
        for right in ("ab", "a" * 20, "L1", "12", "motherTongue"):
            self.assertTrue(sppasRefAttribute.validate(right))
            self.assertEqual(right, sppasRefAttribute(right).id)

    # -----------------------------------------------------------------------

    def test_without_value(self):
        att = sppasRefAttribute("age")
        self.assertEqual("", att.get_value())
        self.assertEqual("", att.get_typed_value())
        self.assertEqual("", att.get_description())
        self.assertEqual(sppasRefAttribute("age", "", "str", ""), att)
        self.assertEqual(hash(sppasRefAttribute("age", "", "str", "")), hash(att))

    # -----------------------------------------------------------------------

    def test_without_value_has_no_other_type(self):
        for wrong in ("int", "float", "bool"):
            att = sppasRefAttribute("age")
            with self.assertRaises(AttributeTypeValueError):
                att.set_value_type(wrong)
            self.assertEqual("str", att.get_value_type())

    # -----------------------------------------------------------------------

    def test_wrong_value(self):
        for value, wrong in (("abc", "int"), ("1.5", "int"), ("abc", "float")):
            with self.assertRaises(AttributeTypeValueError):
                sppasRefAttribute("age", value, wrong)
        self.assertTrue(sppasRefAttribute("adult", " True ", "bool").get_typed_value())

    # -----------------------------------------------------------------------

    def test_equal(self):
        att = sppasRefAttribute("age", "12", "int", "years")
        self.assertEqual(att, sppasRefAttribute("age", "12", "int", "years"))
        self.assertEqual(hash(att), hash(sppasRefAttribute("age", "012", "int", "years")))
        for other in (None, "age",
                      sppasRefAttribute("old", "12", "int", "years"),
                      sppasRefAttribute("age", "13", "int", "years"),
                      sppasRefAttribute("age", "12", "str", "years"),
                      sppasRefAttribute("age", "12", "int", "months")):
            self.assertFalse(att == other)

    # -----------------------------------------------------------------------

    def test_hash(self):
        self.assertNotEqual(hash(sppasRefAttribute("age", "12")), hash(sppasRefAttribute("age", "13")))

    # -----------------------------------------------------------------------

    def test_format(self):
        att = sppasRefAttribute("age", "12", "int", "years")
        self.assertEqual("age, 12, years", repr(att))
        self.assertEqual("age, 12, years", "{:s}".format(att))

# ---------------------------------------------------------------------------


class TestReferenceAttributes(unittest.TestCase):
    """The state, the type and the attributes of a reference."""

    def setUp(self):
        self.ref = sppasCatReference("spk1")

    # -----------------------------------------------------------------------

    def test_state(self):
        self.assertTrue(self.ref.set_state(States().CHECKED))
        self.assertEqual(States().CHECKED, self.ref.state)
        self.assertFalse(self.ref.set_state(States().CHECKED))
        with self.assertRaises(sppasTypeError):
            self.ref.set_state("CHECKED")

    # -----------------------------------------------------------------------

    def test_type(self):
        self.assertEqual(annots.types[0], self.ref.get_type())
        self.ref.set_type(annots.types[1])
        self.assertEqual(annots.types[1], self.ref.get_type())
        for value in (0, "0"):
            self.ref.set_type(value)
            self.assertEqual(annots.types[0], self.ref.get_type())

    # -----------------------------------------------------------------------

    def test_wrong_type(self):
        for wrong in (len(annots.types), -1):
            with self.assertRaises(sppasIndexError):
                self.ref.set_type(wrong)
        for wrong in ("unknown", None):
            with self.assertRaises(sppasTypeError):
                self.ref.set_type(wrong)
        self.assertEqual(annots.types[0], self.ref.get_type())

    # -----------------------------------------------------------------------

    def test_attributes(self):
        self.ref.add("age", "12", "int", "years")
        self.assertEqual(12, self.ref.att("age").get_typed_value())
        self.assertIsNone(self.ref.att("name"))
        self.assertIn("age", self.ref)
        self.assertIn(sppasRefAttribute("age"), self.ref)
        for unknown in ("name", "a", 3):
            self.assertNotIn(unknown, self.ref)
        self.assertEqual(["age"], [att.id for att in self.ref])
        with self.assertRaises(FileAddValueError):
            self.ref.add("age")
        with self.assertRaises(sppasTypeError):
            self.ref.append("name")
        self.assertEqual(1, len(self.ref))

    # -----------------------------------------------------------------------

    def test_add_with_a_description(self):
        self.ref.add("age", "12", "int", "years")
        self.assertEqual("years", self.ref.att("age").get_description())
        self.assertIsNone(self.ref.subjoined)

    # -----------------------------------------------------------------------

    def test_pop(self):
        self.ref.add("age", "12", "int", "years")
        with self.assertRaises(FileRemoveValueError):
            self.ref.pop("name")
        with self.assertRaises(FileRemoveValueError):
            self.ref.pop(sppasRefAttribute("name"))
        # an attribute is found with its identifier
        self.ref.pop(sppasRefAttribute("age"))
        self.assertEqual(0, len(self.ref))

    # -----------------------------------------------------------------------

    def test_format(self):
        self.ref.add("age", "12")
        self.assertEqual("spk1: [age, 12, ]", str(self.ref))
        self.assertEqual("spk1: [age, 12, ]", repr(self.ref))
        self.assertEqual("spk1: [age, 12, ]", "{:s}".format(self.ref))
