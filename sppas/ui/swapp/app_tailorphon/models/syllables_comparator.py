"""
:filename: sppas.ui.swapp.app_tailorphon.models.syllables_comparator.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The comparison of the syllables of a pronunciation in the Tailorphon application.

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
from functools import partial

from sppas.src.filters import sppasBaseComparator
from sppas.src.filters import sppasStringComparator

# ---------------------------------------------------------------------------


class swappSyllablesComparator(sppasBaseComparator):
    """Compare the syllables of a pronunciation with a value.

    It has the functions of sppasStringComparator, under the same names. Each one
    is applied to a list of syllables, and returns True if one of them at least
    matches the value.

    :example:
    >>> comparator = swappSyllablesComparator()
    >>> comparator.match(["p-@", "t-i"], [(comparator.get("exact"), "t-i", False)])
    True
    >>> comparator.match(["p-@", "t-i"], [(comparator.get("exact"), "t-i", True)])
    False

    """

    def __init__(self):
        """Create a swappSyllablesComparator instance."""
        super(swappSyllablesComparator, self).__init__()

        _strings = sppasStringComparator()

        # Each function on a string becomes a function on a list of strings, under the same name.
        for _name in _strings.get_function_names():
            self._methods[_name] = partial(swappSyllablesComparator.__has_syllable, _strings.get(_name))

    # -----------------------------------------------------------------------

    @staticmethod
    def __has_syllable(function, syllables: list, value: str) -> bool:
        """Return True if at least one of the syllables matches the value.

        :param function: (callable) A function of sppasStringComparator
        :param syllables: (list of str) The syllables of a pronunciation
        :param value: (str) The value to compare with
        :return: (bool)

        """
        for _syllable in syllables:
            if function(_syllable, value) is True:
                return True

        return False
