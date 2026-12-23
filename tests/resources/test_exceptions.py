# -*- coding:utf-8 -*-
"""
:filename: tests.resources.test_exceptions.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test of the exceptions of the package.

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

from sppas.src.resources.resourcesexc import FileIOError
from sppas.src.resources.resourcesexc import FileUnicodeError
from sppas.src.resources.resourcesexc import FileFormatError
from sppas.src.resources.resourcesexc import NgramRangeError
from sppas.src.resources.resourcesexc import GapRangeError
from sppas.src.resources.resourcesexc import ScoreRangeError
from sppas.src.resources.resourcesexc import DumpExtensionError
from sppas.src.resources.resourcesexc import PositiveValueError

# ---------------------------------------------------------------------------


class TestExceptions(unittest.TestCase):

    def test_file_exceptions(self):
        try:
            raise FileIOError("path/filename")
        except Exception as e:
            self.assertTrue(isinstance(e, FileIOError))
            self.assertTrue("5010" in str(e))

        try:
            raise FileFormatError(10, "wrong line content or filename")
        except Exception as e:
            self.assertTrue(isinstance(e, FileFormatError))
            self.assertTrue("5015" in str(e))

        try:
            raise DumpExtensionError(".doc")
        except Exception as e:
            self.assertTrue(isinstance(e, DumpExtensionError))
            self.assertTrue("5030" in str(e))

    def test_range_exceptions(self):
        try:
            raise NgramRangeError(100, 300)  # maximum, observed
        except Exception as e:
            self.assertTrue(isinstance(e, NgramRangeError))
            self.assertTrue("5020" in str(e))

        try:
            raise GapRangeError(100, 300)  # maximum, observed
        except Exception as e:
            self.assertTrue(isinstance(e, GapRangeError))
            self.assertTrue("5022" in str(e))

        try:
            raise ScoreRangeError(3.)  # observed
        except Exception as e:
            self.assertTrue(isinstance(e, ScoreRangeError))
            self.assertTrue("5024" in str(e))

    def test_what_is_said(self):
        """The number of the error and what is given are in the text, and the type is the expected one."""
        for exception, error_type, said in (
                (FileUnicodeError("été.dict"), UnicodeDecodeError, ("5005", "été.dict")),
                (FileUnicodeError(filename="été.dict"), UnicodeDecodeError, ("5005", "été.dict")),
                (FileIOError("été.dict"), Exception, ("5010", "été.dict")),
                (FileFormatError("12", "a line"), ValueError, ("5015", "12", "a line")),
                (NgramRangeError(8, "9"), ValueError, ("5020", "8", "9")),
                (GapRangeError(4, "7"), ValueError, ("5022", "4", "7")),
                (ScoreRangeError("3"), ValueError, ("5024", "3.0")),
                (DumpExtensionError(".doc"), ValueError, ("5030", ".doc")),
                (PositiveValueError(count=-2), ValueError, ("5040", "-2"))):
            self.assertIsInstance(exception, error_type)
            for text in said:
                self.assertIn(text, str(exception))
            self.assertNotIn("{", str(exception))

    def test_a_number_is_expected(self):
        """The errors on a number, or on the number of a line, are given one."""
        for error_type, given in ((FileFormatError, ("a", "line")), (NgramRangeError, (8, "a")),
                                  (NgramRangeError, ("a", 8)), (GapRangeError, (4, "a")),
                                  (GapRangeError, ("a", 4)), (ScoreRangeError, ("a",))):
            with self.assertRaises(ValueError) as raised:
                error_type(*given)
            self.assertIs(ValueError, type(raised.exception))
