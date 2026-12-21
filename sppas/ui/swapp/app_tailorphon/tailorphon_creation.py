"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_creation.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Creation of the Tailorphon application.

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


class swappModelCreation:
    """The domain Creation: the treatment T02.

    It reads what a dictionary is created from, and has the dictionary
    written in the folder of the session, in a process of swapp: it is given
    a swappProcessProgress, which it sets as the loading goes.

    """

    def create(self, language, source, progress) -> None:
        """Create a dictionary.

        :param language: The language the dictionary is written for
        :param source: What the dictionary is created from
        :param progress: (swappProcessProgress) The progress of the process of the loading
        :raises: NotImplementedError

        """
        raise NotImplementedError
