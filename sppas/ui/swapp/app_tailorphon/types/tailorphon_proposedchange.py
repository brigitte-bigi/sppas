"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_proposedchange.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The change a form of the Tailorphon application proposes.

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


class swappProposedChange:
    """What the form of an action which changes the dictionary proposes.

    What the user wrote in it, the pronunciations of the token they can choose
    among, and the phonemes a pronunciation is written with.

    """

    def __init__(self, token: str = "", pronunciation: str = "", new_pronunciation: str = "",
                 pronunciations: tuple = ("",), variants: tuple = (), phonemes: tuple = ()):
        """Create what the form proposes.

        :param token: (str) The token
        :param pronunciation: (str) One of its pronunciations, or the one to add
        :param new_pronunciation: (str) The new pronunciation
        :param pronunciations: (tuple of str) The pronunciations of a new token, one per field
        :param variants: (tuple of str) The pronunciations of the token
        :param phonemes: (tuple of str) The phonemes of the dictionary

        """
        self.__token = token
        self.__pronunciation = pronunciation
        self.__new_pronunciation = new_pronunciation
        self.__pronunciations = tuple(pronunciations)
        self.__variants = tuple(variants)
        self.__phonemes = tuple(phonemes)

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token (str)."""
        return self.__token

    # -----------------------------------------------------------------------

    def get_pronunciation(self) -> str:
        """Return one of the pronunciations of the token, or the one to add (str)."""
        return self.__pronunciation

    # -----------------------------------------------------------------------

    def get_new_pronunciation(self) -> str:
        """Return the new pronunciation (str)."""
        return self.__new_pronunciation

    # -----------------------------------------------------------------------

    def get_pronunciations(self) -> tuple:
        """Return the pronunciations of a new token, one per field (tuple of str)."""
        return self.__pronunciations

    # -----------------------------------------------------------------------

    def get_variants(self) -> tuple:
        """Return the pronunciations of the token (tuple of str)."""
        return self.__variants

    # -----------------------------------------------------------------------

    def get_phonemes(self) -> tuple:
        """Return the phonemes of the dictionary (tuple of str)."""
        return self.__phonemes

    # -----------------------------------------------------------------------

    def has_same_choices(self, other: swappProposedChange) -> bool:
        """Return True if the user can choose among the same pronunciations and phonemes.

        :param other: (swappProposedChange) What the form proposes at another moment
        :return: (bool)

        """
        return self.__variants == other.get_variants() and self.__phonemes == other.get_phonemes()
