"""
:filename: sppas.src.annotations.SelfRepet.datastructs.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Data structure to store a source and its echos.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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
import re

from sppas.core.config import symbols
from sppas.core.coreutils import RangeBoundsException
from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import sppasUnicode

# ---------------------------------------------------------------------------


class DataRepetition(object):
    """Class to store one repetition (the source and the echos).

    The source of a repetition is represented as a tuple (start, end).
    The echos of this latter are stored as a list of tuples (start, end).

    """

    def __init__(self, s1: int | None = None, s2: int | None = None, r1: int | None = None,
                 r2: int | None = None) -> None:
        """Create a DataRepetition data structure.

        :param s1: (int|None) start position of the source.
        :param s2: (int|None) end position of the source.
        :param r1: (int|None) start position of an echo
        :param r2: (int|None) end position of an echo

        """
        self.__source = None
        self.set_source(s1, s2)

        self.__echos = list()
        if r1 is not None and r2 is not None:
            self.add_echo(r1, r2)

    # -----------------------------------------------------------------------

    def reset(self) -> None:
        """Fix the source to None and the echos to an empty list."""
        self.__source = None
        self.__echos = list()

    # -----------------------------------------------------------------------

    def set_source(self, start: int | None, end: int | None) -> None:
        """Set the position of the source.

        Setting the position of the source automatically resets the echos
        because it's not correct to change the source of existing echos.

        :param start: (int|None) Start position of the source, or None for no source
        :param end: (int|None) End position of the source, or None for no source
        :raises: RangeBoundsException: The start position is after the end one
        :raises: ValueError: A position is negative

        """
        if start is None or end is None:
            self.reset()
            return

        s1 = int(start)
        s2 = int(end)
        if s1 > s2:
            raise RangeBoundsException(s1, s2)
        if s1 < 0 or s2 < 0:
            raise ValueError

        self.__source = (s1, s2)
        self.__echos = list()

    # -----------------------------------------------------------------------

    def get_source(self) -> tuple | None:
        """Return the tuple (start, end) of the source.

        :return: (tuple|None) None if there is no source

        """
        return self.__source

    # -----------------------------------------------------------------------

    def get_echos(self) -> list:
        """Return the list of echos.

        :return: (list of tuple) The (start, end) positions of each echo

        """
        return self.__echos

    # -----------------------------------------------------------------------

    def add_echo(self, start: int | None, end: int | None) -> int:
        """Add an entry in the list of echos.

        :param start: (int|None) Start position of the echo.
        :param end: (int|None) End position of the echo.
        :raises: Exception: There is no source
        :raises: RangeBoundsException: The start position is after the end one
        :raises: ValueError: A position is negative
        :return: (int) Number of added echos: 0 if a position is None or if the echo is already in the list

        """
        if self.__source is None:
            raise Exception('No source defined.')

        if start is None or end is None:
            return 0

        r1 = int(start)
        r2 = int(end)
        if r1 > r2:
            raise RangeBoundsException(r1, r2)
        if r1 < 0 or r2 < 0:
            raise ValueError

        if (r1, r2) not in self.__echos:
            self.__echos.append((r1, r2))
            return 1
        return 0

    # -----------------------------------------------------------------------

    def _add_echos(self, echos: list) -> None:
        """Add entries in the list of echos, except the ones included in a longer one.

        :param echos: (list of tuple) Start and end positions of the echos of the source
        :raises: ValueError: A position is negative

        """
        for echo in echos:
            included = False
            for other in echos:
                if other != echo and other[0] <= echo[0] and echo[1] <= other[1]:
                    included = True

            if included is False:
                self.add_echo(echo[0], echo[1])

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __str__(self) -> str:
        """Print the source and the echos, then return an empty string."""
        if self.__source is not None and len(self.__source) * len(self.__echos) > 0:
            print("source: ({:d}, {:d})"
                  "".format(self.__source[0], self.__source[1]))
            print("echos: ")
            for rep in self.__echos:
                print("  ({:d}, {:d}) ".format(rep[0], rep[1]))
        else:
            print('none')
        return ''

# ---------------------------------------------------------------------------


class Entry(object):
    """Class to store a formatted unicode entry.

    """

    def __init__(self, entry: str | None) -> None:
        """Create an Entry instance.

        :param entry: (str|None) The entry to store

        """
        self.__entry = None
        self.set(entry)

    # -----------------------------------------------------------------------

    def get(self) -> str:
        """Return the formatted unicode entry.

        :return: (str)

        """
        return self.__entry

    # -----------------------------------------------------------------------

    def set(self, entry: str | None) -> None:
        """Fix the entry.

        :param entry: (str|None) The entry to store, None for an empty one

        """
        if entry is None:
            self.__entry = sppasUnicode("").to_strip()
        else:
            self.__entry = sppasUnicode(entry).to_strip()
        self.__clean()

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __clean(self) -> None:
        """Remove some punctuations (they can be due to the EOT)."""
        self.__entry = re.sub("\\~$", "", self.__entry)
        self.__entry = re.sub("\\-+$", "", self.__entry)
        self.__entry = re.sub(">$", "", self.__entry)
        self.__entry = re.sub("^<", "", self.__entry)

# ---------------------------------------------------------------------------


class DataSpeaker(object):
    """Class to store data of a speaker.

    Stored data are a list of formatted unicode strings.

    """

    def __init__(self, tokens: list | tuple) -> None:
        """Create a DataSpeaker instance.

        :param tokens: (list|tuple of str) List of tokens.

        """
        self.__entries = list()
        for tok in tokens:
            self.__entries.append(Entry(tok).get())

    # -----------------------------------------------------------------------

    def is_word(self, idx: int) -> bool:
        """Return true if the entry at the given index is a word.

        An empty entry is not a word.
        Symbols of an orthographic transcription (silences, laughs...) are not words.
        Hesitations are considered words.

        Return False if the given index is wrong.

        :param idx: (int) Index of the entry to check
        :return: (bool)

        """
        if idx < 0:
            return False
        if idx >= len(self.__entries):
            return False

        # An empty string
        if len(self.__entries[idx]) == 0:
            return False

        # Symbols used by SPPAS to represent an event in an orthographic transcription
        if self.__entries[idx] in symbols.ortho:
            return False

        return True

    # -----------------------------------------------------------------------

    def get_next_word(self, current: int) -> int:
        """Ask for the index of the next word in entries.

        :param current: (int) Current position to search for the next word
        :raises: IndexRangeException: The current position is not the one of an entry
        :return: (int) Index of the next word or -1 if no next word can be found.

        """
        # check if current is a correct value
        self.__get_entry(current)

        # search for the next word after the current index
        c_next = current + 1
        while c_next < len(self.__entries):
            if self.is_word(c_next) is True:
                return c_next
            c_next += 1

        return -1

    # -----------------------------------------------------------------------

    def is_word_repeated(self, current: int, other_current: int, other_speaker: DataSpeaker) -> int:
        """Ask for a token to be a repeated word.

        :param current: (int) From index, in current speaker
        :param other_current: (int) From index, in the other speaker
        :param other_speaker: (DataSpeaker) Data of the other speaker
        :return: (int) Index of the echo or -1

        """
        # Does the current entry is a word?
        if self.is_word(current) is False:
            return -1

        # Search for this word in the other speaker data
        word = self.__entries[current]
        while 0 <= other_current < len(other_speaker):
            other_token = other_speaker[other_current]
            if word == other_token:
                return other_current
            # not found. try next one
            other_current = other_speaker.get_next_word(other_current)

        return -1

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __get_entry(self, idx: int) -> str:
        """Return the formatted "token" at the given index.

        :param idx: (int) Index of the entry to get
        :raises: IndexRangeException: The index is not the one of an entry
        :return: (str) unicode formatted entry

        """
        if idx < 0:
            raise IndexRangeException(idx, 0, len(self.__entries))
        if idx >= len(self.__entries):
            raise IndexRangeException(idx, 0, len(self.__entries))

        return self.__entries[idx]

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __str__(self) -> str:
        """Return the entries, separated by a space."""
        return " ".join([e for e in self.__entries])

    def __iter__(self):
        """Iterate over the entries."""
        for a in self.__entries:
            yield a

    def __getitem__(self, i: int) -> str:
        """Return the entry at the given index.

        :param i: (int) Index of the entry to get
        :return: (str)

        """
        return self.__get_entry(i)

    def __len__(self) -> int:
        """Return the number of entries."""
        return len(self.__entries)
