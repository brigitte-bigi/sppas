# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.utils.datatype.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Data types for SPPAS.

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
import re
import time
import unicodedata
from collections.abc import Mapping

from .utilsexc import UtilsDataTypeError

# ---------------------------------------------------------------------------


class bidict(dict):
    """A simple bidirectional dictionary.

    Implements a 1:1 dictionary.
    It implies that two keys can't have the same value: when a pair is added,
    it replaces the pair of its key and the one of its value.

    >>> relation = bidict()
    >>> relation['Alice'] = 'Bob'
    >>> print(relation['Bob'])
    >>> 'Alice'
    >>> print(relation['Alice'])
    >>> 'Bob'

    """

    def __init__(self, *args, **kwargs):
        """Create a bidict instance, with the same parameters as a dict.

        :param args: (any) The pairs: a dictionary, or a list of tuples
        :param kwargs: (any) Other pairs

        """
        super(bidict, self).__init__()
        self.update(*args, **kwargs)

    # -----------------------------------------------------------------------

    def update(self, *args, **kwargs) -> None:
        """Add pairs, with the same parameters as the ones of a dict.

        :param args: (any) The pairs: a dictionary, or a list of tuples
        :param kwargs: (any) Other pairs

        """
        pairs = dict(*args, **kwargs)
        for key in pairs:
            self[key] = pairs[key]

    # -----------------------------------------------------------------------

    def setdefault(self, key, default=None):
        """Return the value of a key, which is added if it is missing.

        :param key: (any) The key to search for
        :param default: (any) The value of the key if it is missing
        :return: (any) The value of the key

        """
        if key not in self:
            self[key] = default

        return self[key]

    # -----------------------------------------------------------------------

    def pop(self, key, *args):
        """Remove a key and its value, in both directions.

        :param key: (any) The key to remove
        :param args: (any) The value to return if the key is missing
        :raises: KeyError: The key is missing, and no value is given to be returned
        :return: (any) The value of the key

        """
        if key not in self:
            return super(bidict, self).pop(key, *args)

        value = self[key]
        del self[key]
        return value

    # -----------------------------------------------------------------------

    def popitem(self) -> tuple:
        """Remove the last key and its value, in both directions.

        :raises: KeyError: The dictionary is empty
        :return: (tuple) The key and its value

        """
        key, value = super(bidict, self).popitem()
        if value in self:
            super(bidict, self).__delitem__(value)

        return key, value

    # -----------------------------------------------------------------------

    def copy(self) -> bidict:
        """Return a copy of the bidirectional dictionary.

        :return: (bidict)

        """
        return bidict(self)

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __setitem__(self, key, value):
        # Both must be able to be a key. If it is not the case, an error is raised before anything changes.
        if value in self:
            del self[value]
        if key in self:
            del self[key]
        super(bidict, self).__setitem__(key, value)
        super(bidict, self).__setitem__(value, key)

    # -----------------------------------------------------------------------

    def __delitem__(self, key):
        value = self[key]
        super(bidict, self).__delitem__(key)
        # A key which is its own value is already deleted.
        if value in self:
            super(bidict, self).__delitem__(value)

    # -----------------------------------------------------------------------

    def __ior__(self, other):
        self.update(other)
        return self

# ---------------------------------------------------------------------------


class sppasTime(object):
    """Utility class to represent date time with a string.

    How SPPAS works with the date...

    """

    # The only format of a date time.
    __FORMAT = re.compile("[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}[+-][0-9]{2}:[0-9]{2}")

    # -----------------------------------------------------------------------

    def __init__(self, now: str | None = None):
        """Create a sppasTime() instance.

        Given time must be formatted exactly like:
        '%Y-%m-%dT%H:%M:%S{:0=+3d}:{:0=2d}'

        :param now: (str|None) String representing a time, or None for the current one
        :raises: UtilsDataTypeError: The given time has not the expected format

        :Example:

        >>> p = sppasTime('2018-04-09T15:00:37+02:00')
        >>> p.now
        >>> '2018-04-09T15:00:37+02:00'
        >>> p.gmt
        >>> '+02:00'

        """
        # Fix now
        if now is None:
            ctz = -time.altzone if time.localtime(time.time()).tm_isdst and \
                                   time.daylight else -time.timezone
            sign = "-" if ctz < 0 else "+"
            minutes = abs(ctz) // 60
            self.now = time.strftime('%Y-%m-%dT%H:%M:%S{:s}{:0=2d}:{:0=2d}'
                                     '').format(sign, minutes // 60, minutes % 60)
        else:
            self.now = now

        # Fix other members from now
        if isinstance(self.now, str) is False or sppasTime.__FORMAT.fullmatch(self.now) is None:
            raise UtilsDataTypeError("sppasTime(now)",
                                     "%Y-%m-%dT%H:%M:%S{:0=+3d}:{:0=2d}", now)

        self.year = self.now.split('T')[0].split('-')[0]
        self.month = self.now.split('T')[0].split('-')[1]
        self.day = self.now.split('T')[0].split('-')[2]
        self.hours = self.now.split('T')[1].split(':')[0]
        self.min = self.now.split('T')[1].split(':')[1]
        self.sec = self.now[-8:-6]
        self.gmt = self.now[-6:]

# ---------------------------------------------------------------------------


class sppasType(object):
    """Utility class to check data type.

    """

    @staticmethod
    def is_bool(entry) -> bool:
        """Check if the entry is boolean, or the string of a boolean.

        :param entry: (any)
        :return: (bool)

        """
        return str(entry) in ['True', 'False']

    # -----------------------------------------------------------------------

    @staticmethod
    def is_number(entry) -> bool:
        """Check if the entry is numeric, or the string of a number.

        :param entry: (any)
        :return: (bool)

        """
        try:
            float(entry)
            return True
        except OverflowError:
            # An integer which is too large to be a float
            return True
        except (TypeError, ValueError):
            pass

        try:
            unicodedata.numeric(entry)
            return True
        except (TypeError, ValueError):
            pass

        return False

    # -----------------------------------------------------------------------

    @staticmethod
    def is_dict(entry) -> bool:
        """Check if the entry is of any type of dictionary.

        :param entry: (any)
        :return: (bool)

        """
        return isinstance(entry, Mapping)
