# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.resources.wordstrain.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A very simplified but multilingual lemmatizer.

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

from .dictrepl import sppasDictRepl
from .resourcefile import sppasResourceFile

# ---------------------------------------------------------------------------


class sppasWordStrain(sppasDictRepl):
    """Sort of basic lemmatization.

    """

    def __init__(self, filename: str | None = None):
        """Create a WordStain instance.

        :param filename: (str|None) 2 or 3 columns file with word/freq/wordstrain

        """
        super(sppasWordStrain, self).__init__(dict_filename=None, nodump=True)
        self.load(filename)

    # -----------------------------------------------------------------------

    def load(self, filename: str | None) -> None:
        """Load word substitutions from a file.

        Replace the existing substitutions, except if the file can't be read.
        The number of columns is the one of the first line which is not empty.

        :param filename: (str|None) 2 or 3 columns file with word/freq/replacement
        :raises: FileIOError: the file can't be read
        :raises: FileUnicodeError: the file has not the expected encoding

        """
        if filename is None:
            return

        lines = sppasResourceFile(filename).read_lines()
        self._dict = dict()

        columns = list()
        for line in lines:
            columns = line.split()
            if len(columns) > 0:
                break

        if len(columns) < 3:
            self.load_from_ascii(filename)
        else:
            self.__load_with_freq(filename)

    # -----------------------------------------------------------------------

    def __load_with_freq(self, filename: str) -> None:
        """Load a replacement dictionary from a 3-columns ascii file.

        A line without a replacement, or with a frequency which is not an
        integer, is ignored: it is logged, and a warning gives the number of
        ignored lines of the file.

        :param filename: (str) Replacement dictionary file name

        """
        resource = sppasResourceFile(filename)
        lines = resource.read_lines()

        self._filename = filename
        frequency = {}
        ignored = list()
        for number, line in enumerate(lines, 1):
            line = " ".join(line.split())
            if len(line) == 0:
                continue

            tab_line = line.split()
            if len(tab_line) < 3:
                ignored.append((number, line))
                continue

            # To add (or modify) the entry in the dict:
            # Search for a previous token in the dictionary...
            key = tab_line[0].lower()
            try:
                freq = int(tab_line[1])
            except ValueError:
                ignored.append((number, line))
                continue
            value = sppasDictRepl.REPLACE_SEPARATOR.join(tab_line[2:])

            # does such entry already exists?
            if key in frequency:
                # does the new one is more frequent?
                if freq > frequency[key]:
                    # replace the old one by the new one
                    frequency[key] = freq
                    self.pop(key)
                    self.add(key, value)
            else:
                # add the new entry
                frequency[key] = freq
                self.add(key, value)

        resource.warn_ignored_lines(ignored, "without a frequency or without a replacement")
