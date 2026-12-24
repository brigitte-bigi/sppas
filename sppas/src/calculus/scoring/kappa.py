# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.calculus.scoring.kappa.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Kappa estimator.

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

Inter-observer variation can be measured in any situation in which two or
more independent observers are evaluating the same thing. The Kappa
statistic seems the most commonly used measure of inter-rater agreement
in Computational Linguistics.

Kappa is intended to give the reader a quantitative measure of the
magnitude of agreement between observers.

"""

from __future__ import annotations
import math

from ..geometry.distances import squared_euclidian as sq
from ..calculusexc import VectorsError, EuclidianDistanceError

# ----------------------------------------------------------------------------


class sppasKappa(object):
    """Inter-observer variation estimation.

    The calculation is based on the difference between how much agreement is
    actually present (“observed” agreement) compared to how much agreement
    would be expected to be present by chance alone (“expected” agreement).

    Imagine a situation in which annotators have to answer Yes or No to
    5 questions.

        - Person "P" answered: Yes, No, No, Yes, Yes
        - Person "Q" answered: Yes, No, Yes, Yes, Yes

    This results in the following vectors of probabilities:

    >>> p = [(1., 0.), (0., 1.), (0., 1.), (1., 0.), (1., 0.)]
    >>> q = [(1., 0.), (0., 1.), (1., 0.), (1., 0.), (1., 0.)]

    The Cohen's Kappa is then evaluated as follow:

    >>> sppasKappa.check_vector(p)
    True
    >>> sppasKappa.check_vector(q)
    True
    >>> kappa = sppasKappa(p, q)
    >>> round(kappa.evaluate(), 5)
    0.54545

    """

    def __init__(self, p: list = list(), q: list = list()):
        """Create a sppasKappa instance with two lists of tuples p and q.

        >>> p=[(1., 0.), (1., 0.), (0.8, 0.2)]

        :param p: (list) a vector of tuples of float values
        :param q: (list) a vector of tuples of float values
        :raises: VectorsError: p or q is not a vector of probabilities

        """
        self._p = list()
        self._q = list()
        if len(p) > 0 and len(q) > 0:
            self.set_vectors(p, q)

    # -----------------------------------------------------------------------

    def set_vectors(self, p: list, q: list) -> None:
        """Set the vectors of probabilities to estimate the sppasKappa value.

        :param p: (list) a vector of tuples of float values
        :param q: (list) a vector of tuples of float values
        :raises: VectorsError: p or q is not a vector of probabilities

        """
        if sppasKappa.check_vector(p) is False or sppasKappa.check_vector(q) is False:
            raise VectorsError
        self._p = p
        self._q = q

    # -----------------------------------------------------------------------

    def sqv(self) -> float:
        """Estimate the squared Euclidian distance between the two vectors.

        :raises: VectorsError: p and q do not have the same length
        :return: (float)

        """
        if len(self._p) != len(self._q):
            raise VectorsError

        return sum([sq(x, y) for (x, y) in zip(self._p, self._q)])

    # -----------------------------------------------------------------------

    def sqm(self) -> tuple:
        """Estimate the squared Euclidian distances of rows and columns.

        :raises: VectorsError: p and q do not have the same length
        :raises: EuclidianDistanceError: Rows and columns have different sums
        :return: (tuple) List of distances of rows, list of distances of columns

        """
        if len(self._p) != len(self._q):
            raise VectorsError

        row = list()
        for x in self._p:
            row.append(sum(sq(x, y) for y in self._q))

        col = list()
        for y in self._q:
            col.append(sum(sq(y, x) for x in self._p))

        # The same values are added in a different order: the rounding errors differ
        if math.isclose(sum(row), sum(col), rel_tol=0.000001, abs_tol=0.000001) is False:
            raise EuclidianDistanceError

        return row, col

    # -----------------------------------------------------------------------

    def check(self) -> bool:
        """Check if the given p and q vectors are correct to be used.

        :return: (bool)

        """
        return sppasKappa.check_vector(self._p) and sppasKappa.check_vector(self._q)

    # -----------------------------------------------------------------------

    def evaluate(self) -> float:
        """Estimate the Cohen's Kappa between two lists of tuples p and q.

        The tuple size corresponds to the number of categories, each value is
        the score assigned to each category for a given sample.

        :raises: VectorsError: There is no data, or p and q do not have the same length
        :return: (float)

        """
        if len(self._p) == 0:
            raise VectorsError

        v = self.sqv() / float(len(self._p))
        row, col = self.sqm()

        r = sum(row) / float(len(self._p)**2)
        if r == 0.:
            return 1.

        return 1.0 - v/r

    # -----------------------------------------------------------------------

    @staticmethod
    def check_vector(v: list) -> bool:
        """Check if the vector is correct to be used.

        :param v: (list) a vector of tuples of probabilities
        :return: (bool)

        """
        # Must contain data!
        if v is None or len(v) == 0:
            return False

        for t in v:

            # Must contain tuples only.
            if isinstance(t, tuple) is False:
                return False

            # All tuples have the same size (more than 1).
            if len(t) != len(v[0]) or len(t) < 2:
                return False

            # Tuple values are probabilities.
            s = 0.
            for p in t:
                if p < 0. or p > 1.:
                    return False
                s += p
            s = round(s, 3)
            if s < 0.999 or s > 1.001:
                return False

        return True
