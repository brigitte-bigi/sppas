"""
:filename: sppas.ui.swapp.app_tailorphon.models.csv_model.py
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
import logging
import os
import shutil
import tempfile

from sppas.core.config import sg
from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasTypeError

from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from ..tailorphon_exc import swappRefusedFile

from .folder_model import swappFolderModel

# ---------------------------------------------------------------------------


class swappCSVModel:
    """Write a table in a CSV file, for the user.

    The columns are separated by a semicolon, and the first line has the names of
    the columns.

    The rows are given by an iterable and they are written one after the other:
    they are never all in memory. It matters for the minimal pairs of a large
    dictionary, because there can be too many of them. For the same reason, the
    size of the file can be known without writing it: online, a file which is too
    large is refused, and the user has to know it before asking for it.

    """

    def __init__(self, columns: tuple):
        """Create the writing of a CSV file.

        :param columns: (tuple of str) The names of the columns, which are its first line
        :raises: sppasTypeError: The columns are not a tuple of strings

        """
        if isinstance(columns, tuple) is False:
            raise sppasTypeError(columns, "tuple")

        for _column in columns:
            if isinstance(_column, str) is False:
                raise sppasTypeError(_column, "str")

        self.__columns = columns

    # -----------------------------------------------------------------------

    def get_size(self, rows: Iterable) -> int:
        """Return the size of the file which would have rows.

        :param rows: (iterable of tuple) One string per column each
        :return: (int) The size, in bytes

        """
        _size = 0
        for _line in self.__iter_lines(rows):
            _encoded = _line.encode(sg.__encoding__)
            _size += len(_encoded)

        return _size

    # -----------------------------------------------------------------------

    def write(self, rows: Iterable, folder: swappFolderModel, path: str, name: str) -> str:
        """Write a CSV file for the user, whole, or not at all.

        Locally, it is written in the file whose path and name are given.
        Online, it is put in the folder of the session, to be downloaded.

        :param rows: (iterable of tuple) One string per column each
        :param folder: (swappFolderModel) The access to the folder of the session
        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: swappRefusedFile: Locally, this file already exists
        :raises: swappTooLargeFile: Online, the file is larger than the server accepts
        :raises: sppasIOError: The file cannot be written
        :return: (str) Name of the written file, with its path

        """
        # The file is entirely made in a temporary folder first: if writing it fails, the user never gets
        # a part of a file.
        with tempfile.TemporaryDirectory() as _made:
            _made_file = os.path.join(_made, name)

            try:
                with open(_made_file, "w", encoding=sg.__encoding__, newline="") as fd:
                    fd.writelines(self.__iter_lines(rows))
            # What the rows raise when they are read is already an exception of sppas.
            except sppasIOError:
                raise
            except OSError as e:
                logging.error("The file {} can't be written: {}".format(name, e))
                raise sppasIOError(name)

            # Online, the server can't write on the computer of the user: the file is put in the folder of the
            # session, and it is downloaded.
            if swapp_settings.served_locally is False:
                return folder.put_file(_made_file)

            _filename = os.path.abspath(os.path.join(path, name))
            swappCSVModel.__copy_new_file(_made_file, _filename)

        return _filename

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __iter_lines(self, rows: Iterable) -> Iterator:
        """Write the lines of the file, one after the other.

        :param rows: (iterable of tuple) One string per column each
        :return: (iterator of str) The first line has the names of the columns

        """
        # The writer of the csv library requires a file: a single line in memory is used as such. It is
        # emptied before each row.
        _line = io.StringIO()
        _writer = csv.writer(_line, delimiter=";", lineterminator="\n")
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
        :raises: swappRefusedFile: The new file already exists
        :raises: sppasIOError: The new file cannot be written

        """
        try:
            # The mode 'x' creates the file, or fails if it exists: a file of the user is never replaced, even
            # if it was created since the name was verified.
            _target = open(filename, "xb")
        except FileExistsError:
            raise swappRefusedFile("file_exists", os.path.basename(filename))
        except OSError as e:
            logging.error("The file {} can't be created: {}".format(filename, e))
            raise sppasIOError(filename)

        try:
            with _target, open(source, "rb") as fd:
                shutil.copyfileobj(fd, _target)
        except OSError as e:
            # The copy was interrupted, for example because the disk is full: the part which was written is
            # removed.
            os.remove(filename)
            logging.error("The file {} can't be written: {}".format(filename, e))
            raise sppasIOError(filename)
