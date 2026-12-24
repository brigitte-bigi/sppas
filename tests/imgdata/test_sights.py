"""
:filename: sppas.src.imgdata.tests.test_sights.py
:author:   Florian Lopitaux
:contact:  contact@sppas.org
:summary:  Tests of the sights class.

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

from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import NegativeValueError
from sppas.core.coreutils import IndexRangeException

from sppas.src.imgdata.sights import sppasSights

# ---------------------------------------------------------------------------


class TestSights(unittest.TestCase):

    def setUp(self):
        self.sights = sppasSights(5)

    # ---------------------------------------------------------------------------
    # Constructor
    # ---------------------------------------------------------------------------

    def test_init_wrong_type(self):
        # wrong parameter type cases
        with self.assertRaises(sppasTypeError):
            sppasSights("blabla")

        # negative number cases
        with self.assertRaises(sppasTypeError):
            sppasSights(-6)

    # ---------------------------------------------------------------------------

    def test_init(self):
        sights = sppasSights(5)
        self.assertEqual(5, len(sights))

        for i in range(5):
            self.assertEqual((0, 0, None, None), sights.get_sight(0))

    # ---------------------------------------------------------------------------
    # Getters & Setters
    # ---------------------------------------------------------------------------

    def test_x_list_getter(self):
        self.sights.set_sight(0, 10, 10)
        self.sights.set_sight(1, 10, 10)
        self.sights.set_sight(2, 30, 10)
        self.sights.set_sight(4, 10, 10)

        # test equal
        copy_list = self.sights.get_x()
        self.assertEqual([10, 10, 30, 0, 10], copy_list)

        # test mutability
        copy_list[1] = 150
        self.assertNotEqual(150, self.sights.get_x()[1])

    # ---------------------------------------------------------------------------

    def test_y_list_getter(self):
        self.sights.set_sight(0, 10, 20)
        self.sights.set_sight(1, 10, 20)
        self.sights.set_sight(2, 10, 50)
        self.sights.set_sight(4, 10, 10)

        # test equal
        copy_list = self.sights.get_y()
        self.assertEqual([20, 20, 50, 0, 10], copy_list)

        # test mutability
        copy_list[3] = -20
        self.assertNotEqual(-20, self.sights.get_y()[3])

    # ---------------------------------------------------------------------------

    def test_z_list_getter(self):
        self.sights.set_sight(0, 10, 20)
        self.sights.set_sight(1, 10, 20)
        self.sights.set_sight(2, 10, 50)
        self.sights.set_sight(3, 10, 10)
        self.sights.set_sight(4, 10, 10)

        # z axis not yet set
        self.assertIsNone(self.sights.get_z())

        # set z axis
        self.sights.set_sight_z(0, 44)
        self.sights.set_sight_z(3, 44)

        # test equal
        copy_list = self.sights.get_z()
        self.assertEqual([44, None, None, 44, None], copy_list)

        # test mutability
        copy_list[0] = 66
        self.assertNotEqual(66, self.sights.get_z()[0])

    # ---------------------------------------------------------------------------

    def test_score_list_getter(self):
        self.sights.set_sight(0, 10, 20)
        self.sights.set_sight(1, 10, 20)
        self.sights.set_sight(2, 10, 50)
        self.sights.set_sight(3, 10, 30)
        self.sights.set_sight(4, 10, 30)

        # score not yet set
        self.assertIsNone(self.sights.get_score())

        # set score
        self.sights.set_sight_score(0, 62.1)
        self.sights.set_sight_score(4, 48.9)

        # test equal
        copy_list = self.sights.get_score()
        self.assertEqual([62.1, None, None, None, 48.9], copy_list)

        # test mutability
        copy_list[3] = 0.2
        self.assertNotEqual(0.2, self.sights.get_score()[3])

    # ---------------------------------------------------------------------------

    def test_x_getter(self):
        # 0 by default for x-axis not yet set
        self.assertEqual(0, self.sights.x(2))

        self.sights.set_sight(2, 80, 10)
        self.assertEqual(80, self.sights.x(2))

    # ---------------------------------------------------------------------------

    def test_y_getter(self):
        # 0 by default for y-axis not yet set
        self.assertEqual(0, self.sights.y(3))

        self.sights.set_sight(3, 10, 40)
        self.assertEqual(40, self.sights.y(3))

    # ---------------------------------------------------------------------------

    def test_z_getter(self):
        # None by default for z-axis not yet set
        self.assertIsNone(self.sights.z(1))

        self.sights.set_sight_z(1, 33)

        # test correct cases
        self.assertIsNone(self.sights.z(4))  # None value for z index not set
        self.assertEqual(33, self.sights.z(1))

    # ---------------------------------------------------------------------------

    def test_score_getter(self):
        # None by default for score not yet set
        self.assertIsNone(self.sights.score(1))

        self.sights.set_sight_score(1, 33)

        # test correct cases
        self.assertIsNone(self.sights.score(4))  # None value for score index not set
        self.assertEqual(33, self.sights.score(1))

    # ---------------------------------------------------------------------------

    def test_sight_getter(self):
        # sight not yet set case
        self.assertEqual((0, 0, None, None), self.sights.get_sight(2))

        # test with sight set
        self.sights.set_sight(2, 50, 50, 3, 1.8)
        self.assertEqual((50, 50, 3, 1.8), self.sights.get_sight(2))

    # ---------------------------------------------------------------------------
    # Public Methods
    # ---------------------------------------------------------------------------

    def test_reset_method(self):
        # set all sights
        for i in range(len(self.sights)):
            self.sights.set_sight(i, 10, 10, z=10, score=0.44)

        # reset sights
        self.sights.reset()

        # test if value are reset
        self.assertEqual([0, 0, 0, 0, 0], self.sights.get_x())
        self.assertEqual([0, 0, 0, 0, 0], self.sights.get_y())
        self.assertIsNone(self.sights.get_z())
        self.assertIsNone(self.sights.get_score())

    # ---------------------------------------------------------------------------

    def test_copy_method(self):
        sights_copy = self.sights.copy()
        sights_copy.set_sight(0, 10, 10)

        self.assertNotEqual(10, self.sights.x(0))
        self.assertNotEqual(10, self.sights.y(0))

    # ---------------------------------------------------------------------------

    def test_check_index_method(self):
        # test wrong index cases
        with self.assertRaises(sppasTypeError):
            self.sights.get_sight("blabla")

        with self.assertRaises(NegativeValueError):
            self.sights.get_sight(-7)

        with self.assertRaises(IndexRangeException):
            self.sights.get_sight(666)

        # test correct case
        self.assertEqual(2, self.sights.check_index(2))

    # ---------------------------------------------------------------------------

    def test_mean_method(self):
        for i in range(len(self.sights)):
            self.sights.set_sight_score(i, 2)

        computed_mean = 2 * len(self.sights) / len(self.sights)
        self.assertEqual(computed_mean, self.sights.get_mean_score())

    # ---------------------------------------------------------------------------

    def test_intermediate_method(self):
        other_sights = sppasSights(5)

        for i in range(len(self.sights)):
            self.sights.set_sight(i, 10, 10, 10, 0.5)
            other_sights.set_sight(i, 20, 20, 20, 1)

        intermediate_sights = self.sights.intermediate(other_sights)

        self.assertEqual([15, 15, 15, 15, 15], intermediate_sights.get_x())
        self.assertEqual([15, 15, 15, 15, 15], intermediate_sights.get_y())
        self.assertEqual([15, 15, 15, 15, 15], intermediate_sights.get_z())
        self.assertEqual([0.75, 0.75, 0.75, 0.75, 0.75], intermediate_sights.get_score())

    # -----------------------------------------------------------------------
    # Index
    # -----------------------------------------------------------------------

    def test_index_limits(self):
        self.assertEqual(4, self.sights.check_index(4))
        for getter in (self.sights.x, self.sights.y, self.sights.z, self.sights.score, self.sights.get_sight):
            with self.assertRaises(IndexRangeException):
                getter(5)
        with self.assertRaises(IndexRangeException):
            self.sights.set_sight(5, 1, 1)
        with self.assertRaises(IndexRangeException):
            self.sights.set_sight_z(5, 1)
        with self.assertRaises(IndexRangeException):
            self.sights.set_sight_score(5, 1)

    # -----------------------------------------------------------------------

    def test_init_number(self):
        self.assertEqual(68, len(sppasSights()))
        sights = sppasSights(5.)
        self.assertEqual([0, 0, 0, 0, 0], sights.get_x())
        self.assertEqual(5, len(sights.get_y()))
        with self.assertRaises(sppasTypeError):
            sppasSights("5")

    # -----------------------------------------------------------------------
    # Only some of the sights have a z and a score
    # -----------------------------------------------------------------------

    @staticmethod
    def create_sights():
        sights = sppasSights(3)
        sights.set_sight(0, 1, 2, 4, 0.5)
        sights.set_sight(1, 5, 6)
        sights.set_sight(2, 10, 9, 8)
        return sights

    # -----------------------------------------------------------------------

    def test_str(self):
        self.assertEqual("sppasSights[(0,0), (0,0)]", str(sppasSights(2)))
        self.assertEqual("sppasSights[]", str(sppasSights(0)))
        self.assertEqual("sppasSights[(1,2,4: 0.5), (5,6,None), (10,9,8)]", str(self.create_sights()))
        self.assertEqual("sppasSights[(0,0)]", "{}".format(sppasSights(1)))

    # -----------------------------------------------------------------------

    def test_center(self):
        self.assertEqual((5, 5, 6), self.create_sights().center())
        sights = sppasSights(2)
        sights.set_sight(1, 10, 20)
        self.assertEqual((5, 10), sights.center())
        # the z values are cleared
        sights.set_sight_z(1, 5)
        self.assertEqual((5, 10, 5), sights.center())
        sights.set_sight_z(1, None)
        self.assertEqual((5, 10), sights.center())

    # -----------------------------------------------------------------------

    def test_scale(self):
        sights = self.create_sights()
        sights.scale(0)
        self.assertEqual([1, 9, 19], sights.get_x())
        self.assertEqual([2, 10, 16], sights.get_y())
        self.assertEqual([4, None, 12], sights.get_z())
        # the center has no z value
        sights = self.create_sights()
        sights.scale(1, 0.5)
        self.assertEqual([3, 5, 7], sights.get_x())
        self.assertEqual([4, 6, 7], sights.get_y())
        self.assertEqual([4, None, 8], sights.get_z())
        with self.assertRaises(IndexRangeException):
            sights.scale(3)

    # -----------------------------------------------------------------------

    def test_copy_after_scale(self):
        """A point can be moved before the border of the image."""
        sights = self.create_sights()
        sights.scale(2, 3.)
        copied = sights.copy()
        self.assertEqual([-17, -5, 10], copied.get_x())
        self.assertEqual([-12, 0, 9], copied.get_y())
        self.assertEqual([-4, None, 8], copied.get_z())
        self.assertEqual([0.5, None, None], copied.get_score())
        copied.set_sight(0, 1, 1)
        self.assertEqual(-17, sights.x(0))

    # -----------------------------------------------------------------------

    def test_contains(self):
        sights = self.create_sights()
        self.assertTrue((5, 6) in sights)
        self.assertTrue([1, 2, 4] in sights)
        self.assertFalse((1, 2, 5) in sights)
        self.assertFalse((5, 7) in sights)
        self.assertFalse((-1, 2) in sights)
        self.assertFalse(("a", 2) in sights)
        self.assertFalse((5, ) in sights)
        self.assertFalse(5 in sights)

    # -----------------------------------------------------------------------

    def test_browse(self):
        sights = self.create_sights()
        self.assertEqual([(1, 2, 4, 0.5), (5, 6, None, None), (10, 9, 8, None)], list(sights))
        self.assertEqual((10, 9, 8, None), sights[2])
        self.assertEqual([(5, 6, None, None), (10, 9, 8, None)], sights[1:])

    # -----------------------------------------------------------------------

    def test_mean_score(self):
        sights = self.create_sights()
        self.assertEqual(0.5, sights.get_mean_score())
        sights.set_sight_score(1, 1.)
        self.assertEqual(0.75, sights.get_mean_score())
        sights.set_sight_score(0, None)
        sights.set_sight_score(1, None)
        self.assertIsNone(sights.get_mean_score())
        self.assertIsNone(sppasSights(2).get_mean_score())

    # -----------------------------------------------------------------------

    def test_intermediate_missing_values(self):
        inter = self.create_sights().intermediate(self.create_sights())
        self.assertEqual([4, None, 8], inter.get_z())
        self.assertEqual([0.5, None, None], inter.get_score())
        with self.assertRaises(sppasTypeError):
            inter.intermediate([1, 2, 3])
        with self.assertRaises(ValueError):
            inter.intermediate(sppasSights(2))

    # -----------------------------------------------------------------------

    def test_negative_values(self):
        """Only the z value can be negative."""
        sights = sppasSights(1)
        for x, y in ((-1, 2), (2, -1)):
            with self.assertRaises(sppasTypeError):
                sights.set_sight(0, x, y)
        sights.set_sight(0, 1, 2, -3)
        self.assertEqual((1, 2, -3, None), sights.get_sight(0))

    # -----------------------------------------------------------------------

    def test_intermediate_one_value(self):
        """There is no intermediate z nor score if one of them is missing."""
        inter = self.create_sights().intermediate(sppasSights(3))
        self.assertIsNone(inter.get_z())
        self.assertIsNone(inter.get_score())
