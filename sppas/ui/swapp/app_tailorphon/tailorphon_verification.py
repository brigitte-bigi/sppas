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

# ---------------------------------------------------------------------------


class swappModelVerification:
    """The domain Verification: the treatments T21 and T22.

    The lexicon of a language is the one sppasVocabulary reads.

    """

    def suspicious(self, thresholds) -> None:
        """Find the suspicious pronunciations, according to the thresholds.

        :param thresholds: The thresholds
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def words_without_pronunciation(self) -> None:
        """Find the words of the lexicon that have no pronunciation.

        :raises: NotImplementedError

        """
        raise NotImplementedError
