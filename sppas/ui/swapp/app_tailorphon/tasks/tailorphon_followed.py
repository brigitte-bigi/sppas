"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_followed.py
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

from __future__ import annotations
import logging

from ...services.process import PROCESS_FIELD
from ...services.process import swappProcess
from ...services.process import swappProcessManager

from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord
from ..types.tailorphon_shown import swappShown

# ---------------------------------------------------------------------------


class swappFollowedProcess:
    """The long process the record names, if any."""

    def __init__(self, record: swappTailorphonRecord, model: swappTailorphonModel):
        """Create the access to the process the page follows.

        :param record: (swappTailorphonRecord) What the request holds
        :param model: (swappTailorphonModel) The model, which has the dictionary

        """
        self.__record = record
        self.__model = model

    # -----------------------------------------------------------------------

    def exists(self) -> bool:
        """Return True if the record names a process (bool)."""
        return len(self.__record.get_process()) > 0

    # -----------------------------------------------------------------------

    def is_running(self) -> bool:
        """Return True if the process goes.

        It is read in the file of the process the record names.

        :raises: OSError: The file of the process exists, and it can't be read
        :return: (bool) False when the record names none

        """
        return len(swappProcessManager.get_running_name({PROCESS_FIELD: self.__record.get_process()})) > 0

    # -----------------------------------------------------------------------

    def get_label(self) -> str:
        """Return what the progress of the process measures, as the process says it (str)."""
        _percent, _header, _text, _finished = swappProcess(self.__record.get_process()).read()

        return _header

    # -----------------------------------------------------------------------

    def end(self) -> bool:
        """Forget the process which has ended, and put in the record why it failed, if so.

        The dictionary which was open, if any, still is when it failed.

        :return: (bool) True if it succeeded

        """
        try:
            _percent, _header, _text, _finished = swappProcess(self.__record.get_process()).read()
        except ValueError as e:
            logging.error(str(e))
            _text = ""
        self.__record.set_process("")
        self.__record.set_open(self.__model.has_dictionary())

        if len(_text) > 0:
            self.__record.show(swappShown.ERROR, _text)
            return False
        return True
