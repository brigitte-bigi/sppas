# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.analysis.tierstats.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Statistical distribution system for annotations of a tier.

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
from itertools import product

from sppas.src.anndata import sppasAnnotation
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTier
from sppas.src.calculus.stats.descriptivesstats import sppasDescriptiveStatistics
from sppas.src.calculus.infotheory.utilit import MAX_NGRAM
from sppas.src.calculus.calculusexc import InsideIntervalError

# ----------------------------------------------------------------------------


class sppasTierStats(object):
    """Estimate descriptive statistics of annotations of a tier.

    Map a tier into a dictionary where:

        - key is a tag, or the tags of an n-gram separated by a space
        - value is the list of observed durations of this tag in annotations

    The duration of an annotation is the one of its tag if it has only one
    label. If it has several labels, the duration of each one is unknown: 0.

    The labels without tag are ignored.

    """

    def __init__(self, tier: sppasTier | list | None = None, n: int = 1, with_radius: int = 0,
                 with_alt: bool = False):
        """Create a new TierStats instance.

        :param tier: (sppasTier|list|None) The tier, or a list of tiers
        :param n: (int) n-gram value, ranging 1..MAX_NGRAM
        :param with_radius: (int) How to use the radius, see set_with_radius()
        :param with_alt: (bool) Use the alternative tags of the labels
        :raises: InsideIntervalError: n is out of range

        """
        self.tier = tier
        self._with_radius = 0
        self._with_alt = with_alt
        self._ngram = 1

        self.set_with_radius(with_radius)
        self.set_ngram(n)

    # ------------------------------------------------------------------
    # Getters
    # ------------------------------------------------------------------

    def get_ngram(self) -> int:
        """Return the n-gram value."""
        return self._ngram

    # ------------------------------------------------------------------

    def get_with_radius(self) -> int:
        """Return how to use the radius to estimate the durations.

        :return: (int) See set_with_radius()

        """
        return self._with_radius

    # ------------------------------------------------------------------

    def get_with_alt(self) -> bool:
        """Return True if the alternative tags are used."""
        return self._with_alt

    # ------------------------------------------------------------------

    def get_tier(self) -> sppasTier | list | None:
        """Return the tier, or the list of tiers, to estimate stats."""
        return self.tier

    # ------------------------------------------------------------------
    # Setters
    # ------------------------------------------------------------------

    def set_with_radius(self, with_radius: int) -> None:
        """Set the with_radius option, used to estimate the duration.

        with_radius can take the following values:

            - 0 means to use the midpoints only;
            - a negative value means to start at (midpoint-radius): the
              radius values are added to the duration;
            - a positive value means to start at (midpoint+radius): the
              radius values are deducted from the duration, which is 0 at least.

        :param with_radius: (int) Fix the with_radius option

        """
        self._with_radius = int(with_radius)

    # ------------------------------------------------------------------

    def set_withalt(self, withalt: bool) -> None:
        """Set the withalt option, used to select the tags of the labels.

        :param withalt: (bool) False to use only the tag with the higher score \
            of each label, True to use all the tags of each label

        """
        self._with_alt = withalt

    # ------------------------------------------------------------------

    def set_ngram(self, n: int) -> None:
        """Set the n value of the n-grams.

        It is used to fix the history size (at least =1).

        :param n: (int) n-gram value, ranging 1..MAX_NGRAM
        :raises: InsideIntervalError: n is out of range

        """
        n = int(n)
        if 0 < n <= MAX_NGRAM:
            self._ngram = n
        else:
            raise InsideIntervalError(n, 1, MAX_NGRAM)

    # ------------------------------------------------------------------
    # Workers
    # ------------------------------------------------------------------

    def ds(self) -> sppasDescriptiveStatistics:
        """Create the descriptive statistics of the given tier.

        They are empty if there is no tier.

        :return: (sppasDescriptiveStatistics) key=n-gram, value=list of durations

        """
        ngrams = list()
        for t in self.__tiers_to_tuple():
            ngrams.extend(self.__ngrams(t))
        items = sppasTierStats.tuple_to_dict(ngrams)

        return sppasDescriptiveStatistics(items)

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    def __tiers_to_tuple(self) -> list:
        """Return the label/duration pairs of each tier.

        :return: (list of tuple)

        """
        if self.tier is None:
            return list()

        tiers = self.tier
        if isinstance(self.tier, list) is False:
            tiers = [self.tier]

        return [self.__tier_to_tuple(tier) for tier in tiers]

    # ------------------------------------------------------------------

    def __tier_to_tuple(self, tier: sppasTier) -> tuple:
        """Return the label/duration pairs of a given tier.

        There is one item for each label. It contains a pair for each tag of
        the label which is used.

        :param tier: (sppasTier)
        :return: (tuple of tuple of tuple)

        """
        items = list()
        for ann in tier:
            labels = ann.get_labels()
            dur = 0.
            if len(labels) == 1:
                dur = self.__get_duration(ann)

            for label in labels:
                pairs = [(tag.get_content(), dur) for tag in self.__get_tags(label)]
                if len(pairs) > 0:
                    items.append(tuple(pairs))

        return tuple(items)

    # ------------------------------------------------------------------

    def __get_tags(self, label: sppasLabel) -> list:
        """Return the tags of a label to be used.

        :param label: (sppasLabel)
        :return: (list of sppasTag) Empty if the label has no tag

        """
        if label.is_tagged() is False:
            return list()
        if self._with_alt is False:
            return [label.get_best()]

        return [tag for tag, score in label]

    # ------------------------------------------------------------------

    def __get_duration(self, ann: sppasAnnotation) -> float:
        """Return the duration of an annotation, according to the radius option.

        :param ann: (sppasAnnotation)
        :return: (float) Positive value or 0

        """
        duration = ann.get_location().get_best().duration()
        if self._with_radius < 0:
            return duration.get_value() + duration.get_margin()
        if self._with_radius > 0:
            return max(0., duration.get_value() - duration.get_margin())

        return duration.get_value()

    # ------------------------------------------------------------------

    def __ngrams(self, items: tuple) -> list:
        """Return the sequences of n label/duration pairs.

        The tags of a label are alternatives: they never follow each other in
        an n-gram, there is one n-gram for each of them.

        :param items: (tuple) The label/duration pairs of each label
        :return: (list of tuple)

        """
        ngrams = list()
        for i in range(len(items) - self._ngram + 1):
            ngrams.extend(product(*items[i:i + self._ngram]))

        return ngrams

    # ------------------------------------------------------------------

    @staticmethod
    def tuple_to_dict(items: list | tuple) -> dict:
        """Convert n-grams into a dictionary.

        :param items: (list|tuple) the n-grams, i.e. tuples of label/duration pairs
        :return: (dict) key=text, value=list of durations

        """
        d = dict()
        for item in items:
            dur = sum([i[1] for i in item])
            text = " ".join([i[0] for i in item])
            if text not in d:
                d[text] = []
            d[text].append(dur)
        return d
