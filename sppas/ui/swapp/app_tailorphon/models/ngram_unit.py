"""
:filename: sppas.ui.swapp.app_tailorphon.models.ngram_unit.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The unit of the n-grams of a distribution.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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

from .choice import swappChoice

# ---------------------------------------------------------------------------


class swappNgramUnit(swappChoice):
    """The unit of the n-grams of a distribution.

    Any unit but the phoneme requires that the dictionary is syllabified.

    :example:
    >>> unit = swappNgramUnit("syllables")
    >>> unit.is_phonemes()
    False

    """

    def __init__(self, chosen: str = ""):
        """Create the choice.

        :param chosen: (str) The unit, empty if nothing is chosen
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is not one of the values

        """
        self.__phonemes = "phonemes"
        self.__syllables = "syllables"
        self.__classes = "syllable classes"
        self.__structures = "syllable structures"

        _values = (self.__phonemes, self.__syllables, self.__classes, self.__structures)
        super(swappNgramUnit, self).__init__(_values, chosen)

    # -----------------------------------------------------------------------

    def is_phonemes(self) -> bool:
        """Return True if the unit is the phoneme (bool)."""
        return self.get_chosen() == self.__phonemes

    # -----------------------------------------------------------------------

    def get_syllabic(self) -> tuple:
        """Return the units which require the syllables (tuple of str)."""
        return self.__syllables, self.__classes, self.__structures

    # -----------------------------------------------------------------------

    def disable_syllabic(self) -> None:
        """Disable the units which require the syllables: the dictionary has none."""
        for _value in self.get_syllabic():
            self.disable(_value)
