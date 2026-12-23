# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.utils.fileutils.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Utility classes to manage file names.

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
import os
import random
import tempfile
from datetime import date

from sppas.core.coreutils import NoDirectoryError
from sppas.core.coreutils import sppasUnicode

# ----------------------------------------------------------------------------


class sppasFileUtils(object):
    """Utility file manager for SPPAS.

    >>> sf = sppasFileUtils("path/myfile.txt")
    >>> print(sf.exists())

    >>> sf = sppasFileUtils()
    >>> sf.set_random()
    >>> fn = sf.get_filename() + ".txt"

    """

    def __init__(self, filename: str | None = None):
        """Create a sppasFileUtils instance.

        :param filename: (str|None) Name of the current file

        """
        self._filename = filename

    # ------------------------------------------------------------------------

    def get_filename(self) -> str | None:
        """Return the current filename.

        :return: (str|None)

        """
        return self._filename

    # ------------------------------------------------------------------------

    def set_random(self, root: str = "sppas_tmp", add_today: bool = True, add_pid: bool = True) -> str:
        """Set randomly a basename, i.e. a filename without extension.

        :param root: (str) String to start the filename
        :param add_today: (bool) Add today's information to the filename
        :param add_pid: (bool) Add the process PID to the filename
        :return: (str) A random name of a non-existing file or directory

        """
        # get the system temporary directory
        tempdir = tempfile.gettempdir()
        # initial file name
        name = "/"
        while os.path.exists(name) is True:

            filename = root + "_"

            if add_today is True:
                today = str(date.today())
                filename = filename + today + "_"
            if add_pid is True:
                pid = str(os.getpid())
                filename = filename + pid + "_"

            # random float value
            filename = filename + '{:06d}' \
                                  ''.format(int(random.random() * 999999))

            # final file name is path/filename
            name = os.path.join(tempdir, filename)

        self._filename = name
        return name

    # ------------------------------------------------------------------------

    def exists(self, directory: str | None = None) -> str | None:
        """Check if the file exists, or exists in a given directory.

        Case-insensitive test on all platforms. If several files have the same
        name with another case, the one with exactly the given name is preferred.

        :param directory: (str|None) Optional directory to test if a file exists
        :return: (str|None) The filename (including directory), or None if it does not exist

        """
        if self._filename is None:
            return None
        if directory is None:
            directory = os.path.dirname(self._filename)

        # A filename without directory is in the current one
        folder = directory
        if len(folder) == 0:
            folder = os.curdir
        if os.path.isdir(folder) is False:
            return None

        basename = os.path.basename(self._filename)
        entries = os.listdir(folder)
        if basename in entries:
            return os.path.join(directory, basename)

        for x in entries:
            if basename.lower() == x.lower():
                return os.path.join(directory, x)

        return None

    # ------------------------------------------------------------------------

    def clear_whitespace(self) -> str:
        """Set filename without whitespace.

        :raises: sppasTypeError: No filename was given
        :return: (str) New filename with spaces replaced by underscores

        """
        sp = sppasUnicode(self._filename)
        self._filename = sp.clear_whitespace()
        return self._filename

    # ------------------------------------------------------------------------

    def to_ascii(self) -> str:
        """Set filename with only US-ASCII characters.

        :raises: sppasTypeError: No filename was given
        :return: (str) New filename with non-ASCII chars replaced by underscores

        """
        sp = sppasUnicode(self._filename)
        self._filename = sp.to_ascii()
        return self._filename

    # ------------------------------------------------------------------------

    def format(self) -> str:
        """Set filename without whitespace and with only US-ASCII characters.

        :raises: sppasTypeError: No filename was given
        :return: (str) New filename with non-ASCII characters and spaces replaced by underscores

        """
        self.clear_whitespace()
        self.to_ascii()
        return self._filename

# ----------------------------------------------------------------------------


class sppasDirUtils(object):
    """Utility directory manager for SPPAS.

    >>> sd = sppasDirUtils("my-path")
    >>> print(sd.get_files("wav"))

    """

    def __init__(self, dirname: str | None):
        """Create a sppasDirUtils instance.

        :param dirname: (str|None) Name of the current directory

        """
        self._dirname = dirname

    # ------------------------------------------------------------------------

    def get_files(self, extension: str | None, recurs: bool = True) -> list:
        """Return the list of files of the directory.

        :param extension: (str|None) Extension of files to filter the dir content, "*" or None for any
        :param recurs: (bool) Find files recursively
        :raises: NoDirectoryError: The directory does not exist
        :return: (list of str) Names of the files, with the one of the directory

        """
        if self._dirname is None:
            return []

        if os.path.exists(self._dirname) is False:
            raise NoDirectoryError(dirname=self._dirname)

        return sppasDirUtils.dir_entries(self._dirname, extension, recurs)

    # ------------------------------------------------------------------------

    @staticmethod
    def dir_entries(dir_name: str, extension: str | None = None, subdir: bool = True) -> list:
        """Return a list of file names found in directory 'dir_name'.

        If 'subdir' is True, recursively access subdirectories under
        'dir_name'. Additional argument, if any, is file extension to
        match filenames.

        :param dir_name: (str) Name of the directory
        :param extension: (str|None) Extension of the files, whatever its case, "*" or None for any
        :param subdir: (bool) Find files recursively
        :raises: OSError: The directory can't be read
        :return: (list of str) Names of the files, with the one of the directory

        """
        if extension is None:
            extension = "*"
        if extension.startswith(".") is False and extension != "*":
            extension = "." + extension

        return sppasDirUtils.__find_files(dir_name, extension, subdir, list())

    # ------------------------------------------------------------------------

    @staticmethod
    def __find_files(dir_name: str, extension: str, subdir: bool, parents: list) -> list:
        """Return a list of file names found in a directory.

        A link to a directory which contains it is ignored.

        :param dir_name: (str) Name of the directory
        :param extension: (str) Extension of the files, with its dot, or "*" for any
        :param subdir: (bool) Find files recursively
        :param parents: (list of str) Real names of the directories which contain this one
        :raises: OSError: The directory can't be read
        :return: (list of str) Names of the files, with the one of the directory

        """
        real_name = os.path.realpath(dir_name)
        if real_name in parents:
            return list()

        file_list = []
        for dfile in os.listdir(dir_name):
            dirfile = os.path.join(dir_name, dfile)
            if os.path.isfile(dirfile) is True:
                if extension == "*":
                    file_list.append(dirfile)
                else:
                    fname, fext = os.path.splitext(dirfile)
                    if fext.lower() == extension.lower():
                        file_list.append(dirfile)
            # recursively access file names in subdirectories
            elif os.path.isdir(dirfile) is True and subdir is True:
                file_list.extend(
                    sppasDirUtils.__find_files(dirfile, extension, subdir, parents + [real_name]))

        return file_list
