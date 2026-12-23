# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.resources.mapping.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Mapping table.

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

    Copyright (C) 2011-2024  Brigitte Bigi, CNRS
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
import logging

from .dictrepl import sppasDictRepl

# ----------------------------------------------------------------------------


class sppasMapping(sppasDictRepl):
    """Class to manage mapping tables.

    A mapping is an extended replacement dictionary.
    sppasMapping is used for the management of a mapping table of any set
    of strings.

    """

    DEFAULT_SEP = (";", ",", "\n", " ", ".", "|", "+", "-")

    def __init__(self, dict_name: str | None = None):
        """Create a new sppasMapping instance.

        :param dict_name: (str|None) File name with the mapping data (2 columns)

        """
        super(sppasMapping, self).__init__(dict_name, nodump=True)

        self._keep_miss = True  # remove or not missing values
        self._reverse = False   # will replace value by key instead of by value
        self._miss_symbol = ""  # Symbol to be used if keep_miss is False

    # -----------------------------------------------------------------------

    def get_reverse(self) -> bool:
        """Return the boolean value of reverse member.

        :return: (bool)

        """
        return self._reverse

    # -----------------------------------------------------------------------

    def get_miss_symbol(self) -> str:
        """Return the symbol to be used if keep_miss is False.

        :return: (str)

        """
        return self._miss_symbol

    # -----------------------------------------------------------------------
    # Methods to fix options
    # -----------------------------------------------------------------------

    def set_keep_miss(self, keep_miss: bool) -> None:
        """Fix the keep_miss option.

        :param keep_miss: (bool) If keep_miss is set to True, each missing
        entry is kept without change; instead each missing entry is replaced
        by a specific symbol.

        """
        self._keep_miss = keep_miss

    # -----------------------------------------------------------------------

    def set_reverse(self, reverse: bool) -> None:
        """Fix the reverse option.

        :param reverse: (bool) If replace is set to True, the mapping will
        replace value by key instead of replacing key by value.

        """
        self._reverse = reverse

    # -----------------------------------------------------------------------

    def set_miss_symbol(self, symbol: str) -> None:
        """Fix the symbol to be used if keep_miss is False.

        :param symbol: (str) US-ASCII symbol to be used in case of a symbol
        is missing of the mapping table.

        """
        self._miss_symbol = str(symbol)

    # -----------------------------------------------------------------------
    # Mapping entries
    # -----------------------------------------------------------------------

    def map_entry(self, entry: str) -> str:
        """Map an entry (a key or a value).

        :param entry: (str) Input string to map
        :return: (str) The mapped entry

        """
        if self.is_empty() is True:
            return entry

        if self._reverse is False:
            if self.is_key(entry):
                return self.get(entry)
        else:
            s = self.replace_reversed(entry)
            if len(s) > 0:
                return s

        if self._keep_miss is False:
            return self._miss_symbol

        return entry

    # -----------------------------------------------------------------------

    def map(self, mstr: str, delimiters: list | tuple = DEFAULT_SEP, separator: str = "") -> str:
        """Run the Mapping process on an input string.

        :param mstr: (str) Input string to map
        :param delimiters: (list|tuple) List of character delimiters. Default is:\
               [';', ',', ' ', '.', '|', '+', '-']
        :param separator: (str) Used to separate parts of the mapped result
        (when longest matching algorithm was used to map a string)
        :return: (str) The mapped string

        """
        if self.is_empty() is True:
            return mstr

        tab = []
        if len(delimiters) > 0:
            # Suppose that some punctuation are like a separator
            # and we have to replace all strings between them
            pattern = "|".join(map(re.escape, delimiters))
            pattern = "(" + pattern + ")\\s*"
            tab = re.split(pattern, mstr)

        else:
            # No delimiters: we apply a longest matching to map.
            j = 0
            maxi = len(mstr)
            while j < maxi:
                i = maxi
                while i > (j+1) and self.__has_mapping(mstr[j:i]) is False:
                    i -= 1
                tab.append(mstr[j:i])
                j = i

        map_tab = []
        for v in tab:
            # There's nothing to map before, after or between the delimiters
            if v in delimiters or len(v) == 0:
                map_tab.append(v)
            else:
                mapped = self.map_entry(v)
                if mapped == self._miss_symbol:
                    logging.debug('In {:s}, missing symbol {:s}. '
                                  'Mapped into {:s}.'
                                  ''.format(mstr, v, mapped))
                map_tab.append(mapped)

        return separator.join(map_tab)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __has_mapping(self, entry: str) -> bool:
        """Return True if an entry is in the mapping table.

        :param entry: (str) A key, or a value if the mapping is reversed
        :return: (bool)

        """
        if self._reverse is False:
            return self.is_key(entry)

        return len(self.replace_reversed(entry)) > 0
