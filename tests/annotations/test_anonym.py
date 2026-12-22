# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_anonym.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the intervals which are selected by sppasAnonym().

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

from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.src.annotations.Anonym.sppasanonym import sppasAnonym
from sppas.src.annotations.annotationsexc import BadInputError

# ---------------------------------------------------------------------------


class TestAnonymIntervals(unittest.TestCase):
    """Test the selection of the intervals to be anonymized."""

    def setUp(self):
        self.tier = sppasTier("TokensAlign")
        for i, content in enumerate(("hello", "$Paul", "and", "$Mary")):
            self.tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i+1))),
                                        sppasLabel(sppasTag(content)))
        self.anonym = sppasAnonym()

    # -----------------------------------------------------------------------

    def __contents(self):
        """Return the content of the intervals which are selected."""
        tier = self.anonym.filter_intervals(self.tier)
        self.assertEqual("Buzzed", tier.get_name())
        return [ann.get_best_tag().get_content() for ann in tier]

    # -----------------------------------------------------------------------

    def test_default(self):
        """By default, the intervals with a tag containing $."""
        self.assertEqual(["$Paul", "$Mary"], self.__contents())

    # -----------------------------------------------------------------------

    def test_filters(self):
        self.anonym.set_buzz("$paul")
        expected = {
            "exact": list(),
            "iexact": ["$Paul"],
            "istartswith": ["$Paul"],
            "not_iexact": ["hello", "and", "$Mary"]
        }
        for name in expected:
            with self.subTest(name=name):
                self.anonym.set_filter(name)
                self.assertEqual(expected[name], self.__contents())

    # -----------------------------------------------------------------------

    def test_all_filters(self):
        """Each filter of the option is a function of the filters of a tier."""
        self.anonym.set_buzz("and")
        for name in sppasAnonym.FILTERS:
            with self.subTest(name=name):
                self.anonym.set_filter(name)
                self.assertEqual(name.startswith("not_"), "and" not in self.__contents())

        with self.assertRaises(KeyError):
            self.anonym.set_filter("equals")

    # -----------------------------------------------------------------------

    def test_not_a_string(self):
        """Only a tier with strings can be filtered."""
        tier = sppasTier("Numbers")
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(0), sppasPoint(1))),
                               sppasLabel(sppasTag(3, tag_type="int")))
        with self.assertRaises(BadInputError):
            self.anonym.filter_intervals(tier)
