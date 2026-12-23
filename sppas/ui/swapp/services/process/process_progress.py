# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.services.process.process_progress.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Progress what performs a long process is given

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
import logging

from sppas.core.coreutils import sppasBaseProgress

from .process_file import swappProcessFile

# ---------------------------------------------------------------------------


class swappProcessProgress(sppasBaseProgress):
    """Progress what performs a long process is given.

    What performs the process -- the API of SPPAS, or the app itself -- sets
    it as it sets any other progress. Each time it is set, where the process
    stands is written in the file of the process.

    """

    def __init__(self, process_file: swappProcessFile):
        """Create the progress of a process.

        :param process_file: (swappProcessFile) The file of the process

        """
        super(swappProcessProgress, self).__init__()
        self.__file = process_file

    # -----------------------------------------------------------------------

    def set_header(self, header: str) -> None:
        """Override. Set the header, and write where the process stands.

        :param header: (str) What the process is doing

        """
        self._header = str(header)
        logging.info(self._header)
        self.__write(False)

    # -----------------------------------------------------------------------

    def update(self, percent: float | None = None, message: str | None = None) -> None:
        """Override. Set the percent and the text, and write where the process stands.

        A percent of one hundred does not end the process.

        :param percent: (float) Value between 0 and 100, None to leave it unchanged
        :param message: (str) The text, None to leave it unchanged

        """
        if percent is not None:
            self._percent = percent
        if message is not None:
            self._text = str(message)
            logging.info("  => " + self._text)
        self.__write(False)

    # -----------------------------------------------------------------------

    def finish(self) -> None:
        """Write that the process has ended, with a percent of one hundred."""
        self._percent = 100
        self.__write(True)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __write(self, finished: bool) -> None:
        """Write where the process stands.

        :param finished: (bool) The process has ended

        """
        self.__file.write(self._percent, self._header, self._text, finished)
