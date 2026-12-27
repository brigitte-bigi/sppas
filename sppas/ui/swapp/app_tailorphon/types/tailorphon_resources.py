"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_resources.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What SPPAS provides to the Tailorphon application.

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

class swappResources:
    """What SPPAS and this machine provide to open, import or create."""

    def __init__(self, languages: list, fillers: bool, phonemes: bool, file_chooser: bool):
        """Create what is provided.

        :param languages: (list of str) The languages SPPAS provides a dictionary for
        :param fillers: (bool) SPPAS provides its fillers
        :param phonemes: (bool) SPPAS provides the phonemes
        :param file_chooser: (bool) The user can choose a file in a window of this machine

        """
        self.__languages = list(languages)
        self.__fillers = fillers
        self.__phonemes = phonemes
        self.__file_chooser = file_chooser

    # -----------------------------------------------------------------------

    def get_languages(self) -> list:
        """Return the languages SPPAS provides a dictionary for (list of str)."""
        return list(self.__languages)

    # -----------------------------------------------------------------------

    def has_fillers(self) -> bool:
        """Return True if SPPAS provides its fillers (bool)."""
        return self.__fillers

    # -----------------------------------------------------------------------

    def has_phonemes(self) -> bool:
        """Return True if SPPAS provides the phonemes (bool)."""
        return self.__phonemes

    # -----------------------------------------------------------------------

    def has_file_chooser(self) -> bool:
        """Return True if the user can choose a file in a window of this machine (bool)."""
        return self.__file_chooser
