"""
:filename: sppas.ui.swapp.app_tailorphon.models.verification_model.py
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

from sppas.core.coreutils import sppasTypeError
from sppas.src.analysis import sppasDictPronStats

from .folder_model import swappFolderModel

# ---------------------------------------------------------------------------


class swappVerificationModel:
    """Search for what may be wrong in the dictionary.

    A pronunciation is suspicious when its number of phonemes is unusual,
    compared to the number of characters of its token: far fewer phonemes, or
    far more. The limits are three thresholds the user can change, and the
    search is the one of sppasDictPronStats.

    The search of the words of the lexicon which have no pronunciation is not
    available yet.

    """

    def __init__(self, folder: swappFolderModel):
        """Create the domain Verification.

        :param folder: (swappFolderModel) The access to the folder of the session
        :raises: sppasTypeError: The given folder is not a swappFolderModel

        """
        if isinstance(folder, swappFolderModel) is False:
            raise sppasTypeError(folder, "swappFolderModel")

        self.__folder = folder

    # -----------------------------------------------------------------------

    @staticmethod
    def get_default_thresholds() -> dict:
        """Return the thresholds a pronunciation is suspicious with by default.

        :return: (dict) key=threshold, value=float

        """
        return sppasDictPronStats.get_default_thresholds()

    # -----------------------------------------------------------------------

    def get_suspicious_pronunciations(self, thresholds: dict) -> list:
        """Find the suspicious pronunciations, according to the thresholds.

        :param thresholds: (dict) key=threshold, value=float
        :return: (list of tuple) A token, its pronunciation, its number of phonemes, the number of characters
            of the token, and the threshold which is exceeded each

        """
        _stats = sppasDictPronStats(self.__folder.read_dictionary())
        return _stats.get_suspicious_pronunciations(thresholds)

    # -----------------------------------------------------------------------

    def get_words_without_pronunciation(self) -> None:
        """Find the words of the lexicon that have no pronunciation.

        :raises: NotImplementedError

        """
        raise NotImplementedError
