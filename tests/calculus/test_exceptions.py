# -*- coding:utf-8 -*-
"""
:filename: tests.calculus.test_exceptions.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Tests for the exceptions of calculus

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

from sppas.src.calculus import calculusexc

# ---------------------------------------------------------------------------


class TestCalculusExceptions(unittest.TestCase):

    # name of the exception, its parent, its number, its parameters
    EXCEPTIONS = (
        ("VectorsError", Exception, 3010, ()),
        ("ProbabilityError", Exception, 3015, (1.5,)),
        ("SumProbabilityError", Exception, 3016, (0.75,)),
        ("EuclidianDistanceError", ValueError, 3025, ()),
        ("EmptyError", Exception, 3030, ()),
        ("InsideIntervalError", ValueError, 3040, (0.5, 0.01, 0.1))
    )

    def test_messages(self):
        for name, parent, number, params in self.EXCEPTIONS:
            with self.subTest(name=name):
                with self.assertRaises(parent) as e:
                    raise getattr(calculusexc, name)(*params)
                message = str(e.exception)
                self.assertIn(":ERROR {:d}: ".format(number), message)
                self.assertGreater(len(message), 30)
                self.assertNotIn("{", message)
                for param in params:
                    self.assertIn(str(param), message)

    # -----------------------------------------------------------------------

    def test_without_value(self):
        for name in ("ProbabilityError", "SumProbabilityError"):
            message = str(getattr(calculusexc, name)())
            self.assertIn(":ERROR 301", message)
            self.assertNotIn("value}", message)
            self.assertNotIn("None", message)
