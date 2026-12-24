# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.calculus.infotheory.perplexity.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Perplexity estimator.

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

from ..calculusexc import InsideIntervalError
from ..calculusexc import EmptyError
from ..calculusexc import SumProbabilityError
from ..calculusexc import ProbabilityError

from .utilit import log2
from .utilit import MAX_NGRAM
from .utilit import symbols_to_items

# ----------------------------------------------------------------------------


class sppasPerplexity(object):
    r"""Perplexity estimator.

    Perplexity is a measurement of how well a probability distribution or
    probability model predicts a sample.
    The perplexity of a discrete probability distribution p is defined as:
    2^{H(p)}=2^{-\sum_x p(x)\log_2 p(x)}
    where H(p) is the entropy of the distribution and x ranges over events.

    Perplexity is commonly used to compare models on the same list of
    symbols - this list of symbols is "representing" the problem we are
    facing one. The higher perplexity, the better model.

    A model is represented as a distribution of probabilities: the key is
    representing the symbol and the value is the probability. The key of an
    n-gram is made of its symbols, separated by a space.

    >>> model = dict()
    >>> model["peer"] = 0.1
    >>> model["pineapple"] = 0.2
    >>> model["tomato"] = 0.3
    >>> model["apple"] = 0.4
    >>> pp = sppasPerplexity(model)

    The observation on which the perplexity must be estimated on is
    represented as a list:
    >>> observed = ['apple', 'pineapple', 'apple', 'peer']
    >>> round(pp.eval_pp(observed), 5)
    3.61531

    A higher adequacy between the model and the observed sequence implies an
    higher perplexity value:
    >>> observed = ['apple', 'pineapple', 'apple', 'tomato']
    >>> round(pp.eval_pp(observed), 5)
    4.12107

    It is possible that an observed item isn't in the model... Then, the
    perplexity value is lower (because of an higher entropy). An epsilon
    probability is assigned to missing symbols.
    >>> observed = ['apple', 'grapefruit', 'apple', 'peer']
    >>> round(pp.eval_pp(observed), 5)
    2.62034

    """

    DEFAULT_EPSILON = 0.000001

    # -----------------------------------------------------------------------

    def __init__(self, model: dict, ngram: int = 1):
        """Create a Perplexity instance with a model.

        :param model: (dict) a dictionary with key=item, value=probability
        :param ngram: (int) the n value, in the range 1..MAX_NGRAM
        :raises: EmptyError: The model is empty
        :raises: ProbabilityError: A value of the model is not a probability
        :raises: SumProbabilityError: The probabilities do not sum to 1
        :raises: InsideIntervalError: The n value is out of range

        """
        self._model = dict()
        self._ngram = 1
        self._epsilon = sppasPerplexity.DEFAULT_EPSILON

        self.set_model(model)
        self.set_ngram(ngram)

    # -----------------------------------------------------------------------

    def set_epsilon(self, eps: float = 0.) -> None:
        """Set a value for epsilon.

        This value must be significantly lower than the minimum value in the
        model. If eps is set to 0, a default value will be assigned.

        :param eps: (float) new epsilon value, ranging 0..0.1
        :raises: InsideIntervalError: Epsilon is out of range

        """
        eps = float(eps)
        if eps < 0. or eps > 0.1:
            raise InsideIntervalError(eps, 0., 0.1)

        if self._model is not None:
            # Find the minimum of the symbols the model knows
            p_min = round(min(proba for proba in self._model.values() if proba > 0.), 6)
            if eps > p_min/2.:
                eps = p_min/3.

        if eps == 0.:
            self._epsilon = self.DEFAULT_EPSILON
        else:
            self._epsilon = eps

    # -----------------------------------------------------------------------

    def set_model(self, model: dict) -> None:
        """Set the probability distribution to the model.

        Notice that the epsilon value is re-assigned.

        :param model: (dict) a dictionary with key=item, value=probability
        :raises: EmptyError: The model is empty
        :raises: ProbabilityError: A value of the model is not a probability
        :raises: SumProbabilityError: The probabilities do not sum to 1

        """
        # check the model before assigning to the member
        if model is None or len(model) == 0:
            raise EmptyError

        for v in model.values():
            if v < 0. or v > 1.:
                raise ProbabilityError(v)

        p_sum = sum(model.values())
        if round(p_sum, 6) != 1.:
            raise SumProbabilityError(p_sum)

        self._model = model
        self.set_epsilon()

    # -----------------------------------------------------------------------

    def set_ngram(self, n: int) -> None:
        """Set the n value of n-grams.

        :param n: (int) Value ranging 1..MAX_NGRAM
        :raises: InsideIntervalError: n is out of range

        """
        n = int(n)
        if 0 < n <= MAX_NGRAM:
            self._ngram = n
        else:
            raise InsideIntervalError(n, 1, MAX_NGRAM)

    # -----------------------------------------------------------------------

    def eval_pp(self, symbols: list) -> float:
        """Estimate the perplexity of a list of symbols.

        A symbol whose probability is 0 in the model is unknown, like a symbol
        which is not in the model: its probability is epsilon.

        :param symbols: (list) The observed symbols (str)
        :return: (float)

        """
        exr = symbols_to_items(symbols, self._ngram)
        entropy = 0.

        for symbol, occurrences in exr.items():

            real_symbol = " ".join(symbol).strip()
            probability = self._model.get(real_symbol, 0.)
            if probability == 0.:
                probability = self._epsilon
            self_information = log2(1.0/probability)

            entropy += ((probability * self_information) * occurrences)

        return pow(2, entropy)
