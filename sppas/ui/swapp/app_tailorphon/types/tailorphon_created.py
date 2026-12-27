"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_created.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What a dictionary is created from in the Tailorphon application.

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

from sppas.core.coreutils import sppasKeyError
from sppas.ui import _

from .tailorphon_enumeration import swappEnumeration

# ---------------------------------------------------------------------------


class swappCreatedSources(swappEnumeration):
    """What a dictionary can be created from."""

    EMPTY = "empty"
    FILLERS = "fillers"
    LANGUAGE = "language"
    TWO_LANGUAGES = "two_languages"

    def __init__(self):
        """Create the names of what a dictionary can be created from."""
        super(swappCreatedSources, self).__init__({
            swappCreatedSources.EMPTY: _("no entry"),
            swappCreatedSources.FILLERS: _("the fillers of SPPAS"),
            swappCreatedSources.LANGUAGE: _("the entries of the dictionary of a language"),
            swappCreatedSources.TWO_LANGUAGES: _("by merging two languages")
        })

    # -----------------------------------------------------------------------

    def get_nb_languages(self, name: str) -> int:
        """Return how many dictionaries of SPPAS are required.

        :param name: (str) What the dictionary is created from
        :raises: sppasKeyError: Unknown name
        :return: (int)

        """
        if name not in self:
            raise sppasKeyError("source", name)
        if name == swappCreatedSources.TWO_LANGUAGES:
            return 2
        if name == swappCreatedSources.LANGUAGE:
            return 1

        return 0
