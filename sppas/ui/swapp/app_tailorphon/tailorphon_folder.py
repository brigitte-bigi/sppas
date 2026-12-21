"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_folder.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The files of the folder of the session of the Tailorphon application.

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


class swappModelFolder:
    """Read and write the files of the folder of the session.

    It is the only class of this application which reads and writes there:
    the dictionary, with sppasDictPron, its syllables, its history and its
    rules. A removal writes the dictionary and the history together, or
    neither.

    """

    def __init__(self, folder):
        """Create the access to the folder of the session.

        :param folder: The folder of the session

        """
        self.__folder = folder

    # -----------------------------------------------------------------------

    def read_dictionary(self) -> None:
        """Read the dictionary.

        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def write_dictionary(self, dictionary) -> None:
        """Write the dictionary, whole, or not at all.

        :param dictionary: (sppasDictPron) The dictionary
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def read_syllables(self) -> None:
        """Read the syllables of the pronunciations of the dictionary.

        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def write_syllables(self, syllables) -> None:
        """Write the syllables, for the whole dictionary, or not at all.

        :param syllables: The syllables of the pronunciations
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def read_history(self) -> None:
        """Read the history.

        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def write_removal(self, dictionary, history) -> None:
        """Write the dictionary and the history: both, or neither.

        :param dictionary: (sppasDictPron) The dictionary
        :param history: The history
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def read_rules(self) -> None:
        """Read the phonological rules.

        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def write_rules(self, rules) -> None:
        """Write the phonological rules, whole, or not at all.

        :param rules: The phonological rules
        :raises: NotImplementedError

        """
        raise NotImplementedError
