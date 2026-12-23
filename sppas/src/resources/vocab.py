"""
:filename: sppas.src.resources.vocab.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A vocabulary resource model.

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
from .resourcesexc import FileFormatError

# ---------------------------------------------------------------------------


class sppasVocabulary(object):
    """Class to represent a list of words.

    If the list is not case-sensitive, its entries are in lower case and the
    case of an entry to search for is ignored.

    """

    def __init__(self, filename: str | None = None, nodump: bool = False, case_sensitive: bool = False):
        """Create a sppasVocabulary instance.

        :param filename: (str|None) Name of the file with the list of words.
        :param nodump: (bool) Allows to disable the creation of a dump file.
        :param case_sensitive: (bool) The list of word is case-sensitive or not

        """
        # A list of (unicode) entries
        self.__entries = dict()

        # Set the list of entries to be case-sensitive or not.
        self.__case_sensitive = case_sensitive

        self.__filename = ""
        if filename is not None:

            self.__filename = filename
            dp = sppasDumpFile(filename)

            # Try first to get the dict from a dump file
            # (at least 2 times faster than the ascii one)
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

    # -----------------------------------------------------------------------

    def get_filename(self) -> str:
        """Return the name of the file from which the vocab comes from.

        :return: (str) The name of the file, or an empty string

        """
        return self.__filename

    # -----------------------------------------------------------------------
    # Data management
    # -----------------------------------------------------------------------

    def add(self, entry: str) -> bool:
        """Add an entry into the list except if the entry is already inside.

        :param entry: (str) The entry to add in the word list
        :return: (bool) The entry is added

        """
        s = sppasUnicode(entry)
        entry = s.to_strip()
        if self.__case_sensitive is False:
            s = sppasUnicode(entry)
            entry = s.to_lower()

        if entry not in self.__entries:
            self.__entries[entry] = None
            return True

        return False

    # -----------------------------------------------------------------------

    def get_list(self) -> list:
        """Return the list of entries, sorted in alpha-numeric order.

        :return: (list of str)

        """
        return sorted(self.__entries.keys())

    # -----------------------------------------------------------------------

    def is_in(self, entry: str) -> bool:
        """Return True if entry is in the list.

        :param entry: (str) The entry to search for
        :return: (bool)

        """
        return self.__format_case(entry) in self.__entries

    # -----------------------------------------------------------------------

    def is_unk(self, entry: str) -> bool:
        """Return True if entry is unknown (not in the list).

        :param entry: (str) The entry to search for
        :return: (bool)

        """
        return self.__format_case(entry) not in self.__entries

    # -----------------------------------------------------------------------

    def clear(self) -> None:
        """Remove all entries of the vocabulary."""
        self.__entries = dict()

    # -----------------------------------------------------------------------

    def copy(self) -> sppasVocabulary:
        """Make a deep copy of the instance.

        :return: (sppasVocabulary)

        """
        s = sppasVocabulary(case_sensitive=self.__case_sensitive)
        for i in self.__entries:
            s.add(i)

        return s

    # -----------------------------------------------------------------------
    # File management
    # -----------------------------------------------------------------------

    def load_from_ascii(self, filename: str) -> None:
        """Read words from a file: one per line.

        An empty line is ignored.

        :param filename: (str) Name of the file with the list of words
        :raises: FileIOError: the file can't be read
        :raises: FileUnicodeError: the file has not the expected encoding
        :raises: FileFormatError: a line can't be added

        """
        lines = sppasResourceFile(filename).read_lines()
        self.__filename = filename

        for nbl, line in enumerate(lines, 1):
            if len(line.strip()) == 0:
                continue
            try:
                self.add(line)
            except Exception:
                raise FileFormatError(nbl, line)

    # -----------------------------------------------------------------------

    def save(self, filename: str) -> bool:
        """Save the list of words in a file.

        If the list can't be written, the error is logged and the file, if it
        exists, does not change.

        :param filename: (str) Name of the file to write
        :return: (bool) The list is written

        """
        lines = list()
        for word in sorted(self.__entries.keys()):
            lines.append("{:s}\n".format(word))

        try:
            sppasResourceFile(filename).write_text("".join(lines))
        except Exception as e:
            logging.error("Saving the vocabulary {:s} failed: {:s}".format(filename, str(e)))
            return False

        return True

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __format_case(self, entry: str) -> str:
        """Return an entry to search for, with the case of the ones of the list.

        :param entry: (str) The entry to search for
        :return: (str) The entry, in lower case if the list is not case-sensitive

        """
        if self.__case_sensitive is False:
            return entry.lower()

        return entry

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self.__entries)

    # ------------------------------------------------------------------------

    def __contains__(self, item: str) -> bool:
        return self.__format_case(item) in self.__entries

    # ------------------------------------------------------------------------

    def __iter__(self):
        for a in self.__entries:
            yield a
