# -*- coding:utf-8 -*-
"""
:filename: tests.calculus.test_infotheory.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Tests for infotheory calculus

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

import unittest

from sppas.src.calculus.infotheory.entropy import sppasEntropy
from sppas.src.calculus.infotheory.kullbackleibler import sppasKullbackLeibler
from sppas.src.calculus.infotheory.perplexity import sppasPerplexity
from sppas.src.calculus.infotheory.utilit import find_ngrams, symbols_to_items, log2, MAX_NGRAM
from sppas.src.calculus.calculusexc import EmptyError, InsideIntervalError
from sppas.src.calculus.calculusexc import ProbabilityError, SumProbabilityError

# ---------------------------------------------------------------------------


class TestInformationTheory(unittest.TestCase):

    def test_entropy(self):
        entropy = sppasEntropy(list("1223334444"))

        self.assertEqual(round(entropy.eval(), 5), 1.84644)
        entropy.set_symbols(list("0000000000"))
        self.assertEqual(round(entropy.eval(), 5), 0.)
        entropy.set_symbols(list("1000000000"))
        self.assertEqual(round(entropy.eval(), 5), 0.469)
        entropy.set_symbols(list("1100000000"))
        self.assertEqual(round(entropy.eval(), 5), 0.72193)
        entropy.set_symbols(list("1110000000"))
        self.assertEqual(round(entropy.eval(), 5), 0.88129)
        entropy.set_symbols(list("1111000000"))
        self.assertEqual(round(entropy.eval(), 5), 0.97095)
        entropy.set_symbols(list("1111100000"))
        self.assertEqual(round(entropy.eval(), 5), 1.)
        entropy.set_symbols(list("1111111111"))
        self.assertEqual(round(entropy.eval(), 5), 0.)
        entropy.set_symbols(list("1111000000"))
        entropy.set_ngram(1)
        self.assertEqual(round(entropy.eval(), 5), 0.97095)
        entropy.set_ngram(2)
        self.assertEqual(round(entropy.eval(), 5), 1.35164)
        entropy.set_symbols(list("1010101010"))
        self.assertEqual(round(entropy.eval(), 5), 0.99108)
        entropy.set_symbols(list("1111100000"))
        self.assertEqual(round(entropy.eval(), 5), 1.39215)

    def test_perplexity(self):
        model = dict()
        model["peer"] = 0.1
        model["pineapple"] = 0.2
        model["tomato"] = 0.3
        model["apple"] = 0.4
        pp = sppasPerplexity(model)
        observed = ['apple', 'pineapple', 'apple', 'peer']
        self.assertEqual(round(pp.eval_pp(observed), 5), 3.61531)
        observed = ['apple', 'pineapple', 'apple', 'tomato']
        self.assertEqual(round(pp.eval_pp(observed), 5), 4.12107)
        observed = ['apple', 'grapefruit', 'apple', 'peer']
        self.assertEqual(round(pp.eval_pp(observed), 5), 2.62034)

    def test_kl1(self):
        data = list('00000011000101010000100101000101000001000100000001100000')
        kl = sppasKullbackLeibler()
        kl.set_epsilon(1.0 / (10.*len(data)))
        kl.set_model_from_data(data)
        kl.set_observations(list('000'))
        self.assertEqual(2.06851, round(kl.eval_kld(), 5))
        kl.set_observations(list('010'))
        self.assertEqual(0.06409, round(kl.eval_kld(), 5))
        kl.set_observations(list('011'))
        self.assertEqual(1.65549, round(kl.eval_kld(), 5))
        kl.set_observations(list('111'))
        self.assertEqual(10.97067, round(kl.eval_kld(), 5))

    def test_kl2(self):
        modell = dict()
        modell["a"] = 0.80
        modell["b"] = 0.08
        modell["c"] = 0.08
        modell["d"] = 0.04
        kll = sppasKullbackLeibler(modell)
        kll.set_epsilon(1. / 1000.)
        observation = list()
        observation.append("a")
        observation.append("a")
        kll.set_observations(observation)
        self.assertEqual(round(kll.eval_kld(), 5), 1.33276)
        observation.pop(0)
        observation.append("b")
        self.assertEqual(round(kll.eval_kld(), 5), 2.01852)
        observation.pop(0)
        observation.append("d")
        self.assertEqual(round(kll.eval_kld(), 5), 10.98264)

        model = dict()
        model[(0, 0)] = 0.80
        model[(0, 1)] = 0.08
        model[(1, 0)] = 0.08
        model[(1, 1)] = 0.04
        kl = sppasKullbackLeibler(model)
        kl.set_epsilon(1. / 1000.)
        observation = list()
        observation.append((0, 0))
        observation.append((0, 0))
        kl.set_observations(observation)
        self.assertEqual(round(kl.eval_kld(), 5), 1.33276)
        observation.pop(0)
        observation.append((0, 1))
        self.assertEqual(round(kl.eval_kld(), 5), 2.01852)
        observation.pop(0)
        observation.append((1, 1))
        self.assertEqual(round(kl.eval_kld(), 5), 10.98264)

# ---------------------------------------------------------------------------


class TestUtilit(unittest.TestCase):

    def test_log2(self):
        for x in range(-5, 6):
            self.assertAlmostEqual(x, log2(2 ** x))
        for wrong in (0, -1):
            with self.assertRaises(ValueError):
                log2(wrong)

    # -----------------------------------------------------------------------

    def test_find_ngrams(self):
        symbols = [0, 1, 0, 1, 1, 1, 0]
        self.assertEqual([(0,), (1,), (0,), (1,), (1,), (1,), (0,)], find_ngrams(symbols, 1))
        ngrams = find_ngrams(symbols, 2)
        self.assertEqual([(0, 1), (1, 0), (0, 1), (1, 1), (1, 1), (1, 0)], ngrams)
        self.assertEqual(6, len(ngrams))
        self.assertEqual([tuple(symbols)], find_ngrams(symbols, 7))
        self.assertEqual(list(), find_ngrams(symbols, 8))
        self.assertEqual([("a", "b")], find_ngrams("ab", 2))

    # -----------------------------------------------------------------------

    def test_symbols_to_items(self):
        symbols = [0, 1, 0, 1, 1, 1, 0]
        self.assertEqual({(0,): 3, (1,): 4}, symbols_to_items(symbols, 1))
        self.assertEqual({(0, 1): 2, (1, 0): 2, (1, 1): 2}, symbols_to_items(symbols, 2))
        self.assertEqual(dict(), symbols_to_items(symbols, 8))

# ---------------------------------------------------------------------------


class TestEntropy(unittest.TestCase):

    def test_equiprobable(self):
        self.assertAlmostEqual(3., sppasEntropy(list(range(8))).eval())
        self.assertAlmostEqual(2., sppasEntropy([0, 0, 1, 1, 0], 2).eval())

    # -----------------------------------------------------------------------

    def test_ngram_range(self):
        for n in (1, "2", MAX_NGRAM):
            sppasEntropy(["a"], n)
        for n in (0, -1, MAX_NGRAM + 1):
            with self.assertRaises(InsideIntervalError) as e:
                sppasEntropy(["a"], n)
            self.assertIn("[1,8]", str(e.exception))
            self.assertIn("Value {:d}".format(n), str(e.exception))

    # -----------------------------------------------------------------------

    def test_empty(self):
        with self.assertRaises(EmptyError):
            sppasEntropy(list())
        symbols = ["a"]
        entropy = sppasEntropy(symbols)
        symbols.clear()
        with self.assertRaises(EmptyError):
            entropy.eval()

# ---------------------------------------------------------------------------


class TestModels(unittest.TestCase):
    """What the Kullback-Leibler distance and the perplexity have in common."""

    def test_wrong_models(self):
        for estimator in (sppasPerplexity, sppasKullbackLeibler):
            with self.assertRaises(EmptyError):
                estimator(dict())
            for value in (-0.5, 1.5):
                with self.assertRaises(ProbabilityError) as e:
                    estimator({"a": value, "b": 1. - value})
                self.assertIn(str(value), str(e.exception))
            with self.assertRaises(SumProbabilityError) as e:
                estimator({"a": 0.5, "b": 0.25})
            self.assertIn("0.75", str(e.exception))
            estimator({"a": 1.})
            estimator({"a": 1., "b": 0.})
            estimator({"a": 1. / 3., "b": 1. / 3., "c": 1. / 3.})
        with self.assertRaises(EmptyError):
            sppasPerplexity(None)
        with self.assertRaises(EmptyError):
            sppasKullbackLeibler().set_model(None)

    # -----------------------------------------------------------------------

    def test_wrong_epsilon(self):
        model = {"a": 0.5, "b": 0.5}
        for estimator in (sppasPerplexity(model), sppasKullbackLeibler(model)):
            estimator.set_epsilon(0.1)
            estimator.set_epsilon(0.)
            for wrong in (-0.001, 0.11):
                with self.assertRaises(InsideIntervalError) as e:
                    estimator.set_epsilon(wrong)
                self.assertIn("Value {}".format(wrong), str(e.exception))
                self.assertIn("[0.0,0.1]", str(e.exception))

# ---------------------------------------------------------------------------


class TestPerplexity(unittest.TestCase):

    def setUp(self):
        self.model = {"a": 0.5, "b": 0.5}

    # -----------------------------------------------------------------------

    def test_values(self):
        pp = sppasPerplexity(self.model)
        self.assertAlmostEqual(2., pp.eval_pp(["a", "b"]))
        self.assertAlmostEqual(4., pp.eval_pp(["a", "b", "b", "a"]))
        self.assertAlmostEqual(1., pp.eval_pp(list()))

    # -----------------------------------------------------------------------

    def test_epsilon(self):
        pp = sppasPerplexity({"a": 0.9, "b": 0.1})
        # the probability of an unknown symbol is epsilon
        for eps, expected in ((0.01, 0.01), (0.05, 0.05), (0.06, 0.1 / 3.), (0., 0.000001)):
            pp.set_epsilon(eps)
            self.assertAlmostEqual((1. / expected) ** expected, pp.eval_pp(["c"]), places=9)
        pp.set_epsilon(0.05)
        pp.set_model(self.model)
        self.assertAlmostEqual(1000000. ** 0.000001, pp.eval_pp(["c"]), places=9)

    # -----------------------------------------------------------------------

    def test_null_probability(self):
        pp = sppasPerplexity({"a": 0.9, "b": 0.1, "c": 0.})
        pp.set_epsilon(0.05)
        self.assertEqual(pp.eval_pp(["a", "z"]), pp.eval_pp(["a", "c"]))
        self.assertAlmostEqual(20. ** 0.05, pp.eval_pp(["c"]))

    # -----------------------------------------------------------------------

    def test_ngrams(self):
        pp = sppasPerplexity({"a b": 0.5, "b a": 0.5}, 2)
        self.assertAlmostEqual(2., pp.eval_pp(["a", "b", "a"]))
        with self.assertRaises(InsideIntervalError) as e:
            pp.set_ngram(0)
        self.assertIn("Value 0 is out of range: expected value in range [1,8]", str(e.exception))
        with self.assertRaises(InsideIntervalError):
            pp.set_ngram(MAX_NGRAM + 1)
        pp.set_ngram(MAX_NGRAM)
        pp.set_ngram(1)

# ---------------------------------------------------------------------------


class TestKullbackLeibler(unittest.TestCase):

    def test_model_from_data(self):
        kl = sppasKullbackLeibler()
        kl.set_model_from_data(["b", "a", "b", "b"])
        self.assertEqual({"b": 0.75, "a": 0.25}, kl.get_model())
        for wrong in (None, list()):
            with self.assertRaises(EmptyError):
                kl.set_model_from_data(wrong)
            with self.assertRaises(EmptyError):
                kl.set_observations(wrong)
        self.assertEqual({"b": 0.75, "a": 0.25}, kl.get_model())

    # -----------------------------------------------------------------------

    def test_epsilon(self):
        kl = sppasKullbackLeibler()
        self.assertEqual(sppasKullbackLeibler.DEFAULT_EPSILON, kl.get_epsilon())
        kl.set_epsilon(0.1)
        self.assertEqual(0.1, kl.get_epsilon())
        kl.set_model({"a": 1.})
        kl.set_epsilon(0.)
        self.assertEqual(0.000001, kl.get_epsilon())
        kl.set_model({"a": 0.9, "b": 0.1, "c": 0.})
        for eps, expected in ((0.01, 0.01), (0.05, 0.05), (0.06, 0.1 / 3.), (0., 0.000001)):
            kl.set_epsilon(eps)
            self.assertAlmostEqual(expected, kl.get_epsilon())

    # -----------------------------------------------------------------------

    def test_missing_data(self):
        for kl in (sppasKullbackLeibler(), sppasKullbackLeibler({"a": 1.}),
                   sppasKullbackLeibler(observations=["a"])):
            with self.assertRaises(EmptyError):
                kl.eval_kld()

    # -----------------------------------------------------------------------

    def test_same_distribution(self):
        kl = sppasKullbackLeibler({"a": 0.5, "b": 0.5}, ["a", "b"])
        self.assertAlmostEqual(0., kl.eval_kld(), places=5)
        same = kl.eval_kld()
        kl.set_observations(["a", "a"])
        self.assertGreater(kl.eval_kld(), same)

    # -----------------------------------------------------------------------

    def test_null_probability(self):
        """An item with a null probability is like an item which is unknown."""
        for observations in (["a", "c"], ["a"], ["c"]):
            known = sppasKullbackLeibler({"a": 0.9, "b": 0.1}, observations)
            null = sppasKullbackLeibler({"a": 0.9, "b": 0.1, "c": 0.}, observations)
            for kl in (known, null):
                kl.set_epsilon(0.01)
            self.assertEqual(known.eval_kld(), null.eval_kld())

    # -----------------------------------------------------------------------

    def test_too_high_epsilon(self):
        kl = sppasKullbackLeibler({"a": 0.5, "b": 0.5})
        kl.set_epsilon(0.1)
        for item in ("a", "c"):
            kl.set_observations([item] * 9)
            self.assertGreater(kl.eval_kld(), 0.)
            for number in (10, 12):
                kl.set_observations([item] * number)
                with self.assertRaises(ValueError) as e:
                    kl.eval_kld()
                self.assertIn("0.100000", str(e.exception))
                self.assertIn("{:d} observations".format(number), str(e.exception))
