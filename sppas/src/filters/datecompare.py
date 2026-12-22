# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.filters.datecompare.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Comparator system for dates.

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
import datetime

from sppas.core.coreutils import sppasTypeError

from .basecompare import sppasBaseComparator

# ---------------------------------------------------------------------------


class sppasDatetimeComparator(sppasBaseComparator):
    """Comparison methods for datetime.date or datetime.datetime objects.

    It extends the sppasBaseComparator() and includes methods to check equality,
    less than, less than or equal to, greater than, and greater than or equal
    to between two datetime objects.
    It also includes error handling for type mismatches.

    :example:
    >>> import datetime
    >>> tc = sppasDatetimeComparator()
    >>> tc.equal(datetime.date(2024, 3, 12), datetime.date(2024, 3, 12))
    True
    >>> tc.get('equal')(datetime.date(2024, 3, 12), datetime.date(2024, 3, 12))
    True

    """

    def __init__(self):
        """Create a sppasDatetimeComparator instance.

        """
        super().__init__()

        # The methods and their corresponding functions on dates
        self._methods['equal'] = sppasDatetimeComparator.equal
        self._methods['le'] = sppasDatetimeComparator.le
        self._methods['lt'] = sppasDatetimeComparator.lt
        self._methods['ge'] = sppasDatetimeComparator.ge
        self._methods['gt'] = sppasDatetimeComparator.gt
        self._methods['before'] = sppasDatetimeComparator.le
        self._methods['after'] = sppasDatetimeComparator.ge

    # -----------------------------------------------------------------------

    @staticmethod
    def _check_date(d: datetime) -> None:
        """Raise sppasTypeError if not a datetime.date or datetime.datetime object.

        :param d: (datetime) A date to be checked
        :raises: sppasTypeError: d is not of the expected type

        """
        if isinstance(d, (datetime.date, datetime.datetime)) is False:
            raise sppasTypeError(type(d), "datetime")

    # -----------------------------------------------------------------------

    @staticmethod
    def _check_timezones(d1: datetime, d2: datetime) -> None:
        """Raise sppasTypeError if only one of the datetimes has a timezone.

        A datetime.date has no timezone: nothing is checked.

        :param d1: (datetime) A date to be checked
        :param d2: (datetime) A date of the same type as d1
        :raises: sppasTypeError: Only one of the datetimes has a timezone

        """
        if isinstance(d1, datetime.datetime) is True:
            d1_has_timezone = d1.utcoffset() is not None
            d2_has_timezone = d2.utcoffset() is not None
            if d1_has_timezone is True and d2_has_timezone is False:
                raise sppasTypeError(d2, "datetime with a timezone")
            if d1_has_timezone is False and d2_has_timezone is True:
                raise sppasTypeError(d2, "datetime without timezone")

    # -----------------------------------------------------------------------

    @staticmethod
    def equal(d1: datetime, d2: datetime) -> bool:
        """Test if two datetime are equal to each other.

        :param d1: (datetime) Datetime to compare.
        :param d2: (datetime) Datetime to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasTypeError: Inconsistent types

        """
        sppasDatetimeComparator._check_date(d1)
        sppasDatetimeComparator._check_date(d2)
        if type(d1) is type(d2):
            return d1 == d2
        else:
            raise sppasTypeError(type(d2), str(type(d1)))

    # -----------------------------------------------------------------------

    @staticmethod
    def lt(d1: datetime, d2: datetime) -> bool:
        """Test if the first datetime is before the second datetime.

        :param d1: (datetime) Datetime to compare.
        :param d2: (datetime) Datetime to be compared with.
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasTypeError: Inconsistent types
        :return: (bool)

        """
        sppasDatetimeComparator._check_date(d1)
        sppasDatetimeComparator._check_date(d2)
        if type(d1) is type(d2):
            sppasDatetimeComparator._check_timezones(d1, d2)
            return d1 < d2
        else:
            raise sppasTypeError(type(d2), str(type(d1)))

    # -----------------------------------------------------------------------

    @staticmethod
    def le(d1: datetime, d2: datetime) -> bool:
        """Test if the first datetime is before or equal to the second datetime.

        :param d1: (datetime) Datetime to compare.
        :param d2: (datetime) Datetime to be compared with.
        :return: (bool)
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasTypeError: Inconsistent types

        """
        sppasDatetimeComparator._check_date(d1)
        sppasDatetimeComparator._check_date(d2)
        if type(d1) is type(d2):
            sppasDatetimeComparator._check_timezones(d1, d2)
            return d1 <= d2
        else:
            raise sppasTypeError(type(d2), str(type(d1)))

    # -----------------------------------------------------------------------

    @staticmethod
    def gt(d1: datetime, d2: datetime) -> bool:
        """Test if the first datetime is after the second datetime.

        :param d1: (datetime) Datetime to compare.
        :param d2: (datetime) Datetime to be compared with.
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasTypeError: Inconsistent types
        :return: (bool)

        """
        sppasDatetimeComparator._check_date(d1)
        sppasDatetimeComparator._check_date(d2)
        if type(d1) is type(d2):
            sppasDatetimeComparator._check_timezones(d1, d2)
            return d1 > d2
        else:
            raise sppasTypeError(type(d2), str(type(d1)))

    # -----------------------------------------------------------------------

    @staticmethod
    def ge(d1: datetime, d2: datetime) -> bool:
        """Test if the first datetime is after or equal to the second datetime.

        :param d1: (datetime) Datetime to compare.
        :param d2: (datetime) Datetime to be compared with.
        :raises: sppasTypeError: invalid given parameter.
        :raises: sppasTypeError: Inconsistent types
        :return: (bool)

        """
        sppasDatetimeComparator._check_date(d1)
        sppasDatetimeComparator._check_date(d2)
        if type(d1) is type(d2):
            sppasDatetimeComparator._check_timezones(d1, d2)
            return d1 >= d2
        else:
            raise sppasTypeError(type(d2), str(type(d1)))
