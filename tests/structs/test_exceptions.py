# -*- coding: UTF-8 -*-
"""
:filename: tests.structs.test_exceptions.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the exceptions of the package structs.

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

from sppas.src.structs.structsexc import MetaKeyError
from sppas.src.structs.structsexc import LangTypeError
from sppas.src.structs.structsexc import LangNameError
from sppas.src.structs.structsexc import LangPathError

# ---------------------------------------------------------------------------


class TestExceptions(unittest.TestCase):

    def test_glob_exceptions(self):
        try:
            raise MetaKeyError("clé")
        except Exception as e:
            self.assertTrue(isinstance(e, MetaKeyError))
            self.assertTrue('6010' in str(e))

    def test_lang_exceptions(self):
        try:
            raise LangTypeError("français")
        except Exception as e:
            self.assertTrue(isinstance(e, LangTypeError))
            self.assertTrue('6020' in str(e))

        try:
            raise LangPathError("directory/folder")
        except Exception as e:
            self.assertTrue(isinstance(e, LangPathError))
            self.assertTrue('6024' in str(e))

        try:
            raise LangNameError("iso639-3")
        except Exception as e:
            self.assertTrue(isinstance(e, LangNameError))
            self.assertTrue('6028' in str(e))

    # -----------------------------------------------------------------------

    def test_messages(self):
        """The message gives the number of the error and what was wrong; the type is the one of a Python error."""
        for error_class, python_class, number in (
                (MetaKeyError, KeyError, "6010"),
                (LangTypeError, TypeError, "6020"),
                (LangPathError, TypeError, "6024"),
                (LangNameError, ValueError, "6028")):
            with self.assertRaises(python_class) as raised:
                raise error_class("given_value")
            self.assertIn(number, str(raised.exception))
            self.assertIn("given_value", str(raised.exception))
