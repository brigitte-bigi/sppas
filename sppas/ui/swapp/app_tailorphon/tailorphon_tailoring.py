"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_tailoring.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Tailoring of the Tailorphon application.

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

from sppas.src.annotations import sppasParam

# ---------------------------------------------------------------------------

# The configuration of the annotation whose resources are the dictionaries of SPPAS.
PHONETIZATION_CONFIG = "phonetize.json"

# ---------------------------------------------------------------------------


class swappModelTailoring:
    """The domain Tailoring: the treatment T01.

    It reads the reference dictionary of a language, and has it written in
    the folder of the session, in a process of swapp: it is given a
    swappProcessProgress, which it sets as the loading goes.

    """

    @staticmethod
    def languages() -> list:
        """Return the languages SPPAS provides a dictionary for.

        They are the languages the phonetization has resources for: none
        until the Setup app of SPPAS has been run.

        :return: (list of str) The codes of the languages

        """
        _parameters = sppasParam([PHONETIZATION_CONFIG])
        return _parameters.get_langlist(0)

    # -----------------------------------------------------------------------

    def tailor(self, language, progress) -> None:
        """Tailor the dictionary of a language.

        :param language: The language, among those SPPAS provides
        :param progress: (swappProcessProgress) The progress of the process of the loading
        :raises: NotImplementedError

        """
        raise NotImplementedError
