"""
:filename: sppas.src.resources.dictpron.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Pronunciation dictionary resource model.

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

import logging
import os
import shutil
import warnings

from sppas.core.config import symbols
from sppas.core.config import sg
from sppas.core.config import separators
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasUnicode
from sppas.core.coreutils import sppasValueError

from .dumpfile import sppasDumpFile
from .resourcesexc import FileIOError, FileUnicodeError, FileFormatError

# ---------------------------------------------------------------------------


class sppasDictPron:
    """Pronunciation dictionary manager.

    A pronunciation dictionary contains a list of tokens, each one with a list
    of possible pronunciations.

    sppasDictPron can load the dictionary from an HTK-ASCII file. Each line of
    such file looks like the following:
        acted [acted] { k t e d
        acted(2) [acted] { k t i d
    The first columns indicates the tokens, eventually followed by the variant
    number into parentheses. The second column (with brackets) is ignored. It
    should contain the token. Other columns are the phones separated by
    whitespace. sppasDictPron accepts missing variant numbers, empty brackets,
    or missing brackets. A line without a token or without a pronunciation is
    ignored, with a warning.

        >>> d = sppasDictPron('eng.dict')
        >>> d.add_pron('acted', '{ k t e')
        >>> d.add_pron('acted', '{ k t i')

    Then, the phonetization of a token can be accessed with get_pron() method:

        >>> print(d.get_pron('acted'))
        >>>{-k-t-e-d|{-k-t-i-d|{-k-t-e|{-k-t-i

    The following convention is adopted to represent the pronunciation
    variants:

        - '-' separates the phones (X-SAMPA standard)
        - '|' separates the variants

    Notice that tokens in the dict are case-insensitive.

    The entries are always given in the alphabetical order, whatever the one
    of the file, and an added token is at its place:

        >>> d = sppasDictPron()
        >>> d.add_pron('b', 'b i')
        >>> d.add_pron('a', 'e I')
        >>> list(d)
        >>> ['a', 'b']

    """

    def __init__(self, dict_filename=None, nodump=False):
        """Create a sppasDictPron instance.

        A dump file is a binary version of the dictionary, which is loaded
        much faster than the original ASCII one.

        :param dict_filename: (str) Name of the file of the pronunciation dict
        :param nodump: (bool) Create or not a dump file.

        """
        self._filename = ""

        # The pronunciation dictionary, and whether its entries are sorted.
        # They are sorted when their order is asked for, and not at each
        # addition: adding many tokens sorts them only once.
        self._dict = dict()
        self.__sorted = False

        # Either read the dictionary from a dumped file or from the original
        # ASCII one.
        if dict_filename is not None:

            self._filename = dict_filename
            dp = sppasDumpFile(dict_filename)
            data = None

            # Try first to get the dict from a dump file, which is faster
            if nodump is False:
                data = dp.load_from_dump()

            # Load from ascii if:
            # 1st load, or, dump load error, or dump older than ascii
            if data is None:
                self.load(dict_filename)
                if nodump is False:
                    self.__sort()
                    dp.save_as_dump(self._dict)
            else:
                self._dict = data

    # -----------------------------------------------------------------------
    # Getters
    # -----------------------------------------------------------------------

    def get_filename(self):
        """Return the name of the file from which the dict comes from."""
        return self._filename

    # -----------------------------------------------------------------------

    def get_unkstamp(self):
        """Return the unknown words stamp.

        If the default symbol is not in the pronunciation dictionary, this
        method returns "sil".

        """
        if self._dict.get(symbols.unk, None) is None:
            return "sil"
        return symbols.unk

    # -----------------------------------------------------------------------

    def get(self, entry, substitution=symbols.unk):
        """Return the pronunciations of an entry in the dictionary.

        :param entry: (str) A token to find in the dictionary
        :param substitution: (str) String to return if token is missing of dict
        :return: Unicode of the pronunciations or the substitution.

        """
        s = sppasDictPron.format_token(entry)
        return self._dict.get(s, substitution)

    # -----------------------------------------------------------------------

    def get_pron(self, entry):
        """Return the pronunciations of an entry in the dictionary.

        :param entry: (str) A token to find in the dictionary
        :return: Unicode of the pronunciations or the unknown stamp.

        """
        s = sppasDictPron.format_token(entry)
        p = self._dict.get(s, None)
        if p is None:
            return self.get_unkstamp()
        return p

    # -----------------------------------------------------------------------

    def is_unk(self, entry):
        """Return True if an entry is unknown (not in the dictionary).

        :param entry: (str) A token to find in the dictionary
        :return: (bool)

        """
        return sppasDictPron.format_token(entry) not in self._dict

    # -----------------------------------------------------------------------

    def is_pron_of(self, entry, pron):
        """Return True if pron is a pronunciation of entry.

        Phonemes of pron are separated by "-".

        :param entry: (str) An Unicode token to find in the dictionary
        :param pron: (str) An Unicode pronunciation
        :return: (bool)

        """
        s = sppasDictPron.format_token(entry)

        if s in self._dict:
            p = sppasUnicode(pron).to_strip()
            return p in self._dict[s].split(separators.variants)

        return False

    # -----------------------------------------------------------------------

    @staticmethod
    def format_token(entry):
        """Remove the CR/LF, tabs, multiple spaces and others... and lowerise.

        :param entry: (str) a token
        :return: formatted token

        """
        t = sppasUnicode(entry).to_strip()
        return sppasUnicode(t).to_lower()

    # -----------------------------------------------------------------------
    # Setters
    # -----------------------------------------------------------------------

    def add_pron(self, token, pron):
        """Add a token/pron to the dict.

        A new token is at its place in the alphabetical order. A token which
        has pronunciations does not get an empty one, nor one it already has.

        :param token: (str) Unicode string of the token to add
        :param pron: (str) A pronunciation in which the phonemes are separated by whitespace

        """
        self.__add(sppasDictPron.format_token(token), sppasDictPron.__format_pron(pron))

    # -----------------------------------------------------------------------

    def remove(self, entry):
        """Remove an entry, with all its pronunciations.

        :param entry: (str) A token to find in the dictionary
        :raises: sppasKeyError: The entry is not in the dictionary

        """
        s = sppasDictPron.format_token(entry)
        if s not in self._dict:
            raise sppasKeyError("dictionary", entry)

        self._dict.pop(s)

    # -----------------------------------------------------------------------

    def remove_pron(self, token, pron):
        """Remove a pronunciation of a token.

        A token has at least one pronunciation: when it loses the last one,
        the token is removed from the dictionary.

        :param token: (str) A token to find in the dictionary
        :param pron: (str) A pronunciation in which the phonemes are separated by whitespace or by "-"
        :raises: sppasKeyError: The token is not in the dictionary, or it does not have this pronunciation

        """
        variants = self.__get_variants_with(token, pron)
        variants.remove(sppasDictPron.__format_pron(pron))

        if len(variants) == 0:
            self.remove(token)
        else:
            self._dict[sppasDictPron.format_token(token)] = separators.variants.join(variants)

    # -----------------------------------------------------------------------

    def replace_pron(self, token, pron, new_pron):
        """Replace a pronunciation of a token by another one, at the same rank.

        :param token: (str) A token to find in the dictionary
        :param pron: (str) A pronunciation in which the phonemes are separated by whitespace or by "-"
        :param new_pron: (str) The pronunciation which takes its place, written the same way
        :raises: sppasKeyError: The token is not in the dictionary, or it does not have this pronunciation
        :raises: sppasValueError: The new pronunciation is empty, or the token already has it

        """
        variants = self.__get_variants_with(token, pron)
        new_variant = sppasDictPron.__format_pron(new_pron)
        if len(new_variant) == 0 or new_variant in variants:
            raise sppasValueError("pronunciation", new_pron)

        variants[variants.index(sppasDictPron.__format_pron(pron))] = new_variant
        self._dict[sppasDictPron.format_token(token)] = separators.variants.join(variants)

    # -----------------------------------------------------------------------

    def map_phones(self, map_table):
        """Create a new dictionary by changing the phoneme strings.

        Perform changes depending on a mapping table.

        :param map_table: (Mapping) A mapping table
        :return: a sppasDictPron instance with mapped phones

        """
        reverse = map_table.get_reverse()
        map_table.set_reverse(True)
        delimiters = [separators.variants, separators.phonemes]
        new_dict = sppasDictPron()

        try:
            for key, value in self._dict.items():
                new_dict._dict[key] = map_table.map(value, delimiters)
        finally:
            map_table.set_reverse(reverse)

        return new_dict

    # -----------------------------------------------------------------------
    # File management
    # -----------------------------------------------------------------------

    def load(self, filename):
        """Load a pronunciation dictionary from an HTK-ASCII file.

        :param filename: (str) Pronunciation dictionary file name
        :raises: FileIOError: the file can't be read
        :raises: FileUnicodeError: the file has not the expected encoding
        :raises: FileFormatError: the file is an XML one

        """
        self.load_from_ascii(filename)
        self._filename = filename

    # -----------------------------------------------------------------------

    def load_from_ascii(self, filename):
        """Load a pronunciation dictionary from an HTK-ASCII file.

        A line without a token or without a pronunciation is ignored: it is
        logged, and a warning gives the number of ignored lines of the file.

        :param filename: (str) Pronunciation dictionary file name
        :raises: FileIOError: the file can't be read
        :raises: FileUnicodeError: the file has not the expected encoding
        :raises: FileFormatError: the file is an XML one

        """
        try:
            with open(filename, 'r', encoding=sg.__encoding__, newline="") as fd:
                lines = fd.readlines()
        except UnicodeDecodeError:
            raise FileUnicodeError(filename)
        except Exception:
            raise FileIOError(filename)

        if len(lines) > 0 and lines[0].startswith("<?xml") is True:
            raise FileFormatError(1, lines[0].strip())

        ignored = 0
        for number, line in enumerate(lines, 1):
            line = sppasDictPron.__strip(line)
            if len(line) == 0:
                continue

            entry, pron = sppasDictPron.__parse_line(line)
            if len(entry) == 0 or len(pron) == 0:
                logging.warning("{:s}: {:s}".format(filename, str(FileFormatError(number, line))))
                ignored += 1
            else:
                self.__add(entry, pron)

        if ignored > 0:
            warnings.warn("{:s}: {:d} ignored line(s), without a token or without a pronunciation."
                          "".format(filename, ignored), stacklevel=2)

    # -----------------------------------------------------------------------

    def save_as_ascii(self,
                      filename,
                      with_variant_nb=True,
                      with_filled_brackets=True):
        """Save the pronunciation dictionary in HTK-ASCII format.

        If the dictionary can't be written, the error is logged and the file,
        if it exists, does not change.

        :param filename: (str) Dictionary file name
        :param with_variant_nb: (bool) Write the variant number or not
        :param with_filled_brackets: (bool) Fill the bracket with the token
        :return: (bool) The dictionary is written

        """
        # The file a link refers to is replaced, and not the link.
        target = os.path.realpath(filename)
        written = "{:s}.{:d}.tmp".format(target, os.getpid())
        try:
            with open(written, 'w', encoding=sg.__encoding__, newline="") as output:
                for entry in self:
                    brackets = entry
                    if with_filled_brackets is False:
                        brackets = ""

                    for i, variant in enumerate(self._dict[entry].split(separators.variants), 1):
                        variant_nb = ""
                        if i > 1 and with_variant_nb is True:
                            variant_nb = "({:d})".format(i)
                        output.write("{:s}{:s} [{:s}] {:s}\n".format(
                            entry, variant_nb, brackets, variant.replace(separators.phonemes, " ")))

            if os.path.exists(target) is True:
                shutil.copymode(target, written)
            os.replace(written, target)

        except Exception as e:
            logging.error("Saving the dictionary {:s} failed: {:s}".format(filename, str(e)))
            if os.path.exists(written) is True:
                os.remove(written)
            return False

        return True

    # ------------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------------

    def __sort(self):
        """Sort the entries in the alphabetical order, if they are not."""
        if self.__sorted is False:
            self._dict = dict(sorted(self._dict.items(), key=lambda x: x[0]))
            self.__sorted = True

    # ------------------------------------------------------------------------

    def __add(self, entry, pron):
        """Add a pronunciation to an entry, both already formatted.

        :param entry: (str) A formatted token
        :param pron: (str) A pronunciation in which the phonemes are separated by "-"

        """
        if entry not in self._dict:
            self._dict[entry] = pron
            self.__sorted = False
        elif len(self._dict[entry]) == 0:
            self._dict[entry] = pron
        elif len(pron) > 0 and pron not in self._dict[entry].split(separators.variants):
            self._dict[entry] += separators.variants + pron

    # ------------------------------------------------------------------------

    @staticmethod
    def __strip(text):
        """Return a text without multiple whitespace, nor the mark of its encoding.

        It gives the same result as sppasUnicode().to_strip(), but faster: it
        is called several times for each line of a file.

        :param text: (str)
        :return: (str)

        """
        return " ".join(text.split()).replace("\ufeff", "")

    # ------------------------------------------------------------------------

    @staticmethod
    def __parse_line(line):
        """Return the token and the pronunciation of a line.

        The token is before the "[", and the pronunciation is after the "]".
        A missing bracket is replaced by the first whitespace.

        :param line: (str) A line of an HTK-ASCII file, without multiple whitespace
        :return: (tuple) The formatted token and its pronunciation; one of them is empty if it is missing

        """
        i = line.find("[")
        if i == -1:
            i = line.find(" ")
        if i == -1:
            i = len(line)
        entry = line[:i]
        columns = line[i:]
        j = columns.find("]")
        if j == -1:
            j = columns.find(" ")
        if j == -1:
            j = len(columns)
        pron = columns[j+1:]

        # Phonetic variant of an entry (i.e. entry ends with (XX))
        i = entry.find("(")
        if i > -1 and ")" in entry[i:]:
            entry = entry[:i]

        return (sppasDictPron.__strip(entry).lower(),
                sppasDictPron.__strip(pron).replace(" ", separators.phonemes))

    # ------------------------------------------------------------------------

    @staticmethod
    def __format_pron(pron):
        """Return a pronunciation, its phonemes separated as in the dictionary.

        :param pron: (str) A pronunciation in which the phonemes are separated by whitespace or by "-"
        :return: (str)

        """
        return sppasUnicode(pron).to_strip().replace(" ", separators.phonemes)

    # ------------------------------------------------------------------------

    def __get_variants_with(self, token, pron):
        """Return the pronunciations of a token, which has the given one.

        :param token: (str) A token to find in the dictionary
        :param pron: (str) One of its pronunciations
        :raises: sppasKeyError: The token is not in the dictionary, or it does not have this pronunciation
        :return: (list of str)

        """
        s = sppasDictPron.format_token(token)
        if s not in self._dict:
            raise sppasKeyError("dictionary", token)

        variants = self._dict[s].split(separators.variants)
        if sppasDictPron.__format_pron(pron) not in variants:
            raise sppasKeyError(token, pron)

        return variants

    # ------------------------------------------------------------------------
    # Overloads
    # ------------------------------------------------------------------------

    def __len__(self):
        return len(self._dict)

    # ------------------------------------------------------------------------

    def __contains__(self, item):
        s = sppasDictPron.format_token(item)
        return s in self._dict

    # ------------------------------------------------------------------------

    def __iter__(self):
        """Iterate over the entries, in the alphabetical order."""
        self.__sort()
        for a in self._dict:
            yield a
