"""
:filename: sppas.src.annotations.Align.models.scm.ngramsmodel.py
:author:  Brigitte Bigi
:contact: contact@sppas.org
:summary: Data structure for n-grams models and training.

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
import collections
import math

from sppas.core.config import symbols
from sppas.core.coreutils import sppasUnicode
from sppas.src.resources import sppasVocabulary
from sppas.src.anndata import sppasTrsRW

from ..modelsexc import NgramOrderValueError
from ..modelsexc import NgramCountValueError
from ..modelsexc import NgramMethodNameError

# ---------------------------------------------------------------------------

MAX_ORDER = 20
START_SENT_SYMBOL = "<s>"
END_SENT_SYMBOL = "</s>"

# ---------------------------------------------------------------------------


class sppasNgramsModel(object):
    """Statistical language model trainer.

    A model is made of:

       - n-gram counts: a list of sppasNgramCounter instances.
       - n-gram probabilities.

    How to estimate n-gram probabilities?

    A slight bit of theory...
    The following is copied (cribbed!) from the SRILM following web page:
    http://www.speech.sri.com/projects/srilm/manpages/ngram-discount.7.html

       a_z    An N-gram where a is the first word, z is the last word, and "_"
              represents 0 or more words in between.

       c(a_z)  The count of N-gram a_z in the training data

       p(a_z) The estimated conditional probability of the nth word z given the
              first n-1 words (a_) of an N-gram.

       a_     The n-1 word prefix of the N-gram a_z.
       _z     The n-1 word suffix of the N-gram a_z.

    N-gram models try to estimate the probability of a word z in the context of
    the previous n-1 words (a_).
    One way to estimate p(a_z) is to look at the number of times word z has
    followed the previous n-1 words (a_):
        (1) p(a_z) = c(a_z)/c(a_)
    This is known as the maximum likelihood (ML) estimate. Notice that it
    assigns zero probability to N-grams that have not been observed in the
    training data.

    To avoid the zero probabilities, we take some probability mass from the
    observed N-grams and distribute it to unobserved N-grams. Such
    redistribution is known as smoothing or discounting. Most existing
    smoothing algorithms can be described by the following equation:
        (2)  p(a_z) = (c(a_z) > 0) ? f(a_z) : bow(a_) p(_z)
    If the N-gram a_z has been observed in the training data, we use the
    distribution f(a_z). Typically f(a_z) is discounted to be less than the
    ML estimate so we have some leftover probability for the z words unseen
    in the context (a_). Different algorithms mainly differ on how they
    discount the ML estimate to get f(a_z).

    :example:

        >>> # create a 3-gram model
        >>> model = sppasNgramsModel(3)
        >>> # count n-grams from data
        >>> model.count(*corpusfiles)
        >>> # estimates probas
        >>> probas = model.probabilities(method="logml")

    Methods to estimates the probabilities:

            - raw:    return counts instead of probabilities
            - lograw: idem with log values
            - ml:     return maximum likelihood (un-smoothed probabilities)
            - logml:  idem with log values

    """

    def __init__(self, norder: int = 1) -> None:
        """Create a sppasNgramsModel instance.

        :param norder: (int) n-gram order, between 1 and MAX_ORDER.
        :raises: NgramOrderValueError: The order is out of range

        """
        n = int(norder)
        if n < 1 or n > MAX_ORDER:
            raise NgramOrderValueError(1, MAX_ORDER, n)

        self.order = n
        self._ngramcounts = []

        self._ss = START_SENT_SYMBOL
        self._es = END_SENT_SYMBOL

        # Options
        self.vocab = None      # list of tokens of the unigram model
        self.mincount = 1      # minimum number of occurrences
        self.wrdlist = None    # vocabulary

    # -----------------------------------------------------------------------

    def get_order(self) -> int:
        """Return the n-gram order value.

        :return: (int)

        """
        return self.order

    # -----------------------------------------------------------------------

    def set_start_symbol(self, symbol: str) -> None:
        """Set the start sentence symbol.

        :param symbol: (str) String to represent the beginning of a sentence.

        """
        su = sppasUnicode(symbol)
        s = su.to_strip()
        if len(s) > 0:
            self._ss = s

    # -----------------------------------------------------------------------

    def set_end_symbol(self, symbol: str) -> None:
        """Set the end sentence symbol.

        :param symbol: (str) String to represent the end of a sentence.

        """
        su = sppasUnicode(symbol)
        e = su.to_strip()
        if len(e) > 0:
            self._es = e

    # -----------------------------------------------------------------------

    def set_vocab(self, filename: str) -> None:
        """Fix a list of accepted tokens; others are mentioned as unknown.

        :param filename: (str) Name of the file with the list of tokens.

        """
        self.wrdlist = sppasVocabulary(filename,
                                       nodump=True,
                                       case_sensitive=False)

    # -----------------------------------------------------------------------

    def count(self, *datafiles) -> None:
        """Count ngrams from data files.

        :param datafiles: (str) is a set of file names, with UTF-8 encoding.
        If the file contains more than one tier, only the first one is used.

        """
        self._create_counters()

        for ngram_counter in self._ngramcounts:
            ngram_counter.count(*datafiles)

        # We already fixed a count threshold
        if self.mincount > 1:
            self._ngramcounts[-1].shave(self.mincount)

    # -----------------------------------------------------------------------

    def append_sentences(self, sentences: list) -> None:
        """Append a list of sentences in data counts.

        :param sentences: (list) sentences with tokens separated by whitespace.

        """
        self._create_counters()

        for ngram_counter in self._ngramcounts:
            for sentence in sentences:
                ngram_counter.append_sentence(sentence)

    # -----------------------------------------------------------------------

    def set_min_count(self, value: int) -> None:
        """Fix a minimum count values, applied only to the max order.

        Any observed n-gram with a count under the value is removed.

        :param value: (int) Threshold for minimum count
        :raises: NgramCountValueError: The value is lower than 1

        """
        value = int(value)
        if value < 1:
            raise NgramCountValueError(1, value)

        # We already have counts
        if len(self._ngramcounts) > 0:
            self._ngramcounts[-1].shave(value)

        self.mincount = value

    # -----------------------------------------------------------------------

    def probabilities(self, method: str = "lograw") -> list:
        """Return a list of probabilities.

        :param method: (str) One of: "raw", "lograw", "ml" or "logml"
        :raises: NgramMethodNameError: Unknown name of method
        :return: (list) List of lists of n-gram probabilities.

        :example:

            >>> probas = probabilities("logml")
            >>> for t in probas[0]:
            >>>      print(t)
            >>> ('</s>', -1.066946789630613, None)
            >>> ('<s>', -99.0, None)
            >>> (u'a', -0.3679767852945944, None)
            >>> (u'b', -0.5440680443502756, None)
            >>> (u'c', -0.9420080530223132, None)
            >>> (u'd', -1.066946789630613, None)

        """
        su = sppasUnicode(method)
        su.to_strip()
        method = su.to_lower()

        if method == "raw":
            return self._probas_as_raw(tolog=False)

        if method == "lograw":
            return self._probas_as_raw(tolog=True)

        if method == "ml":
            return self._probas_as_ml(tolog=False)

        if method == "logml":
            return self._probas_as_ml(tolog=True)

        raise NgramMethodNameError(method)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def _create_counters(self) -> None:
        """Create empty counters.

        Erase existing ones if any (except if order didn't changed)!

        """
        if len(self._ngramcounts) != self.order:
            for n in range(self.order):
                ngram_counter = sppasNgramCounter(n+1, self.wrdlist)
                self._ngramcounts.append(ngram_counter)

    # -----------------------------------------------------------------------

    def _probas_as_raw(self, tolog: bool = True) -> list:
        """Do not estimate probas... just return raw counts.

        :param tolog: (bool) Return the logarithm of the counts
        :return: (list) List of lists of tuples (tokens, count, None)

        """
        models = []

        for n in range(len(self._ngramcounts)):

            ngram = []
            for entry in self._ngramcounts[n].get_ngrams():
                token = " ".join(entry)
                c = self._ngramcounts[n].get_count(token)
                if token == self._ss and tolog is True:
                    ngram.append((self._ss, -99, None))
                else:
                    if tolog is False:
                        ngram.append((token, c, None))
                    else:
                        ngram.append((token, math.log(c, 10.), None))
            models.append(ngram)

        return models

    # -----------------------------------------------------------------------

    def _probas_as_ml(self, tolog: bool = True) -> list:
        r"""Estimate probas with maximum likelihood method.

        (1) p(a_z) = c(a_z)/c(a_)

        :param tolog: (bool) Return the logarithm of the probabilities
        :return: (list) List of lists of tuples (tokens, probability, bow)

        """
        models = []

        for n in range(len(self._ngramcounts)):
            # n is the index in ngramcounts, i.e. the expected order-1.

            ngram = []
            oldhist = ""
            for entry in self._ngramcounts[n].get_ngrams():

                total = 0
                # Estimates c(a_)
                if n == 0:
                    # unigrams
                    total = float(self._ngramcounts[n].get_ncount())
                else:
                    hist = " ".join(entry[:-1])
                    hist = hist.strip()
                    if hist != oldhist:
                        if hist == self._ss:
                            total = float(
                                self._ngramcounts[n-1].get_count(self._es))
                        else:
                            total = float(
                                self._ngramcounts[n-1].get_count(hist))

                # Estimates c(a_z)
                token = " ".join(entry)
                c = self._ngramcounts[n].get_count(token)

                # Estimates p(a_z)
                f = float(c) / total

                # bow
                bow = None
                if n < (len(self._ngramcounts)-1):
                    bow = 0
                    if token == self._es:
                        bow = -99

                # Adjust f if unigram(start-sent), then append
                if token == self._ss:
                    if tolog is True:
                        ngram.append((self._ss, -99., bow))
                    else:
                        ngram.append((self._ss, 0., bow))
                else:
                    if tolog is False:
                        ngram.append((token, f, bow))
                    else:
                        ngram.append((token, math.log(f, 10.), bow))

            models.append(ngram)

        return models

# ---------------------------------------------------------------------------


class sppasNgramCounter(object):
    """N-gram representation.

    """

    def __init__(self, n: int = 1, wordslist: sppasVocabulary | None = None) -> None:
        """Create a sppasNgramCounter instance.

        :param n: (int) n-gram order, between 1 and MAX_ORDER.
        :param wordslist: (sppasVocabulary|None) a list of accepted tokens.
        :raises: NgramOrderValueError: The order is out of range

        """
        n = int(n)
        if n < 1 or n > MAX_ORDER:
            raise NgramOrderValueError(1, MAX_ORDER, n)

        self._n = n   # n-gram order to count
        self._ss = START_SENT_SYMBOL
        self._es = END_SENT_SYMBOL
        self._datacounts = collections.defaultdict(lambda: None)
        self._wordslist = wordslist
        self._nsent = 0   # number of sentences (estimated)
        self._ncount = 0   # number of observed n-grams (estimated)

    # -----------------------------------------------------------------------

    def get_ngrams(self) -> list:
        """Get the list of alphabetically-ordered n-grams.

        :return: (list of tuples)

        """
        return sorted(self._datacounts.keys())

    # -----------------------------------------------------------------------

    def get_ngram_count(self, ngram: tuple) -> int:
        """Get the count of a specific ngram.

        :param ngram: (tuple of str) Tuple of tokens.
        :return: (int)

        """
        return self._datacounts.get(ngram, 0)

    # -----------------------------------------------------------------------

    def get_count(self, sequence: str) -> int:
        """Get the count of a specific sequence.

        :param sequence: (str) tokens separated by whitespace.
        :return: (int)

        """
        tt = tuple(sequence.split())
        return self._datacounts.get(tt, 0)

    # -----------------------------------------------------------------------

    def get_ncount(self) -> int:
        """Get the number of observed n-grams.

         Excluding start symbols if unigrams.

        :return: (int)

        """
        return self._ncount

    # -----------------------------------------------------------------------

    def count(self, *datafiles) -> None:
        """Count ngrams of order n from data files.

        :param datafiles: (str) is a set of file names, with UTF-8 encoding.
        If the file contains more than one tier, only the first one is used.

        """
        for filename in datafiles:
            parser = sppasTrsRW(filename)
            trs = parser.read()
            if len(trs) == 0:
                continue

            tier = trs[0]
            for ann in tier:
                labels = ann.get_labels()
                for label in labels:
                    for tag, score in label:
                        if tag.is_empty() is False and\
                           tag.is_silence() is False:
                            self.append_sentence(tag.get_content())

        if self._n == 1:
            self._datacounts[((self._ss),)] = 0

    # -----------------------------------------------------------------------

    def append_sentence(self, sentence: str) -> None:
        """Append a sentence in a dictionary of data counts.

        :param sentence: (str) A sentence with tokens separated by whitespace.

        """
        # get the list of observed tokens
        symbols = self._sentence_to_tokens(sentence)

        # get a list of ngrams from a list of tokens.
        ngrams = list(zip(*[symbols[i:] for i in range(self._n)]))

        # append the list of ngrams into a dictionary of such items.
        for each in ngrams:

            v = 1 + self._datacounts.get(each, 0)
            self._datacounts[each] = v

        if self._n == 1:
            self._datacounts[((self._ss),)] = 0

        self._nsent = self._nsent + 1
        self._ncount = self._ncount + len(ngrams) - 1
        # notice that we don't add count of sent-start,
        # but we add it for sent-end

    # -----------------------------------------------------------------------

    def shave(self, value: int) -> None:
        """Remove data if count is lower than the given value.

        :param value: (int) Threshold value

        """
        # we can't delete an item while iterating the dict.
        # so... 2 steps: we store keys to delete, then we pop them!
        topop = []
        for k, c in self._datacounts.items():
            if k[0] == self._ss or k[0] == self._es:
                continue
            if c < value:
                topop.append(k)
        for k in topop:
            self._datacounts.pop(k)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def _sentence_to_tokens(self, sentence: str) -> list:
        """Return the (ordered) list of tokens of the given sentence.

        :param sentence: (str) tokens separated by whitespace.
        :return: (list of str) surrounded by the start and the end symbols

        """
        # We are not using a  vocabulary
        if self._wordslist is None:
            tokens = sentence.split()
        else:
            tokens = []
            # We need to check if each token is in the vocabulary
            for token in sentence.split():
                if self._wordslist.is_in(token):
                    tokens.append(token)
                else:
                    tokens.append(symbols.unk)

        if tokens[0] != self._ss:
            tokens.insert(0, self._ss)
        if tokens[-1] != self._es:
            tokens.append(self._es)
        return tokens
