# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.resources.dumpfile.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Dump file for resource models.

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

    Copyright (C) 2011-2021  Brigitte Bigi, CNRS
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
import os
import pickle
import logging

from .resourcefile import sppasResourceFile
from .resourcesexc import DumpExtensionError

# ---------------------------------------------------------------------------


class sppasDumpFile(object):
    """Class to manage dump files.

    A dump file is a binary version of an ASCII file. Its size is greater
    than the original ASCII one but the time to load it is divided by two
    or three.

    """

    DUMP_FILENAME_EXT = ".dump"

    # -----------------------------------------------------------------------

    def __init__(self, filename: str, dump_extension: str = ""):
        """Create a sppasDumpFile instance.

        :param filename: (str) Name of the ASCII file.
        :param dump_extension: (str) Extension of the dump file.

        """
        self._dump_ext = sppasDumpFile.DUMP_FILENAME_EXT
        self._filename = filename
        self.set_dump_extension(dump_extension)

    # -----------------------------------------------------------------------
    # Setters
    # -----------------------------------------------------------------------

    def set_filename(self, filename: str) -> None:
        """Fix the name of the ASCII file.

        :param filename: (str) Name of the ASCII file.
        :raises: DumpExtensionError: The dump file has the same extension as the ASCII file

        """
        sppasDumpFile.__check_extension(filename, self._dump_ext)
        self._filename = filename

    # -----------------------------------------------------------------------

    def set_dump_extension(self, extension: str = "") -> None:
        """Fix the extension of the dump file.

        Set to the default extension if the given extension is an empty
        string.

        :param extension: (str) Extension of the dump file (starting with or without the dot).
        :raises: DumpExtensionError: The dump file has the same extension as the ASCII file

        """
        if extension.startswith('.') is False:
            extension = "." + extension

        if len(extension) == 1:
            extension = sppasDumpFile.DUMP_FILENAME_EXT

        sppasDumpFile.__check_extension(self._filename, extension)
        self._dump_ext = extension

    # -----------------------------------------------------------------------
    # Getters
    # -----------------------------------------------------------------------

    def get_dump_extension(self) -> str:
        """Return the extension of the dump version of filename.

        :return: (str) The extension, starting with the dot

        """
        return self._dump_ext

    # -----------------------------------------------------------------------

    def get_dump_filename(self) -> str:
        """Return the file name of the dump version of filename.

        :return: (str) Name of the dump file

        """
        file_name, file_ext = os.path.splitext(self._filename)
        return file_name + self._dump_ext

    # ----------------------------------------------------------------------------

    def has_dump(self) -> bool:
        """Test if a dump file exists for filename and if it is up-to-date.

        The dump of a file which is missing is not up-to-date.

        :return: (bool)

        """
        dump_filename = self.get_dump_filename()
        if os.path.isfile(dump_filename) is True and os.path.isfile(self._filename) is True:
            tascii = os.path.getmtime(self._filename)
            tdump = os.path.getmtime(dump_filename)
            if tascii < tdump:
                return True

        return False

    # ----------------------------------------------------------------------------
    # proceedReader/Writer
    # ----------------------------------------------------------------------------

    def load_from_dump(self):
        """Load the file from a dumped file.

        :return: (any|None) The loaded data or None

        """
        if self.has_dump() is False:
            return None

        dump_filename = self.get_dump_filename()

        try:
            with open(dump_filename, 'rb') as f:
                data = pickle.load(f)
        except Exception as e:
            logging.info('Save a dumped data failed: {:s}'.format(str(e)))
            os.remove(dump_filename)
            return None

        return data

    # ----------------------------------------------------------------------------

    def save_as_dump(self, data) -> bool:
        """Save the data as a dumped file.

        If the data can't be written, the error is logged and the dump file,
        if it exists, does not change.

        :param data: (any) The data to save
        :return: (bool) The data are written

        """
        dump_filename = self.get_dump_filename()

        try:
            sppasResourceFile(dump_filename).write(pickle.dumps(data, pickle.HIGHEST_PROTOCOL))
        except Exception as e:
            logging.info('Save a dumped data failed: {:s}'.format(str(e)))
            return False

        return True

    # ----------------------------------------------------------------------------
    # Private
    # ----------------------------------------------------------------------------

    @staticmethod
    def __check_extension(filename: str, extension: str) -> None:
        """Raise an exception if the dump file would be the ASCII file.

        :param filename: (str) Name of the ASCII file
        :param extension: (str) Extension of the dump file, starting with the dot
        :raises: DumpExtensionError: both have the same extension

        """
        file_name, file_ext = os.path.splitext(filename)
        if extension.lower() == file_ext.lower():
            raise DumpExtensionError(extension)
