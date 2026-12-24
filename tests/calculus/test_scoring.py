# -*- coding:utf-8 -*-
"""
:filename: tests.calculus.test_scoring.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Tests for scoring calculus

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
import io
import random
from unittest import mock

from sppas.src.calculus.scoring.kappa import sppasKappa
from sppas.src.calculus.scoring.ubpa import ubpa
from sppas.src.calculus.calculusexc import VectorsError, EmptyError, EuclidianDistanceError

# ---------------------------------------------------------------------------


class TestVectorKappa(unittest.TestCase):

    def setUp(self):
        self.p = [(1.0, 0.0), (0.0, 1.0), (0.0, 1.0), (1.0, 0.0), (1.0, 0.0)]
        self.q = [(1.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 0.0), (1.0, 0.0)]

    def test_kappa(self):
        kappa = sppasKappa(self.p, self.q)
        self.assertTrue(kappa.check())  # check both p and q
        self.assertFalse(kappa.check_vector([(0., 1.), (0., 1., 0.)]))
        self.assertFalse(kappa.check_vector([(0.0, 0.1)]))
        v = kappa.evaluate()
        self.assertEqual(0.54545, round(v, 5))

    def test_kappa3(self):
        p = [(1., 0., 0.), (0., 0., 1.), (0., 1., 0.), (1., 0., 0.), (0., 0., 1.)]
        q = [(0., 0., 1.), (0., 0., 1.), (1., 0., 0.), (0., 1., 0.), (0., 0., 1.)]
        kappa = sppasKappa(p, q)
        v = kappa.evaluate()
        self.assertEqual(0.0625, round(v, 5))

# ---------------------------------------------------------------------------


class TestKappaVectors(unittest.TestCase):

    def setUp(self):
        self.p = [(1., 0.), (0., 1.), (0., 1.)]

    # -----------------------------------------------------------------------

    def test_check_vector(self):
        for right in (self.p, [(0.5, 0.5)], [(1., 0., 0.)], [(0.3333, 0.3333, 0.3333)], ((1., 0.), (0., 1.))):
            self.assertTrue(sppasKappa.check_vector(right), right)
        for wrong in (None, list(), [[1., 0.]], [(1.,)], [(1., 0.), (1., 0., 0.)], [(1.5, -0.5)], [(-0.5, 1.5)],
                      [(0.5, 0.4)], [(0.5, 0.6)], [(1., 0.), (0.5, 0.6)]):
            self.assertFalse(sppasKappa.check_vector(wrong), wrong)

    # -----------------------------------------------------------------------

    def test_wrong_vectors_are_refused(self):
        wrong = [(5., 1.), (0., 1.), (0., 1.)]
        kappa = sppasKappa(self.p, self.p)
        for p, q in ((wrong, self.p), (self.p, wrong), (wrong, wrong), (list(), self.p), (self.p, list())):
            with self.assertRaises(VectorsError):
                kappa.set_vectors(p, q)
        with self.assertRaises(VectorsError):
            sppasKappa(wrong, self.p)
        with self.assertRaises(VectorsError):
            sppasKappa(wrong[:1], self.p[:1])
        with self.assertRaises(VectorsError):
            sppasKappa(self.p[:1], wrong[:1])
        self.assertTrue(kappa.check())
        self.assertEqual(1., kappa.evaluate())

    # -----------------------------------------------------------------------

    def test_no_data(self):
        kappa = sppasKappa()
        self.assertFalse(kappa.check())
        with self.assertRaises(VectorsError):
            kappa.evaluate()

    # -----------------------------------------------------------------------

    def test_different_lengths(self):
        kappa = sppasKappa(self.p, self.p[:2])
        for function in (kappa.evaluate, kappa.sqv, kappa.sqm):
            with self.assertRaises(VectorsError):
                function()

    # -----------------------------------------------------------------------

    def test_distances(self):
        kappa = sppasKappa(self.p, [(1., 0.), (1., 0.), (0., 1.)])
        self.assertEqual(2., kappa.sqv())
        self.assertEqual(([2., 4., 4.], [4., 4., 2.]), kappa.sqm())
        # observed: 2/3 of agreements, expected: 4/9
        self.assertAlmostEqual((2. / 3. - 4. / 9.) / (1. - 4. / 9.), kappa.evaluate())

    # -----------------------------------------------------------------------

    def test_agreements(self):
        self.assertEqual(1., sppasKappa(self.p, self.p).evaluate())
        self.assertEqual(1., sppasKappa([(1., 0.)] * 3, [(1., 0.)] * 3).evaluate())
        self.assertEqual(-1., sppasKappa([(1., 0.), (0., 1.)], [(0., 1.), (1., 0.)]).evaluate())

    # -----------------------------------------------------------------------

    def test_any_probabilities(self):
        """The rounding errors never prevent the evaluation."""
        generator = random.Random(1)
        for i in range(200):
            p, q = [[(x, 1. - x) for x in [generator.random() for j in range(8)]] for k in range(2)]
            self.assertLessEqual(sppasKappa(p, q).evaluate(), 1.)

    # -----------------------------------------------------------------------

    def test_different_sums(self):
        kappa = sppasKappa(self.p, self.p)
        # a distance which would not be symmetric
        with mock.patch("sppas.src.calculus.scoring.kappa.sq", side_effect=range(100)):
            with self.assertRaises(EuclidianDistanceError):
                kappa.sqm()

# ---------------------------------------------------------------------------


class TestUBPA(unittest.TestCase):
    """The number of occurrences of the delta values, and what is printed."""

    def test_intervals(self):
        """A value which is a multiple of the step is in the interval it starts."""
        for step in (0.01, 0.005, 0.02):
            for i in range(1, 60):
                neg, pos = ubpa([i * step], "Duration", io.StringIO(), step=step)
                self.assertEqual((list(), [0] * i + [1]), (neg, pos))
                neg, pos = ubpa([-round(i * step, 6)], "Duration", io.StringIO(), step=step)
                self.assertEqual(([0] * i + [1], list()), (neg, pos))

    # -----------------------------------------------------------------------

    def test_occurrences(self):
        vector = [0., 0.002, 0.009, 0.011, -0.001, -0.025, -0.029, 0.5]
        neg, pos = ubpa(vector, "Duration", io.StringIO(), step=0.01)
        self.assertEqual([2, 0, 2], neg)
        self.assertEqual([2, 1] + [0] * 48 + [1], pos)

    # -----------------------------------------------------------------------

    def test_printed(self):
        fp = io.StringIO()
        ubpa([0.002, 0.009, 0.011, -0.001, -0.025, 0.03, 0.04, -0.05], "Duration", fp)
        self.assertEqual(["|--------------------------------------------| ",
                          "|      Unit Boundary Positioning Accuracy    | ",
                          "|            Delta=T(hyp)-T(ref)             | ",
                          "|--------------------------------------------| "], fp.getvalue().split("\n")[:4])
        lines = [line.strip("| ") for line in fp.getvalue().split("\n") if "Delta-" in line or "%" in line]
        self.assertEqual(["Delta-Duration < -0.040: 0 (0.00%)",
                          "Delta-Duration < -0.030: 1 (12.50%)",
                          "Delta-Duration < -0.020: 0 (0.00%)",
                          "Delta-Duration < -0.010: 1 (12.50%)",
                          "Delta-Duration < +0.010: 2 (25.00%)",
                          "Delta-Duration < +0.020: 1 (12.50%)",
                          "Delta-Duration < +0.030: 0 (0.00%)",
                          "Delta-Duration < +0.040: 1 (12.50%)",
                          "UBPA: 75.00% (6/8)",
                          "95% CI: [44.99%, 105.01%]"], lines)

    # -----------------------------------------------------------------------

    def test_delta_max(self):
        fp = io.StringIO()
        ubpa([0.002, 0.011, -0.001, -0.025], "Start", fp, delta_max=0.02, step=0.02)
        printed = fp.getvalue()
        self.assertIn("Delta-Start < -0.020: 1 (25.00%)", printed)
        self.assertIn("Delta-Start < +0.020: 2 (50.00%)", printed)
        self.assertNotIn("0.040", printed)
        self.assertIn("UBPA: 75.00% (3/4)", printed)

    # -----------------------------------------------------------------------

    def test_empty(self):
        fp = io.StringIO()
        with self.assertRaises(EmptyError):
            ubpa(list(), "Duration", fp)
        self.assertEqual("", fp.getvalue())
