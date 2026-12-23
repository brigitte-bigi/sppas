# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.anndata.annlocation.durationcompare.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Comparison methods for durations, used by the filter system.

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

    Copyright (C) 2011-2021  Brigitte Bigi, CNRS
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

from sppas.src.utils.datatype import sppasType
from sppas.src.filters import sppasBaseComparator

from ...anndataexc import AnnDataTypeError

from .duration import sppasDuration

# ---------------------------------------------------------------------------


class sppasDurationCompare(sppasBaseComparator):
    """Comparison methods for sppasDuration.

    """

    def __init__(self):
        """Create a sppasDurationCompare instance."""
        super(sppasDurationCompare, self).__init__()

        self._methods['eq'] = sppasDurationCompare.eq
        self._methods['ne'] = sppasDurationCompare.ne
        self._methods['gt'] = sppasDurationCompare.gt
        self._methods['lt'] = sppasDurationCompare.lt
        self._methods['le'] = sppasDurationCompare.le
        self._methods['ge'] = sppasDurationCompare.ge

    # -----------------------------------------------------------------------

    @staticmethod
    def eq(duration, x):
        """Return True if duration is equal to x.

        :param duration: (sppasDuration)
        :param x: (int, float)
        :returns: (bool)

        """
        if isinstance(duration, sppasDuration) is False:
            raise AnnDataTypeError(duration, "sppasDuration")
        if (sppasType().is_number(x) or
                isinstance(x, sppasDuration)) is False:
            raise AnnDataTypeError(x, "int/float/sppasDuration")

        if isinstance(x, sppasDuration) is False:
            x = sppasDurationCompare._fix_number(x)

        return duration == x

    # -----------------------------------------------------------------------

    @staticmethod
    def ne(duration, x):
        """Return True if duration is different to x.

        :param duration: (sppasDuration)
        :param x: (int, float)
        :returns: (bool)

        """
        if isinstance(duration, sppasDuration) is False:
            raise AnnDataTypeError(duration, "sppasDuration")
        if (sppasType().is_number(x) or
                isinstance(x, sppasDuration)) is False:
            raise AnnDataTypeError(x, "int/float/sppasDuration")

        if isinstance(x, sppasDuration) is False:
            x = sppasDurationCompare._fix_number(x)

        return duration != x

    # -----------------------------------------------------------------------

    @staticmethod
    def gt(duration, x):
        """Return True if duration is greater than x.

        :param duration: (sppasDuration)
        :param x: (int, float)
        :returns: (bool)

        """
        if isinstance(duration, sppasDuration) is False:
            raise AnnDataTypeError(duration, "sppasDuration")
        if (sppasType().is_number(x) or
                isinstance(x, sppasDuration)) is False:
            raise AnnDataTypeError(x, "int/float/sppasDuration")

        if isinstance(x, sppasDuration) is False:
            x = sppasDurationCompare._fix_number(x)

        return duration > x

    # -----------------------------------------------------------------------

    @staticmethod
    def lt(duration, x):
        """Return True if duration is lower than x.

        :param duration: (sppasDuration)
        :param x: (int, float)
        :returns: (bool)

        """
        if isinstance(duration, sppasDuration) is False:
            raise AnnDataTypeError(duration, "sppasDuration")
        if (sppasType().is_number(x) or isinstance(x, sppasDuration)) is False:
            raise AnnDataTypeError(x, "int/float/sppasDuration")

        if isinstance(x, sppasDuration) is False:
            x = sppasDurationCompare._fix_number(x)

        return duration < x

    # -----------------------------------------------------------------------

    @staticmethod
    def ge(duration, x):
        """Return True if duration is greater or equal than x.

        :param duration: (sppasDuration)
        :param x: (int, float)
        :returns: (bool)

        """
        if isinstance(duration, sppasDuration) is False:
            raise AnnDataTypeError(duration, "sppasDuration")
        if (sppasType().is_number(x) or
                isinstance(x, sppasDuration)) is False:
            raise AnnDataTypeError(x, "int/float/sppasDuration")

        if isinstance(x, sppasDuration) is False:
            x = sppasDurationCompare._fix_number(x)

        return duration >= x

    # -----------------------------------------------------------------------

    @staticmethod
    def le(duration, x):
        """Return True if duration is lower or equal than x.

        :param duration: (sppasDuration)
        :param x: (int, float)
        :returns: (bool)

        """
        if isinstance(duration, sppasDuration) is False:
            raise AnnDataTypeError(duration, "sppasDuration")
        if (sppasType().is_number(x) or
                isinstance(x, sppasDuration)) is False:
            raise AnnDataTypeError(x, "int/float/sppasDuration")

        if isinstance(x, sppasDuration) is False:
            x = sppasDurationCompare._fix_number(x)

        return duration <= x
