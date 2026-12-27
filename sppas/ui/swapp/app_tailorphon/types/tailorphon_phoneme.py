"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_phoneme.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A phoneme of the resources of SPPAS, in the Tailorphon application.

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

class swappPhoneme:
    """What the resources of SPPAS say of a phoneme.

    Its representations and its phonetic features, by the name of the column
    of the resource.

    """

    def __init__(self, features: dict):
        """Create a phoneme.

        :param features: (dict) key=name of a column of the resource, value=what it says of the phoneme

        """
        self.__features = dict(features)

    # -----------------------------------------------------------------------

    def get_xsampa(self) -> str:
        """Return the X-SAMPA symbol of the phoneme (str)."""
        return self.__features["X-SAMPA"]

    # -----------------------------------------------------------------------

    def get_ipa(self) -> str:
        """Return the IPA symbol of the phoneme (str)."""
        return self.__features["IPA"]
