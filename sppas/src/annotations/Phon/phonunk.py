# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.Phon.phonunk.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Phonetization of an unknown entry.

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
from unicodedata import category

from sppas.core.coreutils import sppasUnicode
from sppas.src.resources import sppasDictPron

from .dagphon import sppasDAGPhonetizer

# ---------------------------------------------------------------------------

LIMIT_SIZE = 40  # Max nb of characters of an unknown entry

# ---------------------------------------------------------------------------


class sppasPhonUnk(object):
    """Perform a dictionary-based phonetization for unknown entries.

    Implements a language-independent algorithm to phonetize unknown tokens.
    The algorithm is based on the idea that given enough examples it
    should be possible to predict the pronunciation of unseen tokens purely
    by analogy. It consists in exploring the unknown token from left to
    right, then from right to left, and to find the longest strings in the
    dictionary. Since this algorithm uses the dictionary, the quality of
    such a phonetization strongly depends on this resource.

    :example:
    >>> d = { 'a':'a|aa', 'b':'b', 'c':'c|cc', 'abb':'abb', 'bac':'bac' }
    >>> p = sppasPhonUnk(d)

    """
    def __init__(self, pron_dict: sppasDictPron | dict) -> None:
        """Create a sppasPhonUnk instance.

        :param pron_dict: (sppasDictPron|dict) Key is a token, value is its phonetization.

        """
        self.prondict = pron_dict
        self.dagphon = sppasDAGPhonetizer(variants=4)

    # ------------------------------------------------------------------
    # Getters and Setters
    # ------------------------------------------------------------------

    def set_variants(self, v: int) -> None:
        """Fix the maximum number of variants.

        :param v: (int) If v is set to 0, all variants will be returned.

        """
        self.dagphon.set_variants(v)

    # -----------------------------------------------------------------------

    def get_phon(self, entry: str) -> str:
        """Return the phonetization of an unknown entry.

        :param entry: (str) the string to phonetize
        :raises: Exception: The word can NOT be phonetized
        :return: (str) The proposed phonetization, or an empty string if there is nothing to phonetize

        """
        _str = sppasUnicode(entry).to_strip()
        _str = sppasUnicode(_str).to_lower()
        # A combining mark is a part of the last letter: a vowel sign in Bengali.
        if len(_str) > 0 and _str[-1].isalnum() is False and category(_str[-1])[0] != "M":
            _str = _str[:-1]
        if len(_str) > 0 and _str[0].isalnum() is False:
            _str = _str[1:]
        if len(_str) == 0:
            return ""

        if len(entry) > LIMIT_SIZE:
            raise Exception

        # Find all pronunciations of segments with a longest matching algo.
        _tabstr = re.split("[-'_\\s]", _str)
        pronlr = ""
        pronrl = ""

        for s in _tabstr:
            plr = self.__recurslr(s)
            plr = plr.strip()
            if len(plr) > 0:
                pronlr = pronlr + " " + plr

            prl = self.__recursrl(s)
            prl = prl.strip()
            if len(prl) > 0:
                pronrl = pronrl + " " + prl

        pronlr = pronlr.strip()
        pronrl = pronrl.strip()

        # Create the output
        pron = ""
        if len(pronlr) > 0:
            if len(pronrl) > 0:
                pron = self.dagphon.decompose(pronlr, pronrl)
            else:
                pron = self.dagphon.decompose(pronlr)
        else:
            if len(pronrl) > 0:
                pron = self.dagphon.decompose(pronrl)

        if len(pron) > 0:
            return pron

        raise Exception

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __longestlr(self, entry: str) -> int:
        """Select the longest phonetization of an entry, from its start.

        :param entry: (str)
        :return: (int) Number of characters of the longest left string, or 0

        """
        i = len(entry)
        while i > 0:
            # Find in the dictionary a substring from 0 to i
            if entry[:i] in self.prondict:
                # Return index for the longest string
                return i
            i -= 1

        # Did not find any pronunciation for this entry!
        return 0

    # -----------------------------------------------------------------------

    def __recurslr(self, entry: str) -> str:
        """Recursive method to find a phonetization of a supposed unk entry.

        The longest strings are searched from left to right.

        :param entry: (str)
        :return: (str) The proposed phonetization. Whitespace separate segments.

        """
        if len(entry) == 0:
            return ""

        # LEFT:
        # ###########
        # Find the index of the longest left string that can be phonetized
        left = ""
        left_index = self.__longestlr(entry)
        # Nothing can be phonetized at the left part!
        if left_index == 0:
            _phonleft = ""
            left_index = 1
            left = ""
        else:
            # left is from the first to the leftindex character in str
            left = entry[:left_index]
            # Phonetize
            _phonleft = self.prondict.get(left, "")
            # The entire entry can be phonetized (nothing to do at right)
            if left_index == len(entry):
                return _phonleft

        # RIGHT:
        # ###########
        right = entry[left_index:len(entry)]
        if len(right) == 0:
            return _phonleft
        if right in self.prondict:
            _phonright = self.prondict.get(right)
        else:
            # If right part of the entry is unknown...
            # Use recursivity to phonetize
            _phonright = self.__recurslr(right)

        if len(_phonleft) > 0 and len(_phonright) > 0:
            return _phonleft + " " + _phonright

        return _phonright

    # -----------------------------------------------------------------------

    def __longestrl(self, entry: str) -> int:
        """Select the longest phonetization of an entry, from its end.

        :param entry: (str)
        :return: (int) Index of the first character of the longest right string, or the length of the entry

        """
        i = 0
        while i < len(entry):
            # Find in the dictionary a substring from i to the entry-length
            if entry[i:] in self.prondict:
                # Return index for the longest string
                return i
            i += 1

        # Did not find any pronunciation for this entry!
        return len(entry)

    # -----------------------------------------------------------------------

    def __recursrl(self, enrty: str) -> str:
        """Recursive method to find a phonetization of a supposed unk entry.

        The longest strings are searched from right to left.

        :param enrty: (str)
        :return: (str) The proposed phonetization. Whitespace separate segments.

        """
        if len(enrty) == 0:
            return ""

        # RIGHT:
        # ###########
        # Find the index of the longest right string that can be phonetized
        right = ""
        right_index = self.__longestrl(enrty)
        # Nothing can be phonetized at the right part!
        if right_index == len(enrty):
            _phonright = ""
            right_index = len(enrty)-1
            right = ""
        else:
            # right is from the end to the rightindex character in str
            right = enrty[right_index:]
            _phonright = self.prondict.get(right, "")
            # The entire entry can be phonetized (nothing to do at left)
            if right_index == 0:
                return _phonright

        # LEFT:
        # ###########
        left = enrty[0:right_index]
        if len(left) == 0:
            return _phonright
        if left in self.prondict:
            _phonleft = self.prondict.get(left)
        else:
            # If left part of the entry is unknown...
            # Use recursivity to phonetize
            _phonleft = self.__recursrl(left)

        if len(_phonleft) > 0 and len(_phonright) > 0:
            return _phonleft + " " + _phonright

        return _phonleft
