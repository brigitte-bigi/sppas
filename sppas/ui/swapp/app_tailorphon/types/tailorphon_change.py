"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_change.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A change of a token of the Tailorphon application.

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

# ---------------------------------------------------------------------------

MSG_IGNORED_EMPTY = _("An empty pronunciation was ignored.")
MSG_IGNORED_TWICE = _("The pronunciation \"{:s}\" was given more than once: it was added only once.")

# ---------------------------------------------------------------------------


class swappTokenChange:
    """What was changed in the dictionary, as the dictionary holds it."""

    def __init__(self, token: str, pronunciation: str = "", ignored: tuple = ()):
        """Create the change of a token.

        :param token: (str) The token which changed
        :param pronunciation: (str) The pronunciation which was added, or the new one, empty if none
        :param ignored: (tuple of str) The pronunciations which were ignored: an empty string, or the one given again

        """
        self.__token = token
        self.__pronunciation = pronunciation
        self.__ignored = tuple(ignored)

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token which changed (str)."""
        return self.__token

    # -----------------------------------------------------------------------

    def get_pronunciation(self) -> str:
        """Return the pronunciation which was added, or the new one, empty if none (str)."""
        return self.__pronunciation

    # -----------------------------------------------------------------------

    def get_ignored(self) -> tuple:
        """Return the pronunciations which were ignored (tuple of str)."""
        return self.__ignored

    # -----------------------------------------------------------------------

    def get_text(self) -> str:
        """Return what the user has to know of what was ignored, empty if nothing (str)."""
        _texts = list()
        for _pronunciation in self.__ignored:
            _text = MSG_IGNORED_EMPTY
            if len(_pronunciation) > 0:
                _text = MSG_IGNORED_TWICE.format(_pronunciation)
            if _text not in _texts:
                _texts.append(_text)

        return " ".join(_texts)
