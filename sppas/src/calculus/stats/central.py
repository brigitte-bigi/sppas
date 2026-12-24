# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.calculus.stats.central.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A collection of basic statistical functions for python.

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
import math
import functools

# ---------------------------------------------------------------------------


def fsum(items: list) -> float:
    """Estimate the sum of a list of data values.

    :param items: (list) list of data values
    :return: (float)

    """
    return math.fsum(items)

# ---------------------------------------------------------------------------


def fmult(items: list) -> float:
    """Estimate the product of a list of data values.

    :param items: (list) list of data values
    :raises: TypeError: The list is empty
    :return: (float)

    """
    return functools.reduce(lambda x, y: x*y, items)

# ---------------------------------------------------------------------------


def fgeometricmean(items: list) -> float:
    """Calculate the geometric mean of the data values.

    n-th root of (x1 * x2 * ... * xn).

    :param items: (list) list of data values
    :raises: ValueError: A data value is negative
    :return: (float)

    """
    if len(items) == 0:
        return 0.

    if min(items) < 0:
        raise ValueError("The geometric mean of negative values is not defined.")

    one_over_n = 1./len(items)
    m = 1.
    for item in items:
        m = m * pow(item, one_over_n)

    return m

# ---------------------------------------------------------------------------


def fharmonicmean(items: list) -> float:
    """Calculate the harmonic mean of the data values.

    n / (1/x1 + 1/x2 + ... + 1/xn), or 0 if one of the values is 0.

    :param items: (list) list of data values
    :return: (float)

    """
    if len(items) == 0:
        return 0.

    if 0 in items:
        return 0.

    # sum of the 1/xi values
    s = 0.
    for item in items:
        s += 1./item

    return float(len(items)) / s

# ---------------------------------------------------------------------------


def fmean(items: list) -> float:
    """Calculate the arithmetic mean of the data values.

    sum(items)/len(items)

    :param items: (list) list of data values
    :return: (float)

    """
    if len(items) == 0:
        return 0.

    # Without rounding error, for the deviations from the mean to be 0
    minimum = min(items)
    if minimum == max(items):
        return float(minimum)

    return fsum(items) / float(len(items))

# ---------------------------------------------------------------------------


def fmedian(items: list) -> float:
    """Calculate the 'middle' score of the data values.

    If there is an even number of scores, the mean of the 2 middle scores
    is returned.

    :param items: (list) list of data values
    :return: (float)

    """
    if len(items) == 0:
        return 0.

    newlist = sorted(items)
    middle = int(len(items) / 2)
    if len(items) % 2 == 1:
        return newlist[middle]

    return float(newlist[middle] + newlist[middle-1]) / 2.

# ---------------------------------------------------------------------------


def fmin(items: list) -> float:
    """Return the minimum of the data values.

    :param items: (list) list of data values
    :return: (float)

    """
    if len(items) == 0:
        return 0.

    return min(items)

# ---------------------------------------------------------------------------


def fmax(items: list) -> float:
    """Return the maximum of the data values.

    :param items: (list) list of data values
    :return: (float)

    """
    if len(items) == 0:
        return 0.

    return max(items)
