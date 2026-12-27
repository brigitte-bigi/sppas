"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_runningprocess.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The long process the page of the Tailorphon application follows.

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

class swappRunningProcess:
    """What the page says of a long process, and how it asks for its result."""

    def __init__(self, label: str, event: str):
        """Create what is said of a process.

        :param label: (str) What the progress measures
        :param event: (str) The event the page sends once the process has ended, one of swappEvents

        """
        self.__label = label
        self.__event = event

    # -----------------------------------------------------------------------

    def get_label(self) -> str:
        """Return what the progress measures (str)."""
        return self.__label

    # -----------------------------------------------------------------------

    def get_event(self) -> str:
        """Return the event the page sends once the process has ended (str)."""
        return self.__event
