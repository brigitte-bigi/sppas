# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_infotier.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the tier with the meta information.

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

from sppas.src.anndata.anndataexc import IntervalBoundsError
from sppas.src.annotations.infotier import sppasMetaInfoTier

# ---------------------------------------------------------------------------


class TestMetaInfoTier(unittest.TestCase):
    """The tier with the meta information."""

    def assert_tier(self, begin: float, end: float, number: int) -> None:
        """Check the tier of the given number of meta information."""
        _info = sppasMetaInfoTier()
        for _key in _info.keys_enabled():
            _info.pop_metainfo(_key)
        for i in range(number):
            _info.add_metainfo("key%d" % i, "value%d" % i)

        _tier = _info.create_time_tier(begin, end)
        self.assertEqual("MetaInformation", _tier.get_name())
        self.assertEqual(number, len(_tier))
        self.assertEqual(begin, _tier[0].get_lowest_localization().get_midpoint())
        self.assertEqual(end, _tier[-1].get_highest_localization().get_midpoint())
        for i in range(number):
            self.assertEqual("key%d=value%d" % (i, i), _tier[i].get_best_tag().get_content())
            self.assertAlmostEqual((end - begin) / number,
                                   _tier[i].get_location().get_best().duration().get_value(), delta=0.0011)
            if i > 0:
                self.assertEqual(_tier[i-1].get_highest_localization(), _tier[i].get_lowest_localization())

    # -----------------------------------------------------------------------

    def test_create_time_tier(self):
        """The information are one after the other, from the begin to the end."""
        self.assert_tier(0., 10., 8)
        self.assert_tier(1.23456, 9., 8)
        self.assert_tier(0., 100.007, 3)
        self.assert_tier(2.5, 3., 1)

    # -----------------------------------------------------------------------

    def test_integers(self):
        """The begin and the end can be integers."""
        self.assert_tier(0, 10, 8)
        self.assert_tier(2, 3, 5)

    # -----------------------------------------------------------------------

    def test_short(self):
        """The duration can be short, whatever the number of information is."""
        self.assert_tier(0., 1., 60)
        self.assert_tier(0., 0.004, 8)

    # -----------------------------------------------------------------------

    def test_no_duration(self):
        """The begin must be lesser than the end."""
        for _end in (1., 0.5):
            with self.assertRaises(IntervalBoundsError):
                sppasMetaInfoTier().create_time_tier(1., _end)

    # -----------------------------------------------------------------------

    def test_no_tier(self):
        """There is no tier without information."""
        _info = sppasMetaInfoTier()
        self.assertGreater(len(_info.keys_enabled()), 0)
        for _key in _info.keys_enabled():
            _info.enable_metainfo(_key, False)
        self.assertIsNone(_info.create_time_tier(0., 10.))


if __name__ == "__main__":
    unittest.main()
