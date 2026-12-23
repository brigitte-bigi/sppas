# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.config.trash.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  The application trash for backup files.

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

    Copyright (C) 2011-2023  Brigitte Bigi, CNRS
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

import os
import re
import time
import datetime
import logging
import shutil

from sppas.core.config.settings import paths

# ---------------------------------------------------------------------------

# The moment something is put into the trash, added to its name.
MOMENT_FORMAT = "-%a-%d-%b-%Y_%H%M%S"

# The parts of a name in the trash: the original name, the moment, the number
# which makes the name unique, then the extension.
NAME_PATTERN = re.compile(r"^(.*)(-[^-]+-\d{2}-[^-]+-\d{4}_\d{6})_\d{4,}(\.[^.]*)?$")

# ---------------------------------------------------------------------------


class sppasTrash(object):
    """Utility manager of the Trash of SPPAS.

    A file or a folder which is put into the trash keeps its name, to which
    the moment and a number are added. The number is not 0 only if the same
    name was put into the trash at the same second.

    """

    def __init__(self):
        """Create a sppasTrash instance.

        Create the trash directory if not already existing.

        """
        self._trash_dir = paths.trash
        if os.path.exists(self._trash_dir) is False:
            os.mkdir(self._trash_dir)

    # -----------------------------------------------------------------------

    def is_empty(self):
        """Return True if the trash is empty."""
        return len(os.listdir(self._trash_dir)) == 0

    # -----------------------------------------------------------------------

    def get_content(self):
        """Return what the trash contains, the oldest first.

        Each file and each folder is described by a dictionary:

        - "name": (str) Its original name, or the one in the trash if the
          moment can't be read in it
        - "date": (datetime.datetime) When it was put into the trash, or None
          if the moment can't be read in its name
        - "size": (int) Its size in bytes, the total one for a folder
        - "folder": (bool) True for a folder, False for a file

        :returns: (list of dict) The ones without a date are the first ones

        """
        content = list()
        for trash_name in os.listdir(self._trash_dir):
            full_name = os.path.join(self._trash_dir, trash_name)
            name, date = sppasTrash.__read_name(trash_name)
            try:
                size = sppasTrash.__get_size(full_name)
            except FileNotFoundError:
                # It was deleted since the trash was listed.
                continue
            content.append({"name": name, "date": date, "size": size, "folder": sppasTrash.__is_folder(full_name)})

        return sorted(content, key=sppasTrash.__get_sort_key)

    # -----------------------------------------------------------------------

    def do_empty(self, progress=None):
        """Empty the trash, i.e. definitely delete all files and folders.

        What can't be deleted stays in the trash, and the others are deleted.

        :param progress: (sppasBaseProgress|None) Its text is the name of what is deleted, its value a percentage
        :returns: (list of str) The names, in the trash, of what can't be deleted

        """
        remaining = list()
        trash_names = os.listdir(self._trash_dir)
        for i, trash_name in enumerate(trash_names):
            if progress is not None:
                progress.set_text(sppasTrash.__read_name(trash_name)[0])
                progress.set_fraction((100 * i) // len(trash_names))
            if self.__delete(trash_name) is False:
                remaining.append(trash_name)

        return remaining

    # -----------------------------------------------------------------------

    def put_file_into(self, filename):
        """Put a file into the trash.

        :param filename: (str)
        :returns: Full name of the file in the trash
        :raises: PermissionError

        """
        fn, fe = os.path.splitext(os.path.basename(filename))
        if os.path.exists(filename):
            trashname = self.__get_free_name(fn, fe)
            try:
                shutil.move(filename, trashname)
            except PermissionError as e:
                logging.error("Can't put {} into the trash: {}"
                              "".format(filename, str(e)))
                raise

        else:
            return ""

        return trashname

    # -----------------------------------------------------------------------

    def put_folder_into(self, folder):
        """Put a folder into the trash.

        :param folder: (str)
        :returns: Full name of the folder in the trash
        :raises: PermissionError

        """
        if os.path.exists(folder) is False:
            return ""

        trashname = self.__get_free_name(os.path.basename(os.path.normpath(folder)), "")
        shutil.move(folder, trashname)

        return trashname

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __get_free_name(self, name, extension):
        """Return a full name in the trash which does not already exist.

        :param name: (str) Name of the file, without its extension, or of the folder
        :param extension: (str) Extension of the file, empty for a folder
        :returns: (str) The name with the current moment and a number

        """
        now = time.strftime(MOMENT_FORMAT, time.localtime())
        number = 0
        full_name = os.path.join(self._trash_dir, "{:s}{:s}_{:04d}{:s}".format(name, now, number, extension))
        while os.path.lexists(full_name) is True:
            number += 1
            full_name = os.path.join(self._trash_dir, "{:s}{:s}_{:04d}{:s}".format(name, now, number, extension))

        return full_name

    # -----------------------------------------------------------------------

    def __delete(self, trash_name):
        """Delete definitely a file or a folder of the trash.

        :param trash_name: (str) Its name in the trash
        :returns: (bool) False if it is still in the trash

        """
        full_name = os.path.join(self._trash_dir, trash_name)
        try:
            if sppasTrash.__is_folder(full_name) is True:
                # Whatever can be deleted in the folder is deleted.
                shutil.rmtree(full_name, ignore_errors=True)
            else:
                os.remove(full_name)
        except FileNotFoundError:
            # It was already deleted.
            return True
        except OSError as e:
            logging.error("Can't delete {} of the trash: {}".format(trash_name, str(e)))
            return False

        if os.path.lexists(full_name) is True:
            logging.error("Can't delete the whole folder {} of the trash.".format(trash_name))
            return False

        return True

    # -----------------------------------------------------------------------

    @staticmethod
    def __read_name(trash_name):
        """Return the original name and the moment which are in a name of the trash.

        :param trash_name: (str) Name of a file or of a folder of the trash
        :returns: (tuple) The original name (str) and the moment (datetime.datetime).
        The given name and None if the moment can't be read. The given name if there is no original name in it.

        """
        match = NAME_PATTERN.match(trash_name)
        if match is None:
            return trash_name, None

        try:
            date = datetime.datetime.strptime(match.group(2), MOMENT_FORMAT)
        except ValueError:
            return trash_name, None

        name = match.group(1)
        if match.group(3) is not None:
            name = name + match.group(3)
        if len(name) == 0:
            name = trash_name

        return name, date

    # -----------------------------------------------------------------------

    @staticmethod
    def __is_folder(full_name):
        """Return True for a folder. A link is not a folder, whatever it leads to.

        :param full_name: (str) Full name of a file or of a folder
        :returns: (bool)

        """
        return os.path.isdir(full_name) is True and os.path.islink(full_name) is False

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_size(full_name):
        """Return the size of a file, or of all the files a folder contains.

        :param full_name: (str) Full name of a file or of a folder
        :returns: (int) Size in bytes
        :raises: FileNotFoundError: It does not exist

        """
        if sppasTrash.__is_folder(full_name) is False:
            return os.lstat(full_name).st_size

        size = 0
        for root, folders, files in os.walk(full_name):
            for name in files:
                size += os.lstat(os.path.join(root, name)).st_size

        return size

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_sort_key(item):
        """Return what an item of the content is sorted with: its date, then its name.

        :param item: (dict) An item of the content
        :returns: (tuple)

        """
        if item["date"] is None:
            return "", item["name"]

        return item["date"].isoformat(), item["name"]
