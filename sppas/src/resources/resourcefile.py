# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.resources.resourcefile.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Read and write the file of a resource.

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
import logging
import os
import shutil
import warnings

from sppas.core.config import sg

from .resourcesexc import FileFormatError
from .resourcesexc import FileIOError
from .resourcesexc import FileUnicodeError

# ---------------------------------------------------------------------------


class sppasResourceFile:
    """Read and write the file of a resource.

    The errors of reading are the ones of this package. A file which can't be
    entirely written does not change.

    """

    def __init__(self, filename: str):
        """Create a sppasResourceFile instance.

        :param filename: (str) Name of the file of a resource

        """
        self.__filename = filename

    # -----------------------------------------------------------------------

    def read_lines(self) -> list:
        """Return the lines of the file, without the mark of its encoding.

        :raises: FileIOError: the file can't be read
        :raises: FileUnicodeError: the file has not the expected encoding
        :return: (list of str)

        """
        try:
            with open(self.__filename, "r", encoding=sg.__encoding__, newline="") as fd:
                lines = fd.readlines()
        except UnicodeDecodeError:
            raise FileUnicodeError(self.__filename)
        except Exception:
            raise FileIOError(self.__filename)

        if len(lines) > 0 and lines[0].startswith("\ufeff") is True:
            lines[0] = lines[0][1:]

        return lines

    # -----------------------------------------------------------------------

    def warn_ignored_lines(self, lines: list, missing: str) -> None:
        """Log each ignored line, and warn with the number of ignored lines.

        Nothing is done if there is no ignored line.

        :param lines: (list of tuple) The number and the content of each ignored line
        :param missing: (str) What the ignored lines do not have

        """
        for number, line in lines:
            logging.warning("{:s}: {:s}".format(self.__filename, str(FileFormatError(number, line))))

        if len(lines) > 0:
            warnings.warn("{:s}: {:d} ignored line(s), {:s}."
                          "".format(self.__filename, len(lines), missing), stacklevel=3)

    # -----------------------------------------------------------------------

    def write_text(self, text: str) -> None:
        """Replace the content of the file with a text.

        :param text: (str) The new content of the file
        :raises: Exception: the text can't be written, and the file does not change

        """
        self.write(text.encode(sg.__encoding__))

    # -----------------------------------------------------------------------

    def write(self, content: bytes) -> None:
        """Replace the content of the file.

        :param content: (bytes) The new content of the file
        :raises: Exception: the content can't be written, and the file does not change

        """
        # The file a link refers to is replaced, and not the link.
        target = os.path.realpath(self.__filename)
        written = "{:s}.{:d}.tmp".format(target, os.getpid())
        try:
            with open(written, "wb") as fd:
                fd.write(content)
            if os.path.exists(target) is True:
                shutil.copymode(target, written)
            os.replace(written, target)
        except Exception:
            if os.path.exists(written) is True:
                os.remove(written)
            raise
