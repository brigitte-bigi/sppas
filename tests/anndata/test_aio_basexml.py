# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.anndata.test_aio_basexml.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the base class of the XML formats with identifiers.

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

from sppas.src.anndata.aio.basexml import sppasBaseXML

# ---------------------------------------------------------------------------


class TestBaseXML(unittest.TestCase):
    """
    Base of the XML formats with identifiers.
    """
    def test_format_id(self):
        """A valid identifier is not changed, the other ones are."""
        for identifier in ("a1", "_1", "été", "a.b-c_d"):
            self.assertEqual(identifier, sppasBaseXML._format_id(identifier))
        self.assertEqual("a1b", sppasBaseXML._format_id("1b"))
        self.assertEqual("a-b", sppasBaseXML._format_id("-b"))
        self.assertEqual("a_b", sppasBaseXML._format_id("a b"))
        self.assertEqual("a", sppasBaseXML._format_id(""))
