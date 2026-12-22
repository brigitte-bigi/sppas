"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_verification.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Verification of the Tailorphon application.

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

from sppas.core.config import separators
from sppas.core.config import symbols
from sppas.src.resources import sppasDictPron

from .tailorphon_folder import swappModelFolder

# ---------------------------------------------------------------------------

# How many times as many phonemes as characters a suspicious pronunciation has.
FEWER = "fewer"
MORE = "more"
FAR_MORE = "far_more"

DEFAULT_THRESHOLDS = {FEWER: 0.5, MORE: 1.4, FAR_MORE: 1.8}

# ---------------------------------------------------------------------------


class swappModelVerification:
    """The domain Verification: the treatments T21 and T22.

    The lexicon of a language is the one sppasVocabulary reads.

    """

    def __init__(self, folder: swappModelFolder):
        """Create the domain Verification.

        :param folder: (swappModelFolder) The access to the folder of the session

        """
        self.__folder = folder

    # -----------------------------------------------------------------------

    def get_suspicious_pronunciations(self, thresholds: dict) -> list:
        """Find the suspicious pronunciations, according to the thresholds.

        They become what is visible of the dictionary. The fillers are not
        tokens: they are not verified.

        :param thresholds: (dict) The values of FEWER, MORE and FAR_MORE, as in DEFAULT_THRESHOLDS
        :return: (list of tuple) A token, its pronunciation, its number of phonemes, the number of characters
            of the token, and the threshold which is exceeded each

        """
        _dictionary = self.__folder.read_visible()
        _suspicious = list()
        _visible = sppasDictPron()
        for _entry in _dictionary:
            if _entry in symbols.ortho:
                continue
            for _pronunciation in _dictionary.get(_entry).split(separators.variants):
                _phonemes = len(_pronunciation.split(separators.phonemes))
                _exceeded = swappModelVerification.__get_exceeded(_phonemes / len(_entry), thresholds)
                if len(_exceeded) > 0:
                    _suspicious.append((_entry, _pronunciation, _phonemes, len(_entry), _exceeded))
                    _visible.add_pron(_entry, _pronunciation)
        self.__folder.write_visible(_visible)

        return _suspicious

    # -----------------------------------------------------------------------

    def get_words_without_pronunciation(self) -> None:
        """Find the words of the lexicon that have no pronunciation.

        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __get_exceeded(ratio: float, thresholds: dict) -> str:
        """Return the threshold a ratio exceeds.

        :param ratio: (float) The number of phonemes divided by the number of characters
        :param thresholds: (dict) The values of FEWER, MORE and FAR_MORE
        :return: (str) FEWER, MORE or FAR_MORE, empty if none is exceeded

        """
        if ratio < thresholds[FEWER]:
            return FEWER
        if ratio > thresholds[FAR_MORE]:
            return FAR_MORE
        if ratio > thresholds[MORE]:
            return MORE

        return ""
