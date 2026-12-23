"""
:filename: sppas.src.resources.unigram.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Data structure for a set of token/count.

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

from sppas.core.coreutils import sppasUnicode

from .dumpfile import sppasDumpFile
from .resourcefile import sppasResourceFile
from .resourcesexc import PositiveValueError

# ----------------------------------------------------------------------------


class sppasUnigram(object):
    """Class to represent a simple unigram: a set of token/count.

    An unigram is commonly a data structure with tokens and their
    probabilities, and a back-off value. Is is a statistical language model.
    This class is a simplified version with only tokens and their occurrences.

    Notice that tokens are case-sensitive.

    """

    def __init__(self, filename: str | None = None, nodump: bool = True):
        """Create a sppasUnigram instance.

        :param filename: (str|None) Name of the file with words and counts (2 columns)
        :param nodump: (bool) Disable the creation of a dump file

        """
        self.__sum = 0
        self.__entries = dict()

        if filename is not None:

            data = None
            dp = sppasDumpFile(filename)

            # Try first to get the dict from a dump file
            # (at least 2 times faster)
            if nodump is False:
                data = dp.load_from_dump()

            # Load from ascii if: 1st load,
            # or, dump load error,
            # or dump older than ascii
            if data is None:
                self.load_from_ascii(filename)
                if nodump is False:
                    dp.save_as_dump(self.__entries)
            else:
                self.__entries = data
                self.__sum = sum(data.values())

    # -------------------------------------------------------------------------

    def add(self, entry: str, value: int = 1) -> None:
        """Add or increment a token in the unigram.

        :param entry: (str) String of the token to add
        :param value: (int) Value to increment the count
        :raises: PositiveValueError: The value is not positive

        """
        entry = sppasUnicode(entry).to_strip()

        value = int(value)
        if value <= 0:
            raise PositiveValueError(count=value)
        count = self.__entries.get(entry, 0) + value

        self.__entries[entry] = count
        self.__sum += value

    # -------------------------------------------------------------------------

    def get_count(self, token: str) -> int:
        """Return the count of a token.

        :param token: (str) The string of the token
        :return: (int) The count, or 0 if the token is missing

        """
        s = sppasUnicode(token).to_strip()
        return self.__entries.get(s, 0)

    # -------------------------------------------------------------------------

    def get_sum(self) -> int:
        """Return the sum of all counts (of all tokens).

        :return: (int)

        """
        return self.__sum

    # -------------------------------------------------------------------------

    def get_tokens(self) -> list:
        """Return a list with all tokens.

        :return: (list of str)

        """
        return list(self.__entries.keys())

    # ------------------------------------------------------------------------
    # File
    # ------------------------------------------------------------------------

    def load_from_ascii(self, filename: str) -> None:
        """Load a unigram from a file with two columns: word count.

        A line without a count, or with a count which is not a positive
        integer, is ignored: it is logged, and a warning gives the number of
        ignored lines of the file.

        :param filename: (str) Name of the unigram ASCII file to read
        :raises: FileIOError: the file can't be read
        :raises: FileUnicodeError: the file has not the expected encoding

        """
        resource = sppasResourceFile(filename)
        ignored = list()
        for number, line in enumerate(resource.read_lines(), 1):
            line = " ".join(line.split())
            if len(line) == 0:
                continue

            tabline = line.split()
            if len(tabline) < 2:
                ignored.append((number, line))
                continue

            # Add (or modify) the entry in the dict
            try:
                self.add(tabline[0], int(tabline[1]))
            except ValueError:
                ignored.append((number, line))

        resource.warn_ignored_lines(ignored, "without a positive count")

    # -------------------------------------------------------------------------

    def save_as_ascii(self, filename: str) -> bool:
        """Save a unigram into a file with two columns: word freq.

        If the unigram can't be written, the error is logged and the file,
        if it exists, does not change.

        :param filename: (str) Name of the unigram ASCII file to write
        :return: (bool) The unigram is written

        """
        lines = list()
        for entry, value in sorted(self.__entries.items(), key=lambda x: x[0]):
            lines.append("{:s} {:d}\n".format(entry, value))

        try:
            sppasResourceFile(filename).write_text("".join(lines))
        except Exception as e:
            logging.error("Saving the unigram {:s} failed: {:s}".format(filename, str(e)))
            return False

        return True

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self.__entries)

    # ------------------------------------------------------------------------

    def __contains__(self, item: str) -> bool:
        s = sppasUnicode(item).to_strip()
        return s in self.__entries
