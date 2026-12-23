# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.services.process.process_manager.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What a page holds of the service of the long processes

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

from .process import swappProcess
from .process_dialog import PROCESS_FIELD
from .process_dialog import swappProgressDialog

# ---------------------------------------------------------------------------

# The event of a page which asks where the process it follows stands.
EVENT_FIELD = "event_name"
PROGRESS_EVENT = "swapp_progress"

# ---------------------------------------------------------------------------


class swappProcessManager:
    """Entry class of what a page holds of the service of the long processes.

    It gives the dialog of the progress, which the app places in its page,
    and it answers the page which asks where the process stands. The base of
    the responses of swapp asks it before the app is asked anything.

    """

    def __init__(self, parent: str, form_id: str):
        """Create what a page holds of the service.

        :param parent: (str) Identifier of the node the dialog is appended to
        :param form_id: (str) Identifier of the form of the app, empty if it has none

        """
        self.__parent = parent
        self.__form_id = form_id

    # -----------------------------------------------------------------------

    @staticmethod
    def is_a_task(events: dict) -> bool:
        """Return True if the page asks where the process it follows stands.

        :param events: (dict) The events a request carries
        :return: (bool)

        """
        return events.get(EVENT_FIELD, "") == PROGRESS_EVENT

    # -----------------------------------------------------------------------

    @staticmethod
    def get_running_name(events: dict) -> str:
        """Return the name of the process the events carry, if it goes.

        :param events: (dict) The events a request carries
        :raises: OSError: The file of the process exists, and it can't be read
        :return: (str) Empty if no process is named, or if it does not go

        """
        _name = str(events.get(PROCESS_FIELD, ""))
        if len(_name) == 0:
            return ""
        try:
            if swappProcess(_name).is_running() is True:
                return _name
        except ValueError as e:
            logging.error(str(e))

        return ""

    # -----------------------------------------------------------------------

    def container(self, name: str, label: str) -> swappProgressDialog:
        """Return the dialog of the progress of the given process.

        :param name: (str) Name of the process
        :param label: (str) What the percent measures; it is the header until the process gives one
        :raises: ValueError: The name is not the one of a process
        :raises: OSError: The file of the process exists, and it can't be read
        :return: (swappProgressDialog)

        """
        return swappProgressDialog(self.__parent, self.__form_id, swappProcess(name), label)

    # -----------------------------------------------------------------------

    def answer(self, events: dict) -> dict:
        """Return where the process the events name stands.

        A name which is not the one of a process is answered as a process
        which has ended: a page never waits for what does not exist.

        :param events: (dict) The events a request carries
        :raises: OSError: The file of the process exists, and it can't be read
        :return: (dict) percent, header, text, finished, interrupted

        """
        _state = (100, "", "", True)
        _interrupted = False
        try:
            _process = swappProcess(str(events.get(PROCESS_FIELD, "")))
            _interrupted = _process.is_interrupted()
            _state = _process.read()
        except ValueError as e:
            logging.error(str(e))
        _percent, _header, _text, _finished = _state

        return {"percent": _percent, "header": _header, "text": _text,
                "finished": _finished, "interrupted": _interrupted}
