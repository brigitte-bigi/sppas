"""
:filename: sppas.ui.swapp.app_tailorphon.models.columns.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The names of the columns of the Tailorphon application.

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

from sppas.ui.swapp.swapp_base.swapp_names import swappBaseNames

# ---------------------------------------------------------------------------


class swappColumns(swappBaseNames):
    """Representation of the non-modifiable names of the columns of Tailorphon.

    A column is something known of a pronunciation: its token, its syllables, or
    a phonetic feature of its phonemes, for example. A criterion bears on a
    column, and the page transmits its name.

    These names are not shown to the user: the text of each one is a message.

    :example:
    >>> columns = swappColumns()
    >>> columns.token
    "token"

    """

    def __init__(self):
        """Create the names of the columns."""
        super().__init__(
            token="token",
            pronunciation="pronunciation",
            syllables="syllables",
            frequency="frequency",
            ipa="ipa",
            praat="praat",
            phoneme_class="class",    # "class" is a keyword of Python
            height="height",
            backness="backness",
            roundness="roundness",
            manner="manner",
            place="place",
            phonation="phonation",
            location="location",
            position="position",
            airstream="airstream"
        )

# ---------------------------------------------------------------------------


tailorphon_columns = swappColumns()
