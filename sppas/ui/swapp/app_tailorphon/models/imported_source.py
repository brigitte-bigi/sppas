"""
:filename: sppas.ui.swapp.app_tailorphon.models.imported_source.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the user imports.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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

from .choice import swappChoice

# ---------------------------------------------------------------------------


class swappImportedSource(swappChoice):
    """What the user imports: a dictionary, in X-SAMPA or in IPA, or an aligned corpus.

    :example:
    >>> source = swappImportedSource("ipa")
    >>> source.is_ipa()
    True

    """

    def __init__(self, chosen: str = ""):
        """Create the choice.

        :param chosen: (str) What is imported, empty if nothing is chosen
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is not one of the values

        """
        self.__dictionary = "dictionary"
        self.__ipa = "ipa"
        self.__corpus = "corpus"

        _values = (self.__dictionary, self.__ipa, self.__corpus)
        super(swappImportedSource, self).__init__(_values, chosen)

    # -----------------------------------------------------------------------

    def is_ipa(self) -> bool:
        """Return True if it is a dictionary in IPA (bool)."""
        return self.get_chosen() == self.__ipa

    # -----------------------------------------------------------------------

    def is_corpus(self) -> bool:
        """Return True if it is an aligned corpus (bool)."""
        return self.get_chosen() == self.__corpus

    # -----------------------------------------------------------------------

    def disable_ipa(self) -> None:
        """Disable IPA: it requires the phonemes, and SPPAS does not provide them."""
        self.disable(self.__ipa)

    # -----------------------------------------------------------------------

    def is_ipa_enabled(self) -> bool:
        """Return True if IPA can be chosen (bool)."""
        return self.is_enabled(self.__ipa)
