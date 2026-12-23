# -*- coding:utf-8 -*-
"""
:filename: tests.utils.test_utilsexc.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests for the exceptions of utils.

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

from sppas.src.utils.utilsexc import UtilsDataTypeError

# ---------------------------------------------------------------------------


class TestExceptions(unittest.TestCase):
    """Test the exceptions of the package."""

    def test_data_type_error(self):
        """It is a TypeError, and its message has its number and its values."""
        e = UtilsDataTypeError("the_name", "the_expected", "the_type")
        self.assertIsInstance(e, TypeError)
        for text in ("7010", "the_name", "the_expected", "the_type"):
            self.assertIn(text, str(e))
