"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_columns.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The columns of the Tailorphon application.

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

from sppas.ui import _

from .tailorphon_enumeration import swappEnumeration

# ---------------------------------------------------------------------------


class swappColumns(swappEnumeration):
    """What the pronunciations of a dictionary are shown and compared with."""

    TOKEN = "token"
    PRONUNCIATION = "pronunciation"
    SYLLABLES = "syllables"

    def __init__(self):
        """Create the names of the columns."""
        super(swappColumns, self).__init__({
            swappColumns.TOKEN: _("Token"),
            swappColumns.PRONUNCIATION: _("Pronunciation"),
            swappColumns.SYLLABLES: _("Syllables"),
            "frequency": _("Frequency"),
            "ipa": _("IPA"),
            "praat": _("Praat code"),
            "class": _("Class"),
            "height": _("Height"),
            "backness": _("Backness"),
            "roundness": _("Roundness"),
            "manner": _("Manner of articulation"),
            "place": _("Place of articulation"),
            "phonation": _("Phonation"),
            "location": _("Location"),
            "position": _("Position"),
            "airstream": _("Airstream")
        })

    # -----------------------------------------------------------------------

    def get_compared(self, syllabified: bool) -> list:
        """Return the columns a criterion can bear on.

        :param syllabified: (bool) The dictionary has its syllables
        :return: (list of str)

        """
        _compared = [swappColumns.TOKEN, swappColumns.PRONUNCIATION]
        if syllabified is True:
            _compared.append(swappColumns.SYLLABLES)

        return _compared
