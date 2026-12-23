# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.services.process.process.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A long process of any app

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
import time
from threading import Event
from threading import Thread

from .process_file import swappProcessFile
from .process_progress import swappProcessProgress
from .process_settings import swappProcessSettings

# ---------------------------------------------------------------------------


class swappProcess:
    """A long process of an app: it is performed in a thread, and followed by its name.

    It lasts longer than the request which started it. Where it stands is
    written in its file, and nowhere else: whatever answers a request reads
    it there. Beside what is performed, the moment is written in the file at
    regular intervals: a process whose moment is too old was interrupted.

    """

    def __init__(self, name: str):
        """Create the access to the process of the given name.

        :param name: (str) Name of the process
        :raises: ValueError: The name is not the one of a process

        """
        self.__file = swappProcessFile(name)

    # -----------------------------------------------------------------------

    @staticmethod
    def start(target, args: tuple) -> swappProcess:
        """Start a process: the target is performed in a thread.

        The target is given the arguments, then the progress of the process,
        under the name "progress". Once it has returned, or raised, the
        process has ended.

        :param target: (callable) What performs the process
        :param args: (tuple) The arguments of the target
        :raises: OSError: The file of the process can't be created, and nothing is started
        :return: (swappProcess) The process, which the page follows by its name

        """
        _file = swappProcessFile.create()
        Thread(target=swappProcess.__perform, args=(target, args, _file), daemon=True).start()

        return swappProcess(_file.get_name())

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the process, which the page transmits.

        :return: (str)

        """
        return self.__file.get_name()

    # -----------------------------------------------------------------------

    def read(self) -> tuple:
        """Return where the process stands.

        :raises: OSError: The file of the process exists, and it can't be read
        :return: (tuple) The percent, the header, the text, and whether the process has ended;
        (100, "", "", True) if nothing was written under its name

        """
        return self.__file.read()

    # -----------------------------------------------------------------------

    def is_running(self) -> bool:
        """Return True if the process was started, has not ended and was not interrupted.

        :raises: OSError: The file of the process exists, and it can't be read
        :return: (bool)

        """
        _percent, _header, _text, _finished = self.read()

        return _finished is False and self.__is_moment_too_old() is False

    # -----------------------------------------------------------------------

    def is_interrupted(self) -> bool:
        """Return True if the process has not ended, and nothing performs it any more.

        :raises: OSError: The file of the process exists, and it can't be read
        :return: (bool)

        """
        _percent, _header, _text, _finished = self.read()

        return _finished is False and self.__is_moment_too_old() is True

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __is_moment_too_old(self) -> bool:
        """Return True if the moment is older than the interruption delay.

        :return: (bool) False if the file does not hold the moment

        """
        _moment = self.__file.get_moment()
        if _moment == 0.:
            return False

        return time.time() - _moment > swappProcessSettings.get_interrupted_after()

    # -----------------------------------------------------------------------

    @staticmethod
    def __perform(target, args: tuple, process_file: swappProcessFile) -> None:
        """Perform the target, then write that the process has ended.

        What the target raises ends the process as well, and is written in
        the log.

        :param target: (callable) What performs the process
        :param args: (tuple) The arguments of the target
        :param process_file: (swappProcessFile) The file of the process

        """
        _ended = Event()
        Thread(target=swappProcess.__write_moments, args=(process_file, _ended), daemon=True).start()

        _progress = swappProcessProgress(process_file)
        try:
            target(*args, progress=_progress)
        except Exception as e:
            logging.error("The process could not be performed: {}".format(e))
        finally:
            _ended.set()
            _progress.finish()

    # -----------------------------------------------------------------------

    @staticmethod
    def __write_moments(process_file: swappProcessFile, ended: Event) -> None:
        """Write the moment at regular intervals, until the process has ended.

        :param process_file: (swappProcessFile) The file of the process
        :param ended: (Event) Set once the target has returned, or raised

        """
        while ended.wait(swappProcessSettings.get_moment_interval()) is False:
            process_file.write_moment()

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    name = property(get_name, None)
