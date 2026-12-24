# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.calculus.stats.moment.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  A collection of basic statistical functions for python.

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

from __future__ import annotations

from .central import fmean
from .variability import lstdev

# ----------------------------------------------------------------------------


def lmoment(items: list, moment: int = 1) -> float:
    """Calculate the r-th moment about the mean for a sample.

    1/n * SUM((items(i)-mean)**r)

    :param items: (list) list of data values
    :param moment: (int) the order r of the moment
    :return: (float)

    """
    if moment == 1 or len(items) == 0:
        return 0.
    mn = fmean(items)
    momentlist = [(i-mn)**moment for i in items]

    return sum(momentlist) / float(len(items))

# ---------------------------------------------------------------------------


def lvariation(items: list) -> float:
    """Calculate the coefficient of variation of data values.

    It shows the extent of variability in relation to the mean. It's a
    standardized measure of dispersion: stdev / mean and returned as a
    percentage. It is 0 if the mean is 0.

    :param items: (list) list of data values
    :return: (float)

    """
    m = float(fmean(items))
    if m == 0.:
        return 0.
    return lstdev(items) / m * 100.

# ---------------------------------------------------------------------------


def lskew(items: list) -> float:
    """Calculate the skewness of a distribution.

    The skewness represents a measure of the asymmetry: an understanding
    of the skewness of the dataset indicates whether deviations from the
    mean are going to be positive or negative. It is 0 if all the data values
    are the same.

    :param items: (list) list of data values
    :return: (float)

    """
    second = lmoment(items, 2)
    if second == 0.:
        return 0.

    return lmoment(items, 3) / pow(second, 1.5)

# ---------------------------------------------------------------------------


def lkurtosis(items: list) -> float:
    """Return the kurtosis of a distribution.

    The kurtosis represents a measure of the "peakedness": a high kurtosis
    distribution has a sharper peak and fatter tails, while a low kurtosis
    distribution has a more rounded peak and thinner tails. It is 0 if all the
    data values are the same.

    :param items: (list) list of data values
    :return: (float)

    """
    second = lmoment(items, 2)
    if second == 0.:
        return 0.

    return lmoment(items, 4) / pow(second, 2.0)
