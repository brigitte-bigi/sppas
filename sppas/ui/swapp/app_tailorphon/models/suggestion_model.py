"""
:filename: sppas.ui.swapp.app_tailorphon.models.suggestion_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Suggestion of the Tailorphon application.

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

# ---------------------------------------------------------------------------


class swappSuggestionModel:
    """Suggest pronunciations for a token the dictionary does not contain.

    It is the place of the actions which phonetize an unknown token from the
    entries of the dictionary, with sppasPhonUnk, and which add it with the
    pronunciations the user keeps.

    None of these actions is available yet: each method raises
    NotImplementedError.

    """

    def suggest(self, token) -> None:
        """Obtain suggested pronunciations for a token the dictionary does not contain.

        :param token: The token
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def add_token(self, token, pronunciations) -> None:
        """Add the token, with the pronunciations the user keeps, or with their own.

        The pronunciations the user keeps are among the suggested ones.

        :param token: The token
        :param pronunciations: The pronunciations the user keeps, or their own
        :raises: NotImplementedError

        """
        raise NotImplementedError
