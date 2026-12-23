"""
:filename: sppas.src.resources.dictrepl.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Substitution table.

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

from sppas.core.coreutils import sppasUnicode
from sppas.core.coreutils import u

from .dumpfile import sppasDumpFile
from .resourcefile import sppasResourceFile

# ----------------------------------------------------------------------------


class sppasDictRepl(object):
    """A dictionary to manage automated replacements.

    A dictionary with specific features for language resources.
    The main feature is that values are "accumulated".

    :example:
    >>> d = sppasDictRepl()
    >>> d.add("key", "v1")
    >>> d.add("key", "v2")
    >>> d.get("key")
    v1|v2
    >>> d.is_value("v1")
    True
    >>> d.is_value("v1|v2")
    False

    """

    REPLACE_SEPARATOR = "|"

    # -----------------------------------------------------------------------

    def __init__(self, dict_filename: str | None = None, nodump: bool = False):
        """Create a sppasDictRepl instance.

        A dump file is a binary version of the dictionary. Its size is greater
        than the original ASCII dictionary but the time to load it is divided
        by two or three.

        :param dict_filename: (str|None) The dictionary file name (2 columns)
        :param nodump: (bool) Disable the creation of a dump file

        """
        self._dict = dict()
        self._filename = ""

        if dict_filename is not None:

            self._filename = dict_filename
            data = None
            dp = sppasDumpFile(dict_filename)

            # Try first to get the dict from a dump file
            # (at least 2 times faster)
            if nodump is False:
                data = dp.load_from_dump()

            # Load from ascii if: 1st load,
            # or dump load error,
            # or dump older than ascii
            if data is None:
                self.load_from_ascii(dict_filename)
                if nodump is False:
                    dp.save_as_dump(self._dict)
            else:
                self._dict = data

    # -----------------------------------------------------------------------

    def get_filename(self) -> str:
        """Return the name of the file from which the vocab comes from.

        :return: (str) The name of the file, or an empty string

        """
        return self._filename

    # -----------------------------------------------------------------------
    # Getters
    # -----------------------------------------------------------------------

    def is_key(self, entry: str) -> bool:
        """Return True if entry is exactly a key in the dictionary.

        :param entry: (str) Unicode string.
        :return: (bool)

        """

        return u(entry) in self._dict

    # -----------------------------------------------------------------------

    def is_value(self, entry: str) -> bool:
        """Return True if entry is a value in the dictionary.

        :param entry: (str) Unicode string.
        :return: (bool)

        """
        s = sppasDictRepl.format_token(entry)

        for v in self._dict.values():
            values = v.split(sppasDictRepl.REPLACE_SEPARATOR)
            for val in values:
                if val == s:
                    return True

        return False

    # -----------------------------------------------------------------------

    def is_value_of(self, key: str, entry: str) -> bool:
        """Return True if entry is a value of a given key in the dictionary.

        A key which is not in the dictionary has no value.

        :param key: (str) Unicode string.
        :param entry: (str) Unicode string.
        :return: (bool)

        """
        if self.is_unk(key) is True:
            return False

        s = sppasDictRepl.format_token(entry)
        v = self.get(key, "")
        values = v.split(sppasDictRepl.REPLACE_SEPARATOR)
        for val in values:
            if val == s:
                return True

        return False

    # -----------------------------------------------------------------------

    def is_unk(self, entry: str) -> bool:
        """Return True if entry is not a key in the dictionary.

        :param entry: (str) Unicode string.
        :return: (bool)

        """
        s = sppasDictRepl.format_token(entry)
        return s not in self._dict

    # -----------------------------------------------------------------------

    def is_empty(self) -> bool:
        """Return True if there is no entry in the dictionary.

        :return: (bool)

        """
        return len(self._dict) == 0

    # -----------------------------------------------------------------------

    def get(self, entry: str, substitution: str = "") -> str:
        """Return the value of a key of the dictionary or substitution.

        :param entry: (str) A token to find in the dictionary
        :param substitution: (str) String to return if token is missing of the dict
        :return: (str) The replacement or the substitution

        """
        s = sppasDictRepl.format_token(entry)
        return self._dict.get(s, substitution)

    # -----------------------------------------------------------------------

    def replace(self, key: str) -> str:
        """Return the value of a key or an empty string if it has no replacement.

        :param key: (str) A token to find in the dictionary
        :return: (str) The replacement or an empty string

        """
        return self.get(key)

    # -----------------------------------------------------------------------

    def replace_reversed(self, value: str) -> str:
        """Return the key(s) of a value or an empty string.

        :param value: (str) Value to search
        :return: (str) All keys, separated by '|', or an empty string if value does not exists

        """
        s = sppasDictRepl.format_token(value)
        # hum... of course, a value can have more than 1 key!
        keys = []
        for k, v in self._dict.items():
            values = v.split(sppasDictRepl.REPLACE_SEPARATOR)
            for val in values:
                if val == s:
                    keys.append(k)

        if len(keys) == 0:
            return ""

        return sppasDictRepl.REPLACE_SEPARATOR.join(keys)

    # -----------------------------------------------------------------------

    @staticmethod
    def format_token(entry: str) -> str:
        """Remove the CR/LF, tabs, multiple spaces and others.

        :param entry: (str) A token
        :return: (str) The formatted token

        """
        return sppasUnicode(entry).to_strip()

    # -----------------------------------------------------------------------
    # Setters
    # -----------------------------------------------------------------------

    def add(self, token: str, repl: str) -> None:
        """Add a new key,value into the dict.

        Add as a new pair or append the value to the existing one with
        a "|" used as separator. A value the key already has is not added.

        Both token and repl are converted to unicode (if any) and strip.

        :param token: (str) String of the token to add
        :param repl: (str) The replacement token

        """
        key = sppasDictRepl.format_token(token)
        value = sppasDictRepl.format_token(repl)

        if key in self._dict:
            # Append the values the key does not have
            values = self._dict[key].split(sppasDictRepl.REPLACE_SEPARATOR)
            for new_value in value.split(sppasDictRepl.REPLACE_SEPARATOR):
                if new_value not in values:
                    values.append(new_value)
            value = sppasDictRepl.REPLACE_SEPARATOR.join(values)

        self._dict[key] = value

    # -----------------------------------------------------------------------

    def pop(self, entry: str) -> None:
        """Remove an entry, as key.

        :param entry: (str) unicode string of the entry to remove

        """
        s = sppasDictRepl.format_token(entry)
        if s in self._dict:
            self._dict.pop(s)

    # -----------------------------------------------------------------------

    def remove(self, entry: str) -> None:
        """Remove an entry, as key or value.

        :param entry: (str) unicode string of the entry to remove

        """
        s = sppasDictRepl.format_token(entry)
        to_pop = list()
        for k in self._dict.keys():
            if k == s or self.is_value_of(k, entry):
                to_pop.append(k)

        for k in to_pop:
            self._dict.pop(k)

    # -----------------------------------------------------------------------
    # File
    # -----------------------------------------------------------------------

    def load_from_ascii(self, filename: str) -> None:
        """Load a replacement dictionary from an ascii file.

        :param filename: (str) Replacement dictionary file name
        :raises: FileIOError: the file can't be read
        :raises: FileUnicodeError: the file has not the expected encoding

        """
        lines = sppasResourceFile(filename).read_lines()

        self._filename = filename
        for line in lines:
            line = " ".join(line.split())
            if len(line) == 0:
                continue

            tab_line = line.split()
            if len(tab_line) < 2:
                continue

            # Add (or modify) the entry in the dict
            key = tab_line[0]
            value = sppasDictRepl.REPLACE_SEPARATOR.join(tab_line[1:])
            self.add(key, value)

    # -----------------------------------------------------------------------

    def save_as_ascii(self, filename: str) -> bool:
        """Save the replacement dictionary.

        If the dictionary can't be written, the error is logged and the file,
        if it exists, does not change.

        :param filename: (str) Replacement dictionary file name
        :return: (bool) The dictionary is written

        """
        lines = list()
        for entry, value in sorted(self._dict.items(), key=lambda x: x[0]):
            for v in value.split(sppasDictRepl.REPLACE_SEPARATOR):
                lines.append("{:s} {:s}\n".format(entry, v.strip()))

        try:
            sppasResourceFile(filename).write_text("".join(lines))
        except Exception as e:
            logging.error("Saving the dictionary {:s} failed: {:s}".format(filename, str(e)))
            return False

        return True

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __str__(self) -> str:
        return str(self._dict)

    # -----------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self._dict)

    # -----------------------------------------------------------------------

    def __contains__(self, item: str) -> bool:
        s = sppasDictRepl.format_token(item)
        return s in self._dict

    # ------------------------------------------------------------------------

    def __iter__(self):
        for a in self._dict:
            yield a

    # ------------------------------------------------------------------------

    def __getitem__(self, item: str) -> str:
        s = sppasDictRepl.format_token(str(item))
        return self._dict[s]
