# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.calculus.stats.variability.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: variance estimators.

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

from .central import fmean
from .central import fsum

# ----------------------------------------------------------------------------


def lunbiasedvariance(items: list) -> float:
    """Calculate the unbiased sample variance of the data values, for a sample.

    It means that the estimation is using N-1 for the denominator.
    The variance is a measure of dispersion near the mean.

    :param items: (list) list of data values
    :return: (float)

    """
    if len(items) < 2:
        return 0.
    mn = fmean(items)

    return fsum(pow(i-mn, 2) for i in items) / (len(items)-1)

# ----------------------------------------------------------------------------


def lvariance(items: list) -> float:
    """Calculate the variance of the data values, for a population.

    It means that the estimation is using N for the denominator.
    The variance is a measure of dispersion near the mean.

    :param items: (list) list of data values
    :return: (float)

    """
    if len(items) < 2:
        return 0.
    mn = fmean(items)

    return fsum(pow(i-mn, 2) for i in items) / (len(items))

# ----------------------------------------------------------------------------


def lunbiasedcovariance(vectors: list) -> list:
    """Calculate the covariance matrix of the data vectors, for a sample.

    It means that the estimation is using N-1 for the denominator, like the
    lunbiasedvariance function does. Each vector is an observation and all of
    them must have the same number of values.

    :param vectors: (list) list of lists of data values
    :raises: ValueError: Vectors are not all of the same dimension
    :return: (list) 2D list of float values

    """
    if len(vectors) < 2:
        return list()

    # The sum of the products is the one of the population covariance, only
    # the denominator differs: N-1 instead of N.
    _ratio = float(len(vectors)) / float(len(vectors) - 1)

    _matrix = list()
    for row in lcovariance(vectors):
        _matrix.append([value * _ratio for value in row])

    return _matrix

# ----------------------------------------------------------------------------


def lcovariance(vectors: list) -> list:
    """Calculate the covariance matrix of the data vectors, for a population.

    It means that the estimation is using N for the denominator, like the
    lvariance function does. Each vector is an observation and all of them
    must have the same number of values, i.e. the dimension of the space.
    The value at row i and column j of the returned matrix is the covariance
    of the dimensions i and j.

    :param vectors: (list) list of lists of data values
    :raises: ValueError: Vectors are not all of the same dimension
    :return: (list) 2D list of float values

    """
    if len(vectors) < 2:
        return list()

    _dimension = len(vectors[0])
    for vector in vectors:
        if len(vector) != _dimension:
            raise ValueError("Expected vectors of dimension {:d}. Got {:d} instead."
                             "".format(_dimension, len(vector)))

    _means = [fmean([vector[i] for vector in vectors]) for i in range(_dimension)]

    _matrix = list()
    for i in range(_dimension):
        _row = list()
        for j in range(_dimension):
            _row.append(fsum((v[i]-_means[i]) * (v[j]-_means[j]) for v in vectors) / len(vectors))
        _matrix.append(_row)

    return _matrix

# ----------------------------------------------------------------------------


def lunbiasedstdev(items: list) -> float:
    """Calculate the standard deviation of the data values, for a sample.

    The standard deviation is the positive square root of the variance.

    :param items: (list) list of data values
    :return: (float)

    """
    if len(items) < 2:
        return 0.

    return math.sqrt(lunbiasedvariance(items))

# ----------------------------------------------------------------------------


def lstdev(items: list) -> float:
    """Calculate the standard deviation of the data values, for a population.

    The standard deviation is the positive square root of the variance.

    :param items: (list) list of data values
    :return: (float)

    """
    if len(items) < 2:
        return 0.

    return math.sqrt(lvariance(items))

# ----------------------------------------------------------------------------


def lsterr(items: list) -> float:
    """Calculate the standard error of the data values.

    :param items: (list) list of data values
    :raises: ZeroDivisionError: There is no data value
    :return: (float)

    """
    return lstdev(items) / float(math.sqrt(len(items)))

# ----------------------------------------------------------------------------


def lz(items: list, score: float) -> float:
    """Calculate the z-score for a given input score.

    given that score and the data values from which that score came.

    The z-score determines the relative location of a data value.

    :param items: (list) list of data values
    :param score: (float) a score of any items
    :raises: ZeroDivisionError: The data values are all the same
    :return: (float)

    """
    if len(items) < 2:
        return 0.

    return (score - fmean(items)) / lstdev(items)

# ----------------------------------------------------------------------------


def lzs(items: list) -> list:
    """Calculate a list of z-scores, one for each score in the data values.

    :param items: (list) list of data values
    :raises: ZeroDivisionError: The data values are all the same
    :return: (list)

    """
    # The mean and the standard deviation are estimated only once
    if len(items) < 2:
        return [0.] * len(items)

    mean = fmean(items)
    stdev = lstdev(items)
    return [(i - mean) / stdev for i in items]

# ----------------------------------------------------------------------------


def rPVI(items: list) -> float:
    """Calculate the Raw Pairwise Variability Index.

    :param items: (list) list of data values
    :return: (float)

    """
    if len(items) < 2:
        return 0.
    n = len(items) - 1
    sumd = fsum([math.fabs(items[i]-items[i+1]) for i in range(n)])

    return sumd / n

# ----------------------------------------------------------------------------


def nPVI(items: list) -> float:
    """Calculate the Normalized Pairwise Variability Index.

    :param items: (list) list of data values
    :raises: ZeroDivisionError: The sum of two consecutive values is 0
    :raises: ZeroDivisionError: The sum of two successive values is 0
    :return: (float)

    """
    if len(items) < 2:
        return 0.
    n = len(items) - 1
    sumd = 0.
    for i in range(n):
        d1 = items[i]
        d2 = items[i+1]
        # two equal values do not contribute, even if both are zero
        delta = math.fabs(d1 - d2)
        meand = (d1 + d2) / 2.
        sumd += delta / meand

    return 100. * sumd / n
