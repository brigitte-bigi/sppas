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
import logging
import os

from sppas.core.config import separators
from sppas.core.config import symbols
from sppas.src.anndata import sppasAnnotation
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations import sppasFindTier
from sppas.src.annotations.Align import TracksReaderWriter
from sppas.src.wkps import FileRoot

from sppas.ui.swapp.services.process import swappProcessProgress

from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_exc import swappRefusedFile

# ---------------------------------------------------------------------------


class swappCorpusModel:
    """Read a corpus the user gives, and compare the dictionary with it.

    A corpus is a set of annotated files. When it is phonetized, a dictionary can be
    tailored from it: each of its tokens has a pronunciation, in the annotations of
    SPPAS called Text Normalization and Phonetization. They can be in the same file,
    or in two files whose names have the same root.

    It is also the place of the actions which need annotated files in addition to
    the dictionary: the tokens of the corpus the dictionary does not contain, the
    faked spellings, the pronunciation variants the alignment chose, and the
    frequency of each pronunciation. None of these actions is available yet: their
    methods raise NotImplementedError.

    """

    @staticmethod
    def get_phonetizations(corpus: list, progress: swappProcessProgress) -> list:
        """Return the tokens of a phonetized corpus, with their pronunciations.

        A token without any pronunciation is not returned: the phonetization
        did not find it in its dictionary.

        :param corpus: (list of str) Names of the annotated files, with their path
        :param progress: (swappProcessProgress) The progress of the process
        :raises: swappRefusedFile: A file cannot be read
        :raises: swappRefusedAction: The corpus has no token with its phonetization
        :return: (list of tuple) A token and one of its pronunciations each, each pair once

        """
        # The tokens and their phonetization are in two files, unless the user merged them.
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
            progress.update(80. * _nb_read / len(_roots))

        if len(_found) == 0:
            raise swappRefusedAction("no_phonetization")

        return list(_found)

    # -----------------------------------------------------------------------

    def get_missing_tokens(self, corpus) -> None:
        """Find the tokens of a corpus that are not in the dictionary.

        :param corpus: The corpus
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def get_faked_spellings(self, corpus) -> None:
        """Find the faked spellings of a corpus, with their number of occurrences.

        :param corpus: The corpus
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def add_faked_spellings(self, corpus, chosen) -> None:
        """Add, as tokens, the faked spellings chosen by the user.

        :param corpus: The corpus
        :param chosen: The faked spellings the user chooses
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
        """Return the tier of the tokens and the one of their phonetization.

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
                raise swappRefusedFile("corpus_file_not_read", os.path.basename(_filename))

            if _tokens is None:
                _tokens = sppasFindTier.tokenization(_trs)

            if _phones is None:
                _phones = sppasFindTier.phonetization(_trs)

        return _tokens, _phones

    # -----------------------------------------------------------------------

    @staticmethod
    def __match(tokens: sppasTier, phones: sppasTier) -> list:
        """Return each token of a tier with the pronunciations another tier gives it.

        The phonetization of an annotation has the same localization, and one
        label for each token.

        :param tokens: (sppasTier) The tokens
        :param phones: (sppasTier) Their phonetization
        :return: (list of tuple) A token and one of its pronunciations each

        """
        _phonetized = dict()
        for _annotation in phones:
            _phonetized[swappCorpusModel.__get_place(_annotation)] = _annotation

        _pairs = list()
        for _annotation in tokens:
            _phonetization = _phonetized.get(swappCorpusModel.__get_place(_annotation))
            if _phonetization is None:
                continue

            _labels = _annotation.get_labels()
            _phon_labels = _phonetization.get_labels()

            # The user may have edited one of them only: which pronunciation is the one of a token is unknown.
            if len(_labels) != len(_phon_labels):
                logging.warning("The tokens of {} do not match their phonetization.".format(_annotation))
                continue

            _alternatives = TracksReaderWriter.get_alternatives(_phonetization)
            for _label, _phon_label, _of_tags in zip(_labels, _phon_labels, _alternatives):
                _pronunciations = [_tag.get_content() for _tag, _score in _phon_label]
                _spellings = [_tag.get_content() for _tag, _score in _label]

                if len(_spellings) == 1:
                    _pairs.extend(swappCorpusModel.__get_pairs(_spellings[0], _pronunciations))

                # The label has the pronunciations of all its spellings, and does not say which one has which.
                elif len(_spellings) == len(_of_tags):
                    for _spelling, _pronunciations in zip(_spellings, _of_tags):
                        _pairs.extend(swappCorpusModel.__get_pairs(_spelling, _pronunciations))

        return _pairs

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_place(annotation: sppasAnnotation) -> tuple:
        """Return where an annotation begins and ends, whatever the radius of its points.

        :param annotation: (sppasAnnotation) The annotation
        :return: (tuple)

        """
        return (annotation.get_lowest_localization().get_midpoint(),
                annotation.get_highest_localization().get_midpoint())

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_pairs(spelling: str, pronunciations: list) -> list:
        """Return a token with each of its pronunciations.

        In some file formats, the tokens of an annotation are separated by a
        whitespace, and so are their pronunciations: there are several tokens
        in a same label.

        :param spelling: (str) The content of the label: a token, or several ones
        :param pronunciations: (list of str) The pronunciations the phonetization gives to this content
        :return: (list of tuple) A token and one of its pronunciations each

        """
        _tokens = spelling.split()
        _pairs = list()

        for _variants in pronunciations:
            for _pronunciation in _variants.split(separators.variants):
                _parts = _pronunciation.split()
                if len(_parts) != len(_tokens):
                    continue

                for _token, _part in zip(_tokens, _parts):
                    if _part != symbols.unk:
                        _pairs.append((_token, _part))

        return _pairs
