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

# ---------------------------------------------------------------------------


class swappCorpusModel:
    """Compare the dictionary with a corpus the user gives.

    It is the place of the actions which need annotated files in addition to the
    dictionary: the tokens of the corpus the dictionary does not contain, the
    faked spellings, the pronunciation variants the alignment chose, and the
    frequency of each pronunciation.

    None of these actions is available yet: each method raises
    NotImplementedError.

    """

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
