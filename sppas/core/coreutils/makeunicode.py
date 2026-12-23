# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.config.makeunicode.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Utilities for unicode.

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

makeunicode is useful for the compatibility of strings between
Python 2.7 and Python > 3.2.

>>> token = "  \n Ỹ  \t\r   ỏ  "
>>> sp = sppasUnicode(token)
>>> token = sp.to_strip()
>>> token == u('Ỹ ỏ')
>>> True

"""

from __future__ import unicode_literals
import sys
import re
import unicodedata

from sppas.core.config.settings import sg
from sppas.core.coreutils import sppasTypeError

# ---------------------------------------------------------------------------

"""Unicode conversion for Python 2.7."""

if sys.version_info < (3,):

    text_type = unicode
    binary_type = str
    basestring = basestring

    def u(x):
        """Convert to unicode using decode().

        :param x: a string
        :returns: a unicode string

        """
        # here we take care to not raise "AttributeError", like:
        # AttributeError: 'int' object has no attribute 'decode'
        s = str(x)
        try:
            return s.decode(sg.__encoding__)
        except UnicodeDecodeError:
            return s

    def b(x):
        """Convert to byte using encode().

        :param x: a unicode string
        :returns: a string

        """
        s = str(x)
        try:
            return s.encode(sg.__encoding__)
        except UnicodeDecodeError:
            return s

else:
    """Unicode conversion for Python > 3.2 """

    text_type = str
    binary_type = bytes
    basestring = str

    def u(x):
        """Convert to unicode: only the bytes have to be decoded.

        The bytes which are not the ones of a text can't be decoded: their
        representation is returned.

        :param x: (any) A string, some bytes, or any other data to convert
        :return: (str) A unicode string

        """
        if isinstance(x, bytes) is True:
            try:
                return x.decode(sg.__encoding__)
            except UnicodeDecodeError:
                return str(x)

        return str(x)

    def b(x):
        """Convert to bytes: the bytes are returned as they are.

        :param x: (any) A string, some bytes, or any other data to convert
        :return: (bytes) The encoded string

        """
        if isinstance(x, bytes) is True:
            return x

        return str(x).encode(sg.__encoding__)


# ---------------------------------------------------------------------------


class sppasUnicode(object):
    """Make a string as unicode and operates on it.

    """

    # The latin letters that Unicode does not decompose, and their replacement.
    __LATIN_LETTERS = {
        "œ": "oe", "Œ": "OE",
        "æ": "ae", "Æ": "AE",
        "ø": "o", "Ø": "O",
        "ß": "ss"
    }

    # -----------------------------------------------------------------------

    def __init__(self, entry):
        """Create a sppasUnicode instance.

        :param entry: (str or unicode or bytes in python 2)

        """
        if isinstance(entry, (binary_type, text_type)) is False:
            raise sppasTypeError(entry, type(entry))
        self._entry = entry

    # -----------------------------------------------------------------------

    def unicode(self):
        """Return the unicode string of the given entry.

        :returns: unicode

        """
        e = self._entry
        if isinstance(self._entry, binary_type):
            e = u(self._entry)
        return e

    # -----------------------------------------------------------------------

    def to_lower(self):
        """Return the unicode string with lower case.

        :returns: unicode

        """
        e = self.unicode()
        self._entry = e.lower()

        return self._entry

    # -----------------------------------------------------------------------

    def to_strip(self):
        """Strip the string.

        Remove also multiple whitespace, tab and CR/LF inside the string.

        :returns: unicode

        """
        # Remove multiple whitespace
        e = self.unicode()
        self._entry = re.sub("[\\s]+", r" ", e)

        # Remove whitespace at beginning and end
        if self._entry.startswith(" "):
            self._entry = re.sub("^[ ]+", r"", self._entry)
        if self._entry.endswith(' '):
            self._entry = re.sub("[ ]+$", r"", self._entry)
        if "\ufeff" in self._entry:
            self._entry = re.sub("\ufeff", r"", self._entry)

        return self._entry

    # ----------------------------------------------------------------------------

    def clear_whitespace(self):
        """Replace the whitespace by underscores.

        :returns: unicode

        """
        e = self.to_strip()
        e = re.sub('\\s', r'_', e)
        self._entry = e

        return self._entry

    # ------------------------------------------------------------------------

    def to_ascii(self):
        """Replace the non-ASCII characters by underscores.

        :returns: unicode

        """
        e = self.unicode()
        e = re.sub(r'[^\x00-\x7F]', "_", e)
        self._entry = e

        return self._entry

    # ------------------------------------------------------------------------

    def remove_diacritics(self):
        """Remove the diacritics and replace the letters œ, æ, ø and ß.

        These letters are replaced by "oe", "ae", "o" and "ss". All the other
        characters are kept.

        The diacritics are the characters of the Unicode block "Combining
        Diacritical Marks". The vowel signs of the scripts which have some,
        like Devanagari or Thai, are not in this block: they are kept.

        :example:
        >>> sppasUnicode("São Tomé 日本語").remove_diacritics()
        "Sao Tome 日本語"
        >>> sppasUnicode("cœur").remove_diacritics()
        "coeur"

        :returns: unicode

        """
        # Separate each letter from its diacritics
        e = unicodedata.normalize("NFD", self.unicode())
        e = re.sub("[\u0300-\u036F]", "", e)
        for letter in self.__LATIN_LETTERS:
            e = e.replace(letter, self.__LATIN_LETTERS[letter])
        # Compose again the characters which were separated and have no diacritic
        self._entry = unicodedata.normalize("NFC", e)

        return self._entry

    # ------------------------------------------------------------------------

    def is_restricted_ascii(self):
        """Check if the entry key is using only a-Z_ characters.

        :returns: (bool)

        """
        ra = re.sub(r'[^a-zA-Z0-9_]', '', self._entry)
        return self._entry == ra
