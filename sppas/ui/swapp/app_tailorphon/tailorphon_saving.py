"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_saving.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Saving and exporting of the Tailorphon application.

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


class swappModelSaving:
    """The domain Saving and exporting: the treatments T30 to T32.

    The lexicon is the one sppasVocabulary saves.

    """

    def save(self, variant_numbers, brackets) -> None:
        """Save the dictionary, locally, or download it, online.

        :param variant_numbers: With or without the variant numbers
        :param brackets: With or without the brackets
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def to_ipa(self) -> None:
        """Convert the dictionary to IPA.

        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def create_lexicon(self) -> None:
        """Create the lexicon.

        :raises: NotImplementedError

        """
        raise NotImplementedError
