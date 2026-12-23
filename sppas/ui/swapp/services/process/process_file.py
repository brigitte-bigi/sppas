# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.services.process.process_file.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: File in which it is written where a long process stands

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
import json
import logging
import os
import time
from threading import Lock

from sppas.core.config import paths
from sppas.core.config import sg
from sppas.core.coreutils import sppasLogFile

# ---------------------------------------------------------------------------

# The file of a process is named as every log file of SPPAS is.
PROCESS_PATTERN = "process"
PROCESS_EXTENSION = ".json"
PROCESS_PREFIX = "{:s}_{:s}_".format(sg.__name__, PROCESS_PATTERN)

# ---------------------------------------------------------------------------


class swappProcessFile:
    """File in which it is written where a long process stands.

    It is in the folder of the logs of SPPAS. It is written at once: whoever
    reads it never finds it half written. It holds the moment it was written,
    which says that the process still goes.

    """

    # Windows may refuse to replace a file while it is read, or to read it
    # while it is replaced: it is tried again after a pause, in seconds.
    ATTEMPTS = 20
    PAUSE = 0.05

    def __init__(self, name: str):
        """Create the access to the file of the given process.

        :param name: (str) Name of the process: the one of its file, without a path
        :raises: ValueError: The name is not the one of the file of a process

        """
        if name != os.path.basename(name) or name.startswith(PROCESS_PREFIX) is False \
                or name.endswith(PROCESS_EXTENSION) is False:
            raise ValueError("Not the name of the file of a process: {}".format(name))
        self.__name = name
        self.__lock = Lock()

    # -----------------------------------------------------------------------

    @staticmethod
    def create() -> swappProcessFile:
        """Create a new file, which says that its process goes.

        The name is taken by creating the file, which fails if the file
        exists: two processes started at the same moment have two names.

        :raises: OSError: The file can't be created
        :return: (swappProcessFile) The access to the file

        """
        _log_file = sppasLogFile(pattern=PROCESS_PATTERN, extension=PROCESS_EXTENSION)
        _is_created = False
        while _is_created is False:
            try:
                with open(_log_file.get_filename(), "x", encoding="utf-8") as fp:
                    json.dump(swappProcessFile.__content(0, "", "", False), fp)
                _is_created = True
            except FileExistsError:
                _log_file.increment()

        return swappProcessFile(os.path.basename(_log_file.get_filename()))

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the process: the one of its file, without a path.

        :return: (str)

        """
        return self.__name

    # -----------------------------------------------------------------------

    def write(self, percent: float, header: str, text: str, finished: bool) -> None:
        """Write where the process stands, and the moment.

        Nothing is raised when the file can't be written: it holds what it
        held, and the process goes on.

        :param percent: (float) Value between 0 and 100
        :param header: (str) What the process is doing
        :param text: (str) What is said more of it
        :param finished: (bool) The process has ended

        """
        with self.__lock:
            self.__replace(swappProcessFile.__content(percent, header, text, finished))

    # -----------------------------------------------------------------------

    def write_moment(self) -> None:
        """Write the moment only: the process still goes.

        Nothing is written once the process has ended. Nothing is raised when the file can't be read or written.

        """
        with self.__lock:
            try:
                _content = self.__load()
            except OSError as e:
                logging.error("The file of a process could not be read: {}".format(e))
                return
            if len(_content) > 0 and _content["finished"] is False:
                _content["moment"] = time.time()
                self.__replace(_content)

    # -----------------------------------------------------------------------

    def read(self) -> tuple:
        """Return where the process stands.

        :raises: OSError: The file exists, and it can't be read
        :return: (tuple) The percent, the header, the text, and whether the process has ended;
        (100, "", "", True) if there is no such file

        """
        _content = self.__load()
        if len(_content) == 0:
            logging.warning("Nothing was written of the process {:s}".format(self.__name))
            return 100, "", "", True

        return _content["percent"], _content["header"], _content["text"], _content["finished"]

    # -----------------------------------------------------------------------

    def get_moment(self) -> float:
        """Return the last time the file was written, by the clock of the server.

        :raises: OSError: The file exists, and it can't be read
        :return: (float) Number of seconds since the epoch, 0 if the file does not say it

        """
        return self.__load().get("moment", 0.)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __content(percent: float, header: str, text: str, finished: bool) -> dict:
        """Return what the file holds, with the present moment.

        :param percent: (float) Value between 0 and 100
        :param header: (str) What the process is doing
        :param text: (str) What is said more of it
        :param finished: (bool) The process has ended
        :return: (dict)

        """
        return {"percent": percent, "header": header, "text": text, "finished": finished, "moment": time.time()}

    # -----------------------------------------------------------------------

    def __get_path(self) -> str:
        """Return the name of the file, with its path (str)."""
        return os.path.join(paths.logs, self.__name)

    # -----------------------------------------------------------------------

    def __load(self) -> dict:
        """Return what the file holds.

        :raises: OSError: The file exists, and it can't be read
        :return: (dict) Empty if there is no such file

        """
        _error = None
        for _attempt in range(swappProcessFile.ATTEMPTS):
            try:
                with open(self.__get_path(), "r", encoding="utf-8") as fp:
                    return json.load(fp)
            except FileNotFoundError:
                return dict()
            except OSError as e:
                _error = e
                time.sleep(swappProcessFile.PAUSE)

        raise _error

    # -----------------------------------------------------------------------

    def __replace(self, content: dict) -> None:
        """Replace at once what the file holds.

        :param content: (dict) What the file will hold

        """
        _written = self.__get_path() + ".part"
        _error = None
        for _attempt in range(swappProcessFile.ATTEMPTS):
            try:
                with open(_written, "w", encoding="utf-8") as fp:
                    json.dump(content, fp)
                os.replace(_written, self.__get_path())
                return
            except OSError as e:
                _error = e
                time.sleep(swappProcessFile.PAUSE)

        logging.error("The file of a process could not be written: {}".format(_error))
