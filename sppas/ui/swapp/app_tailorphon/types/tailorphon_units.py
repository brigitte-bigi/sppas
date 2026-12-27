"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_units.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The units of a distribution of the Tailorphon application.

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

from sppas.core.coreutils import sppasValueError
from sppas.ui import _

from .tailorphon_enumeration import swappEnumeration

# ---------------------------------------------------------------------------


class swappUnits(swappEnumeration):
    """The units of the n-grams of a distribution."""

    PHONEMES = "phonemes"
    SYLLABLES = "syllables"
    CLASSES = "syllable classes"
    STRUCTURES = "syllable structures"

    def __init__(self):
        """Create the names of the units."""
        super(swappUnits, self).__init__({
            swappUnits.PHONEMES: _("phonemes"),
            swappUnits.SYLLABLES: _("syllables"),
            swappUnits.CLASSES: _("syllable classes"),
            swappUnits.STRUCTURES: _("syllable structures")
        })

    # -----------------------------------------------------------------------

    def requires_syllables(self, name: str) -> bool:
        """Return True if a unit requires that the dictionary is syllabified.

        :param name: (str) A unit
        :raises: sppasValueError: Unknown unit
        :return: (bool)

        """
        if name not in self:
            raise sppasValueError("unit", name)

        return name != swappUnits.PHONEMES

    # -----------------------------------------------------------------------

    def get_relevant(self, syllabified: bool) -> list:
        """Return the units a distribution can be computed over.

        :param syllabified: (bool) The dictionary has its syllables
        :return: (list of str)

        """
        return [_name for _name in self if syllabified is True or self.requires_syllables(_name) is False]
