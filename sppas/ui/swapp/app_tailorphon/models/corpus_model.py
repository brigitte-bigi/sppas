"""
:filename: sppas.ui.swapp.app_tailorphon.models.corpus_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Corpus of the Tailorphon application.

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
import logging
import os

from sppas.core.config import separators
from sppas.core.config import symbols
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations import sppasFindTier
from sppas.src.wkps import FileRoot

from sppas.ui.swapp.services.process import swappProcessProgress

from ..tailorphon_exc import swappCorpusFileNotRead
from ..tailorphon_exc import swappNoAlignment

# ---------------------------------------------------------------------------


class swappCorpusModel:
    """Read a corpus the user gives, and compare the dictionary with it.

    A corpus is a set of annotated files. When it is phonetized and aligned, a
    dictionary can be tailored from it: each of its aligned tokens has the
    pronunciation made of the aligned phonemes of its interval. Both tiers are the
    ones of the annotation of SPPAS called Alignment.

    It is also the place of the actions which need annotated files in addition to
    the dictionary: the tokens of the corpus the dictionary does not contain, the
    pronunciation variants the alignment chose, and the frequency of each
    pronunciation. None of these actions is available yet: their methods raise
    NotImplementedError.

    """

    def __init__(self):
        """Create the domain Corpus."""
        # The percent of the progress once all the files are read.
        self.__read_percent = 80

    # -----------------------------------------------------------------------

    def get_phonetizations(self, corpus: list, progress: swappProcessProgress) -> list:
        """Return the aligned tokens of a corpus, with their pronunciations.

        A token without any pronunciation is not returned: the phonetization
        did not find it in its dictionary.

        :param corpus: (list of str) Names of the annotated files, with their path
        :param progress: (swappProcessProgress) The progress of the process
        :raises: swappRefusedFile: A file cannot be read
        :raises: swappRefusedAction: The corpus has no aligned token with its phonemes
        :return: (list of tuple) A token and one of its pronunciations each, each pair once

        """
        # The alignment of a recording can be in several files: their names have the same root.
        _roots = dict()
        for _filename in corpus:
            _roots.setdefault(FileRoot.root(_filename), list()).append(_filename)

        # The keys of a dictionary are kept in their order, and each one is there only once.
        _found = dict()
        _nb_read = 0
        for _filenames in _roots.values():
            _tokens, _phones = swappCorpusModel.__read_tiers(_filenames)

            if _tokens is not None and _phones is not None:
                for _pair in swappCorpusModel.__match(_tokens, _phones):
                    _found[_pair] = None

            _nb_read += 1
            progress.update(self.__read_percent * _nb_read / len(_roots))

        if len(_found) == 0:
            raise swappNoAlignment()

        return list(_found)

    # -----------------------------------------------------------------------

    def get_missing_tokens(self, corpus) -> None:
        """Find the tokens of a corpus that are not in the dictionary.

        :param corpus: The corpus
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def get_chosen_variants(self, corpus) -> None:
        """Find the variants the alignment chose.

        :param corpus: The corpus, with its alignment
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def get_frequencies(self, corpus) -> None:
        """Find the frequency of each pronunciation in a corpus.

        :param corpus: The corpus
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __read_tiers(filenames: list) -> tuple:
        """Return the tier of the aligned tokens and the one of the aligned phonemes.

        :param filenames: (list of str) Names of the annotated files of a same recording, with their path
        :raises: swappRefusedFile: A file cannot be read
        :return: (tuple of sppasTier) None instead of a tier which is in none of the files

        """
        _tokens = None
        _phones = None

        for _filename in filenames:
            # The errors of the readers are of several types, according to the format of the file.
            try:
                _trs = sppasTrsRW(_filename).read()
            except Exception as e:
                logging.error("The file {} of the corpus can't be read: {}".format(_filename, e))
                raise swappCorpusFileNotRead(os.path.basename(_filename))

            if _tokens is None:
                _tokens = sppasFindTier.aligned_tokens(_trs)

            if _phones is None:
                _phones = sppasFindTier.aligned_phones(_trs)

        return _tokens, _phones

    # -----------------------------------------------------------------------

    @staticmethod
    def __match(tokens: sppasTier, phones: sppasTier) -> list:
        """Return each aligned token with the pronunciation its phonemes make.

        :param tokens: (sppasTier) The aligned tokens
        :param phones: (sppasTier) The aligned phonemes
        :return: (list of tuple) A token and its pronunciation each

        """
        _pairs = list()
        for _annotation in tokens:
            _begin = _annotation.get_lowest_localization()
            _end = _annotation.get_highest_localization()

            _phonemes = list()
            for _phone in phones.find(_begin, _end, overlaps=False):
                _phonemes.append(swappCorpusModel.__get_phoneme(_phone.get_labels()))

            # Without one of its phonemes, the pronunciation would be a wrong one. The phonetization gives
            # a symbol to a token it does not know: it is not a phoneme.
            if len(_phonemes) == 0 or "" in _phonemes or symbols.unk in _phonemes:
                continue

            _pronunciation = separators.phonemes.join(_phonemes)
            for _label in _annotation.get_labels():
                for _token in swappCorpusModel.__get_spellings(_label):
                    _pairs.append((_token, _pronunciation))

        return _pairs

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_phoneme(labels: list) -> str:
        """Return the aligned phoneme of an annotation, empty if there is none.

        :param labels: (list of sppasLabel) The labels of the annotation
        :return: (str)

        """
        if len(labels) == 0 or len(labels[0]) == 0:
            return ""

        return labels[0].get_best().get_content().strip()

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_spellings(label: sppasLabel) -> list:
        """Return the spellings of an aligned token.

        When the transcription has several spellings for a same token, all of
        them have its aligned pronunciation.

        :param label: (sppasLabel) The label of an aligned token
        :return: (list of str)

        """
        _spellings = list()
        for _tag, _score in label:
            _spelling = _tag.get_content().strip()
            if len(_spelling) > 0:
                _spellings.append(_spelling)

        return _spellings
