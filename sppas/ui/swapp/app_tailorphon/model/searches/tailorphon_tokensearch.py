"""
:filename: sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_tokensearch.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The base class of the searches of a token of the Tailorphon application.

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

from .tailorphon_basesearch import swappBaseSearch

# ---------------------------------------------------------------------------


class swappTokenSearch(swappBaseSearch):
    """A search which is given a token."""

    def __init__(self, token: str):
        """Create the search of a token.

        :param token: (str) The token

        """
        self._token = token

    # -----------------------------------------------------------------------

    @classmethod
    def parse(cls, given: dict) -> swappTokenSearch:
        """Override. Return the search of the given strings.

        :param given: (dict) As get_given() returns it
        :return: (swappTokenSearch)

        """
        return cls(given.get("token", ""))

    # -----------------------------------------------------------------------

    def get_given(self) -> dict:
        """Override. Return the token (dict)."""
        return {"token": self._token}

    # -----------------------------------------------------------------------

    def _get_given_texts(self) -> list:
        """Override. Return the token (list of str)."""
        return [self._token]
