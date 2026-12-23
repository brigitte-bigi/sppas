# -*- coding: UTF-8 -*-
"""
:filename: tests.structs.test_metainfo.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the meta information.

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

from sppas.core.coreutils import u

from sppas.src.structs.metainfo import sppasMetaInfo
from sppas.src.structs.structsexc import MetaKeyError

# ---------------------------------------------------------------------------


class TestMetaInfo(unittest.TestCase):

    def test_init(self):
        meta = sppasMetaInfo()
        self.assertEqual(len(meta), 0)

    def test_add_get(self):
        meta = sppasMetaInfo()
        meta.add_metainfo('author', 'moi')
        self.assertEqual(len(meta), 1)
        self.assertEqual(meta.get_metainfo('author'), 'moi')

        # add a "complex" meta info
        meta.add_metainfo('author', ('moi', 'toi'))
        self.assertEqual(meta.get_metainfo('author'), ('moi', 'toi'))

    def test_enable(self):
        meta = sppasMetaInfo()
        meta.add_metainfo('author', 'moi')
        self.assertTrue(meta.is_enable_metainfo('author'))
        self.assertEqual(len(meta.keys_enabled()), 1)

        # disable
        meta.enable_metainfo('author', False)
        self.assertFalse(meta.is_enable_metainfo('author'))
        self.assertEqual(len(meta.keys_enabled()), 0)
        # enable
        meta.enable_metainfo('author')
        self.assertEqual(len(meta.keys_enabled()), 1)
        self.assertTrue(meta.is_enable_metainfo('author'))

    def test_raises(self):
        meta = sppasMetaInfo()
        meta.add_metainfo('author', 'moi')

        for method in (meta.pop_metainfo, meta.enable_metainfo, meta.get_metainfo, meta.is_enable_metainfo):
            with self.assertRaises(MetaKeyError) as raised:
                method('toto')
            self.assertIn('toto', str(raised.exception))

    def test_pop(self):
        meta = sppasMetaInfo()
        meta.add_metainfo('author', 'moi')
        meta.pop_metainfo('author')
        self.assertEqual(len(meta), 0)

    def test_unicode(self):
        meta = sppasMetaInfo()
        meta.add_metainfo('éè', 'moi')
        self.assertEqual(len(meta.keys_enabled()), 1)
        self.assertTrue(u("éè") in meta.keys_enabled())
        self.assertEqual(meta.get_metainfo('éè'), 'moi')
        self.assertEqual(meta.get_metainfo(u('éè')), 'moi')

    # -----------------------------------------------------------------------

    def test_bytes(self):
        """The bytes and the string of a text are the same key."""
        meta = sppasMetaInfo()
        meta.add_metainfo("été", 1)
        self.assertEqual(1, meta.get_metainfo("été".encode("utf-8")))
        meta.add_metainfo(3, "three")
        self.assertEqual("three", meta.get_metainfo("3"))

    # -----------------------------------------------------------------------

    def test_order(self):
        """The keys are in the order they were added, even if one is updated."""
        meta = sppasMetaInfo()
        for key in ("c", "a", "b"):
            meta.add_metainfo(key, None)
        meta.enable_metainfo("a", False)
        self.assertEqual(["c", "b"], meta.keys_enabled())
        self.assertEqual(3, len(meta))
        self.assertIsNone(meta.get_metainfo("a"))

        # A key which is updated is enabled again.
        meta.add_metainfo("a", "new")
        self.assertEqual(["c", "a", "b"], meta.keys_enabled())
        self.assertEqual("new", meta.get_metainfo("a"))
