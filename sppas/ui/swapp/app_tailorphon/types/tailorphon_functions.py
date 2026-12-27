"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_functions.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The functions of the criteria of the Tailorphon application.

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

from sppas.src.filters import sppasStringComparator
from sppas.ui import _

from .tailorphon_enumeration import swappEnumeration

# ---------------------------------------------------------------------------


class swappFunctions(swappEnumeration):
    """The functions a criterion compares with, in words.

    The ones of sppasStringComparator compare texts. The others compare the
    numbers of a frequency.

    """

    def __init__(self):
        """Create the names of the functions."""
        super(swappFunctions, self).__init__({
            "exact": _("is exactly"),
            "iexact": _("is exactly, case-insensitive"),
            "startswith": _("starts with"),
            "istartswith": _("starts with, case-insensitive"),
            "endswith": _("ends with"),
            "iendswith": _("ends with, case-insensitive"),
            "contains": _("contains"),
            "icontains": _("contains, case-insensitive"),
            "regexp": _("matches the regular expression"),
            "equal": _("is equal to"),
            "gt": _("is greater than"),
            "lt": _("is lower than")
        })

    # -----------------------------------------------------------------------

    def get_compared(self) -> list:
        """Return the functions which compare a text (list of str)."""
        _names = sppasStringComparator().get_function_names()

        return [_name for _name in self if _name in _names]
