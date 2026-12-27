"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_enumeration.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: An enumerated type of the Tailorphon application.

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

from sppas.core.coreutils import sppasKeyError

# ---------------------------------------------------------------------------


class swappEnumeration:
    """The names of an enumerated type, in their order, each with its text.

    Each type derives from this class, and gives it its names. No name can be
    added, nor changed.

    """

    def __init__(self, texts: dict):
        """Create an enumerated type.

        :param texts: (dict) key=name, value=what the page says for it

        """
        self.__texts = dict(texts)

    # -----------------------------------------------------------------------

    def get_names(self) -> list:
        """Return the names of the type, in their order (list of str)."""
        return list(self.__texts)

    # -----------------------------------------------------------------------

    def get_text(self, name: str) -> str:
        """Return what the page says for a name.

        :param name: (str) A name of the type
        :raises: sppasKeyError: Unknown name
        :return: (str)

        """
        if name not in self.__texts:
            raise sppasKeyError(self.__class__.__name__, name)

        return self.__texts[name]

    # -----------------------------------------------------------------------

    def __contains__(self, name: str) -> bool:
        """Return True if a name is one of the type."""
        return name in self.__texts

    # -----------------------------------------------------------------------

    def __iter__(self):
        """Browse the names of the type, in their order."""
        return iter(self.get_names())
