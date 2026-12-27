"""
:filename: sppas.ui.swapp.app_tailorphon.model.tailorphon_ipa.py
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
import itertools
import os
import re
import tempfile
import unicodedata

from sppas.core.config import separators
from sppas.core.config import sg
from sppas.src.analysis import sppasDictPronStats
from sppas.src.resources import sppasDictPron
from sppas.src.resources import sppasMapping

# ---------------------------------------------------------------------------


class swappIPADictionary:
    """Read a dictionary in IPA, and write it in X-SAMPA.

    The symbols of its phonemes are the ones SPPAS provides.

    """

    # The forms of a symbol with a diacritic, which is one character or two.
    __FORMS = ("NFC", "NFD")

    def __init__(self, phonemes: list):
        """Create the reading of a dictionary in IPA.

        :param phonemes: (list of swappPhoneme) The phonemes SPPAS provides

        """
        self.__phonemes = list(phonemes)

    # -----------------------------------------------------------------------

    def read(self, source: str) -> sppasDictPron:
        """Read a dictionary in IPA, whose meta-phonemes are written in X-SAMPA.

        A meta-phoneme is written in IPA with "|" between its phonemes. This
        character separates the pronunciations in a sppasDictPron: the
        meta-phonemes are replaced in a copy of the file, which is read.

        :param source: (str) Name of the file of the dictionary, with its path
        :raises: IOError: The file cannot be read
        :return: (sppasDictPron)

        """
        with open(source, "r", encoding=sg.__encoding__, newline="") as _fd:
            _content = _fd.read()

        _written = self.__get_meta_phonemes()
        if len(_written) > 0:
            _symbols = "|".join(re.escape(_symbol) for _symbol in _written)
            _content = re.sub(r"(?<=[ \t\]])(?:{})(?=\s|$)".format(_symbols),
                              lambda found: _written[found.group()], _content)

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
    # Private
    # -----------------------------------------------------------------------

    def __get_meta_phonemes(self) -> dict:
        """Return the X-SAMPA symbol of each way to write a meta-phoneme in IPA.

        Its phonemes are in any order: "a|ɑ" and "ɑ|a" are the same one.

        :return: (dict) key=IPA symbol, value=X-SAMPA symbol

        """
        _written = dict()
        for _phoneme in self.__phonemes:
            _members = _phoneme.get_ipa().split(separators.variants)
            if len(_members) < 2 or "" in _members:
                continue
            for _ordered in itertools.permutations(_members):
                for _form in swappIPADictionary.__FORMS:
                    _symbol = unicodedata.normalize(_form, separators.variants.join(_ordered))
                    _written[_symbol] = _phoneme.get_xsampa()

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
        _symbols = swappIPADictionary.__get_symbols(dictionary)
        _mapping = sppasMapping()
        for _phoneme in self.__phonemes:
            _xsampa = _phoneme.get_xsampa()
            _ipa = unicodedata.normalize("NFC", _phoneme.get_ipa())
            if _ipa not in _symbols or separators.phonemes in _xsampa or separators.variants in _xsampa:
                continue
            _symbols.remove(_ipa)
            for _form in swappIPADictionary.__FORMS:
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
        _symbols.discard("")

        return _symbols
