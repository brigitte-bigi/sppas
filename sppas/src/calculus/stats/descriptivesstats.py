# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.calculus.stats.descriptivesstats.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Descriptive statistics.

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

from .central import fsum
from .central import fmin
from .central import fmax
from .central import fmean
from .central import fmedian

from .variability import lvariance
from .variability import lstdev
from .variability import lzs

from .moment import lvariation

# ----------------------------------------------------------------------------


class sppasDescriptiveStatistics(object):
    """Descriptive statistics estimator class.

    This class estimates descriptive statistics on a set of data values,
    stored in a dictionary:

        - the key is the name of the data set;
        - the value is the list of data values for this data set.

    >>> d = {'apples':[1, 2, 3, 4], 'peers':[2, 3, 3, 5]}
    >>> s = sppasDescriptiveStatistics(d)
    >>> total = s.total()
    >>> print(total)
    {'apples': 10.0, 'peers': 13.0}

    """

    def __init__(self, dict_items: dict):
        """Descriptive statistics.

        :param dict_items: (dict) key=name of the data set, value=list of data values

        """
        self._items = dict_items

    # -----------------------------------------------------------------------

    def len(self) -> dict:
        """Estimate the number of occurrences of data values.

        :return: (dict) a dictionary of tuples (key, len)

        """
        return dict((key, len(values))
                    for key, values in self._items.items())

    # -----------------------------------------------------------------------

    def total(self) -> dict:
        """Estimate the sum of data values.

        :return: (dict) a dictionary of tuples (key, total) of float values

        """
        return dict((key, fsum(values))
                    for key, values in self._items.items())

    # -----------------------------------------------------------------------

    def min(self) -> dict:
        """Estimate the minimum of data values.

        :return: (dict) a dictionary of (key, min) of float values

        """
        return dict((key, fmin(values))
                    for key, values in self._items.items())

    # -----------------------------------------------------------------------

    def max(self) -> dict:
        """Estimate the maximum of data values.

        :return: (dict) a dictionary of (key, max) of float values

        """
        return dict((key, fmax(values))
                    for key, values in self._items.items())

    # -----------------------------------------------------------------------

    def mean(self) -> dict:
        """Estimate the arithmetic mean of data values.

        :return: (dict) a dictionary of (key, mean) of float values

        """
        return dict((key, fmean(values))
                    for key, values in self._items.items())

    # -----------------------------------------------------------------------

    def median(self) -> dict:
        """Estimate the 'middle' score of the data values.

        :return: (dict) a dictionary of (key, median) of float values

        """
        return dict((key, fmedian(values))
                    for key, values in self._items.items())

    # -----------------------------------------------------------------------

    def variance(self) -> dict:
        """Estimate the variance of data values, for a population.

        :return: (dict) a dictionary of (key, variance) of float values

        """
        return dict((key, lvariance(values))
                    for key, values in self._items.items())

    # -----------------------------------------------------------------------

    def stdev(self) -> dict:
        """Estimate the standard deviation of data values, for a population.

        :return: (dict) a dictionary of (key, stddev) of float values

        """
        return dict((key, lstdev(values))
                    for key, values in self._items.items())

    # -----------------------------------------------------------------------

    def coefvariation(self) -> dict:
        """Estimate the coefficient of variation of data values.

        :return: (dict) a dictionary of (key, coefvariation) of float
        values (given as a percentage).

        """
        return dict((key, lvariation(values))
                    for key, values in self._items.items())

    # -----------------------------------------------------------------------

    def zscore(self) -> dict:
        """Estimate the z-scores of data values.

        The z-score determines the relative location of a data value.

        :return: (dict) a dictionary of (key, [z-scores]) of float values

        """
        return dict((key, lzs(values))
                    for key, values in self._items.items())
