# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_swapp_names.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the base of the names of any app.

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

    The names an app writes only once: each one is an attribute, which can't be
    modified.

"""

import unittest

from sppas.ui.swapp.swapp_base.swapp_names import swappBaseNames

# ---------------------------------------------------------------------------


class Animals(swappBaseNames):
    """The names of an app."""

    def __init__(self):
        super().__init__(cat="cat", dog_class="class")

# ---------------------------------------------------------------------------


class TestBaseNames(unittest.TestCase):
    """The names of an app, which can't be modified."""

    def test_the_names(self):
        """Each one is an attribute, and there is no other one."""
        names = Animals()
        self.assertEqual("cat", names.cat)
        self.assertEqual("class", names.dog_class)
        with self.assertRaises(AttributeError):
            self.assertEqual("", names.cats)
        self.assertEqual("token", swappBaseNames(token="token").token)

    # -----------------------------------------------------------------------

    def test_they_cannot_be_modified(self):
        """None can be changed, added or removed."""
        names = Animals()
        with self.assertRaises(AttributeError):
            names.cat = "dog"
        with self.assertRaises(AttributeError):
            names.bird = "bird"
        with self.assertRaises(AttributeError):
            del names.cat
        self.assertEqual("cat", names.cat)

    # -----------------------------------------------------------------------

    def test_two_sets_of_names(self):
        """Each one has its own names."""
        self.assertEqual("cat", Animals().cat)
        with self.assertRaises(AttributeError):
            self.assertEqual("", swappBaseNames(token="token").cat)
