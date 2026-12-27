"""
:filename: sppas.ui.swapp.app_tailorphon.model.tailorphon_csv.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The CSV files the Tailorphon application writes for the user.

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
from collections.abc import Iterable
from collections.abc import Iterator
import csv
import io
import os
import shutil
import tempfile

from sppas.core.config import sg

from ...swapp_core.swappsg import swapp_settings

from ..types.tailorphon_existingfile import swappExistingFile

from .tailorphon_folder import swappModelFolder

# ---------------------------------------------------------------------------


class swappCSVWriter:
    """Write rows as CSV, one after the other, without holding them."""

    # What separates the columns.
    DELIMITER = ";"

    def __init__(self, columns: tuple):
        """Create the writing of a CSV file.

        :param columns: (tuple of str) The names of the columns, which are its first line

        """
        self.__columns = tuple(columns)

    # -----------------------------------------------------------------------

    def get_size(self, rows: Iterable) -> int:
        """Return the size of the file which would have rows.

        :param rows: (iterable of tuple) One string per column each
        :return: (int) The size, in bytes

        """
        return sum(len(_line.encode(sg.__encoding__)) for _line in self.__iter_lines(rows))

    # -----------------------------------------------------------------------

    def write(self, rows: Iterable, folder: swappModelFolder, path: str, name: str) -> str:
        """Write a CSV file for the user, whole, or not at all.

        Locally, it is written in the file whose path and name are given.
        Online, it is put in the folder of the session, to be downloaded.

        :param rows: (iterable of tuple) One string per column each
        :param folder: (swappModelFolder) The access to the folder of the session
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: swappExistingFile: Locally, this file already exists
        :raises: OSError: The file cannot be written
        :return: (str) Name of the written file, with its path

        """
        with tempfile.TemporaryDirectory() as _made:
            _made_file = os.path.join(_made, name)
            with open(_made_file, "w", encoding=sg.__encoding__, newline="") as fd:
                fd.writelines(self.__iter_lines(rows))
            if swapp_settings.served_locally is False:
                return folder.put_file(_made_file)

            _filename = os.path.abspath(os.path.join(path, name))
            swappCSVWriter.__copy_new_file(_made_file, _filename)

        return _filename

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __iter_lines(self, rows: Iterable) -> Iterator:
        """Write the lines of the file, one after the other.

        :param rows: (iterable of tuple) One string per column each
        :return: (iterator of str) The first line has the names of the columns

        """
        _line = io.StringIO()
        _writer = csv.writer(_line, delimiter=swappCSVWriter.DELIMITER, lineterminator="\n")
        _writer.writerow(self.__columns)
        yield _line.getvalue()

        for _row in rows:
            _line.seek(0)
            _line.truncate()
            _writer.writerow(_row)
            yield _line.getvalue()

    # -----------------------------------------------------------------------

    @staticmethod
    def __copy_new_file(source: str, filename: str) -> None:
        """Copy a file into one which does not exist yet, whole, or not at all.

        :param source: (str) Name of the file to copy, with its path
        :param filename: (str) Name of the new file, with its path
        :raises: swappExistingFile: The new file already exists
        :raises: OSError: The new file cannot be written

        """
        try:
            _target = open(filename, "xb")
        except FileExistsError:
            raise swappExistingFile(os.path.basename(filename))
        try:
            with _target, open(source, "rb") as fd:
                shutil.copyfileobj(fd, _target)
        except OSError:
            os.remove(filename)
            raise
