"""
:filename: sppas.ui.swapp.app_tailorphon.models.ipa_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The dictionaries in IPA of the Tailorphon application.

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
import itertools
import os
import re
import tempfile
import unicodedata

from sppas.core.config import separators
from sppas.core.config import sg
from sppas.core.coreutils import sppasTypeError
from sppas.src.analysis import sppasDictPronStats
from sppas.src.resources import sppasDictPron
from sppas.src.resources import sppasMapping
from sppas.src.resources.resourcefile import sppasResourceFile

# ---------------------------------------------------------------------------


class swappIPAModel:
    """Convert a dictionary written in IPA into X-SAMPA, and the other way around.

    The dictionaries of SPPAS are in X-SAMPA. A user can import a dictionary in
    IPA, or export one: its phonemes are replaced by the use of the table of
    phonemes SPPAS provides. A phoneme which is not in this table is left as it is.

    It is done in two steps, because of the meta-phonemes. A meta-phoneme stands
    for several phonemes, and it is written in IPA with "|" between them, like
    "a|ɑ". The same character separates the pronunciation variants of a
    sppasDictPron. The meta-phonemes are then replaced in the text of the file,
    before it is read as a dictionary, or after it was written as one; the other
    phonemes are replaced in the dictionary.

    The same symbol can be encoded in two ways in Unicode when it has a
    diacritic: with a single character (NFC), or with a letter then its diacritic
    (NFD). Both are searched for.

    """

    def __init__(self, phonemes: list):
        """Create the reading of a dictionary in IPA.

        :param phonemes: (list of dict) What SPPAS says of each phoneme it provides, by the name of its columns
        :raises: sppasTypeError: The phonemes are not a list of dictionaries

        """
        if isinstance(phonemes, list) is False:
            raise sppasTypeError(phonemes, "list")

        for _phoneme in phonemes:
            if isinstance(_phoneme, dict) is False:
                raise sppasTypeError(_phoneme, "dict")

        self.__phonemes = list(phonemes)

    # -----------------------------------------------------------------------

    def read(self, source: str) -> sppasDictPron:
        """Read a dictionary in IPA, whose meta-phonemes are written in X-SAMPA.

        A meta-phoneme is written in IPA with "|" between its phonemes. This
        character separates the pronunciations in a sppasDictPron: the
        meta-phonemes are replaced in a copy of the file, which is read.

        :param source: (str) Name of the file of the dictionary, with its path
        :raises: OSError: The file cannot be opened
        :raises: UnicodeDecodeError: The file has not the expected encoding
        :raises: FileFormatError: The file is an XML one
        :return: (sppasDictPron)

        """
        with open(source, "r", encoding=sg.__encoding__, newline="") as _fd:
            _content = _fd.read()

        _content = swappIPAModel.__replace(_content, self.__get_meta_phonemes())

        # A sppasDictPron can only be read from a file. The one of the user is never written: a copy is.
        with tempfile.TemporaryDirectory() as _folder:
            _copy = os.path.join(_folder, os.path.basename(source))

            with open(_copy, "w", encoding=sg.__encoding__, newline="") as _fd:
                _fd.write(_content)

            return sppasDictPron(_copy, nodump=True)

    # -----------------------------------------------------------------------

    def get_in_xsampa(self, dictionary: sppasDictPron) -> sppasDictPron:
        """Return a dictionary in IPA, once its phonemes are written in X-SAMPA.

        :param dictionary: (sppasDictPron) The dictionary in IPA
        :return: (sppasDictPron)

        """
        return dictionary.map_phones(self.__get_mapping(dictionary))

    # -----------------------------------------------------------------------

    def write(self, dictionary: sppasDictPron, filename: str) -> None:
        """Write a dictionary in IPA, in the HTK-ASCII format, whole, or not at all.

        :param dictionary: (sppasDictPron) The dictionary, in X-SAMPA
        :param filename: (str) Name of the file, with its path
        :raises: OSError: The file cannot be written

        """
        _symbols = self.__get_ipa_symbols(dictionary)

        # The meta-phonemes in IPA can't be in a sppasDictPron: they are left in X-SAMPA at first.
        _mapping = sppasMapping()
        _meta_phonemes = dict()
        for _xsampa in _symbols:
            if separators.variants in _symbols[_xsampa]:
                _meta_phonemes[_xsampa] = _symbols[_xsampa]
            else:
                _mapping.add(_symbols[_xsampa], _xsampa)

        _dictionary = dictionary.map_phones(_mapping)

        # A sppasDictPron can only be written in a file. The meta-phonemes are replaced in its text.
        with tempfile.TemporaryDirectory() as _folder:
            _made = os.path.join(_folder, os.path.basename(filename))
            if _dictionary.save_as_ascii(_made) is False:
                raise OSError(_made)

            with open(_made, "r", encoding=sg.__encoding__, newline="") as _fd:
                _content = _fd.read()

        _content = swappIPAModel.__replace(_content, _meta_phonemes)
        sppasResourceFile(filename).write_text(_content)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __replace(content: str, symbols: dict) -> str:
        """Return the text of a dictionary once some phonemes of its pronunciations are replaced.

        :param content: (str) The text of the file of a dictionary
        :param symbols: (dict) key=a phoneme, value=what it is replaced with
        :return: (str)

        """
        if len(symbols) == 0:
            return content

        # A phoneme is replaced only if it is a whole symbol: it is preceded by a whitespace or by the bracket
        # which ends the token, and it is followed by a whitespace or by the end of the file.
        _escaped = [re.escape(_symbol) for _symbol in symbols]
        _pattern = r"(?<=[ \t\]])(?:{})(?=\s|$)".format("|".join(_escaped))

        return re.sub(_pattern, lambda found: symbols[found.group()], content)

    # -----------------------------------------------------------------------

    def __get_ipa_symbols(self, dictionary: sppasDictPron) -> dict:
        """Return the IPA symbol of each phoneme of a dictionary in X-SAMPA.

        A phoneme with no IPA symbol is not in it, neither is the one whose
        symbol has the character which separates the phonemes: it would be read
        as two of them.

        :param dictionary: (sppasDictPron) The dictionary in X-SAMPA
        :return: (dict) key=X-SAMPA symbol, value=IPA symbol, with "|" between the phonemes of a meta-phoneme

        """
        _used = swappIPAModel.__get_symbols(dictionary)
        _symbols = dict()
        for _phoneme in self.__phonemes:
            _xsampa = _phoneme["X-SAMPA"]
            _ipa = unicodedata.normalize("NFC", _phoneme["IPA"])
            _members = _ipa.split(separators.variants)

            if _xsampa not in _used or "" in _members or separators.phonemes in _ipa:
                continue

            # When the table has a symbol several times, its first line is the one which is used.
            if _xsampa not in _symbols:
                _symbols[_xsampa] = _ipa

        return _symbols

    # -----------------------------------------------------------------------

    def __get_meta_phonemes(self) -> dict:
        """Return the X-SAMPA symbol of each way to write a meta-phoneme in IPA.

        A symbol with a diacritic is one character or two: both are given.
        Its phonemes are in any order: "a|ɑ" and "ɑ|a" are the same one.

        :return: (dict) key=IPA symbol, value=X-SAMPA symbol

        """
        _written = dict()
        for _phoneme in self.__phonemes:
            _members = _phoneme["IPA"].split(separators.variants)

            # Neither a simple phoneme nor a symbol which is "|" itself is a meta-phoneme.
            if len(_members) < 2 or "" in _members:
                continue

            for _ordered in itertools.permutations(_members):
                for _form in ("NFC", "NFD"):
                    _symbol = unicodedata.normalize(_form, separators.variants.join(_ordered))
                    _written[_symbol] = _phoneme["X-SAMPA"]

        return _written

    # -----------------------------------------------------------------------

    def __get_mapping(self, dictionary: sppasDictPron) -> sppasMapping:
        """Return the table which gives the X-SAMPA symbol of each phoneme of a dictionary in IPA.

        The other phonemes are not in the table, which is entirely searched
        for each phoneme of each pronunciation.

        When X-SAMPA has two ways to write a phoneme, it is the first one. A
        symbol with a character which separates the phonemes or the
        pronunciations can't be in a pronunciation: it is not in the table.

        :param dictionary: (sppasDictPron) The dictionary in IPA
        :return: (sppasMapping)

        """
        _symbols = swappIPAModel.__get_symbols(dictionary)
        _mapping = sppasMapping()
        for _phoneme in self.__phonemes:
            _xsampa = _phoneme["X-SAMPA"]
            _ipa = unicodedata.normalize("NFC", _phoneme["IPA"])

            # The table is limited to the phonemes of the dictionary, because it is entirely searched for each
            # phoneme of each pronunciation.
            if _ipa not in _symbols or separators.phonemes in _xsampa or separators.variants in _xsampa:
                continue

            # When several X-SAMPA symbols exist for the same phoneme, the first one is used: the next ones
            # are ignored because the phoneme is no longer in the set.
            _symbols.remove(_ipa)

            for _form in ("NFC", "NFD"):
                _mapping.add(_xsampa, unicodedata.normalize(_form, _ipa))

        return _mapping

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_symbols(dictionary: sppasDictPron) -> set:
        """Return the phonemes of a dictionary.

        :param dictionary: (sppasDictPron) The dictionary
        :return: (set of str)

        """
        _symbols = set()
        for _token, _pronunciation in sppasDictPronStats(dictionary).get_tokens():
            for _symbol in _pronunciation.split(separators.phonemes):
                _symbols.add(unicodedata.normalize("NFC", _symbol))

        # An entry with no pronunciation gives an empty string, which is not a phoneme.
        _symbols.discard("")

        return _symbols
