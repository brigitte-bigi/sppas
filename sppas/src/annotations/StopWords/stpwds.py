"""
:filename: sppas.src.annotations.StopWords.stpwds.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Stopwords detection.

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

from sppas.core.config import symbols
from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import sppasUnicode
from sppas.src.anndata import sppasTier
from sppas.src.resources import sppasVocabulary
from sppas.src.resources import sppasUnigram

from ..annotationsexc import EmptyInputError
from ..annotationsexc import TooSmallInputError

# -----------------------------------------------------------------------


class StopWords(sppasVocabulary):
    """A vocabulary that can automatically evaluate a list of Stop-Words.

    A word can be relevant in a dialogue and not in another one, and each
    speaker has their own vocabulary. The list is then estimated from the
    words of the speaker, if there is enough data. The method is published in:

        | Brigitte Bigi, Roxane Bertrand, Mathilde Guardiola (2014).
        | Automatic detection of other-repetition occurrences:
        | application to French conversational speech,
        | 9th International conference on Language Resources and
        | Evaluation (LREC), Reykjavik (Iceland), pp. 836-842.
        | ISBN: 978-2-9517408-8-4.

    The probability of an entry 'w' is its number of occurrences 'N(w)'
    divided by the number of occurrences of all the words of the speaker:

        | P(w) = N(w) / sum(N(w_i))

    An entry 'w' is relevant for the speaker if its probability is less than
    a threshold:

        | P(w) <= 1 / (alpha * V)

    where 'alpha' is an empirical coefficient and 'V' is the vocabulary
    size of the speaker, i.e. the number of different words. An entry which
    is not relevant is a stop-word. In the publication, the words are lemmas
    and the best result is the one with alpha=0.5.

    The publication does not mention the following rules of this class:

        - the symbols of an orthographic transcription and the empty labels
          are not words;
        - the case of the words is ignored, except if the list is
          case-sensitive;
        - a minimum number of words is required.

    """

    MAX_ALPHA = 4.
    MIN_ANN_NUMBER = 5

    def __init__(self, case_sensitive: bool = False) -> None:
        """Create a new StopWords instance.

        :param case_sensitive: (bool) Considers the case of entries or not.

        """
        super(StopWords, self).__init__(filename=None,
                                        nodump=True,
                                        case_sensitive=case_sensitive)
        # Members
        self.__case_sensitive = case_sensitive
        self.__alpha = 0.5

        # Estimated values (from a given sppasTier)
        self.__threshold = 0.
        self.__v = 0.

    # -----------------------------------------------------------------------
    # Getters and setters
    # -----------------------------------------------------------------------

    def get_alpha(self) -> float:
        """Return the value of alpha coefficient.

        :return: (float)

        """
        return self.__alpha

    def get_threshold(self) -> float:
        """Return the last estimated threshold.

        :return: (float)

        """
        return self.__threshold

    def get_v(self) -> float | int:
        """Return the last estimated vocabulary size.

        :return: (float|int) 0. if no tier was evaluated

        """
        return self.__v

    # ------------------------------------------------------------------------

    def set_alpha(self, alpha: float) -> None:
        """Fix the alpha option.

        Alpha is a coefficient to add specific stop-words in the list.
        Default value is 0.5.

        :param alpha: (float) Value in range [0..4]
        :raises: IndexRangeException: The value is not in the range

        """
        alpha = float(alpha)
        if 0. <= alpha <= self.MAX_ALPHA:
            self.__alpha = alpha
        else:
            raise IndexRangeException(alpha, 0, StopWords.MAX_ALPHA)

    # -----------------------------------------------------------------------

    alpha = property(get_alpha, set_alpha)

    # -----------------------------------------------------------------------
    # Data management
    # -----------------------------------------------------------------------

    def copy(self) -> StopWords:
        """Make a deep copy of the instance.

        :return: (StopWords) The same words and the same alpha

        """
        s = StopWords(case_sensitive=self.__case_sensitive)
        for i in self:
            s.add(i)

        s.set_alpha(self.__alpha)

        return s

    # -----------------------------------------------------------------------

    def load(self, filename: str, merge: bool = True) -> None:
        """Load a list of stop-words from a file.

        :param filename: (str) Name of a file with one word per line
        :param merge: (bool) Merge with the existing list, or delete the existing list if False

        """
        if merge is False:
            self.clear()
        self.load_from_ascii(filename)

    # -----------------------------------------------------------------------

    def evaluate(self, tier: sppasTier | None = None, merge: bool = True) -> int:
        """Add entries to the list of stop-words from the content of a tier.

        Estimate if a token is relevant: if not it adds it in the stop-list.
        The symbols of an orthographic transcription and the empty labels are
        not tokens. A minimum number of tokens is required, except if alpha
        is 0: no token is added.

        :param tier: (sppasTier) A tier with entries to be analyzed.
        :param merge: (bool) Merge with the existing list, or delete the existing list if False
        :raises: EmptyInputError: There is no tier or it has no annotation
        :raises: TooSmallInputError: There are not enough tokens in the tier
        :return: (int) Number of entries added into the list

        """
        if tier is None:
            raise EmptyInputError("")
        if tier.is_empty() is True:
            raise EmptyInputError(tier.get_name())

        # Estimate the frequencies of the tokens
        unigram = self.__create_unigram(tier)
        nb_tokens = unigram.get_sum()
        if self.__alpha > 0. and 0 < nb_tokens < StopWords.MIN_ANN_NUMBER:
            raise TooSmallInputError(tier.get_name())

        # Fix values for the estimation of the relevance
        self.__v = len(unigram)
        if self.__alpha > 0. and self.__v > 0:
            self.__threshold = 1. / (self.__alpha * float(self.__v))
        else:
            self.__threshold = 1.

        if merge is False:
            self.clear()

        # Estimate if a token is relevant: if not, add it in the stop-list
        nb = 0
        for token in unigram.get_tokens():
            p_w = float(unigram.get_count(token)) / float(nb_tokens)
            if p_w > self.__threshold:
                if self.add(token) is True:
                    nb += 1

        return nb

    # -----------------------------------------------------------------------

    def __create_unigram(self, tier: sppasTier) -> sppasUnigram:
        """Return the tokens of a tier, with their number of occurrences.

        The tokens are in lower case if the list is not case-sensitive.

        :param tier: (sppasTier) A tier with entries to be analyzed.
        :return: (sppasUnigram)

        """
        unigram = sppasUnigram()
        for ann in tier:
            for label in ann.get_labels():
                # get the content of the best tag in 'str' type
                tag = label.get_best()
                if tag is None:
                    continue

                content = tag.get_content()
                if len(content) == 0 or content in symbols.ortho:
                    continue

                if self.__case_sensitive is False:
                    content = sppasUnicode(content).to_lower()
                unigram.add(content)

        return unigram
