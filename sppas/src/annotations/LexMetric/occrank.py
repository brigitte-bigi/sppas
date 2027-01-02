# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.annotations.LexMetric.occrank.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Part the LexMetric automatic annotation for occurrences and ranks.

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
from sppas.core.coreutils import sppasTypeError
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLabel
from sppas.src.resources import sppasUnigram

# ---------------------------------------------------------------------------


class OccRank(object):
    """Estimate occurrences and ranks of items of a tier.

    An item is the text of a tag. Neither an empty text nor a symbol of an
    orthographic transcription is an item. The alternative tags of a label
    are either all items or ignored.

    """

    def __init__(self, tier: sppasTier, alt: bool = True) -> None:
        """Create an instance of OccRank.

        :param tier: (sppasTier) The tier with the items
        :param alt: (bool) Use alternative tags to estimate counts and rank
        :raises: sppasTypeError: The given tier is not a sppasTier

        """
        if isinstance(tier, sppasTier) is False:
            raise sppasTypeError(tier, "sppasTier")

        self.__tier = tier
        self.__alt = True
        self.set_use_alt(alt)
        self.__unigram = sppasUnigram()
        self.__estimate_counts()

    # -----------------------------------------------------------------------

    def __estimate_counts(self) -> None:
        """Estimate the number of occurrences of each item of the tier."""
        self.__unigram = sppasUnigram()
        for ann in self.__tier:
            for label in ann.get_labels():
                for tag, score in self.__get_tags(label):
                    self.__unigram.add(tag.get_content())

    # -----------------------------------------------------------------------

    def __get_tags(self, label: sppasLabel) -> list:
        """Return the tags to be counted.

        Neither an empty text nor a symbol of an orthographic transcription
        is an item.

        :param label: (sppasLabel)
        :return: (list of (sppasTag, score)) All the tags or only the best one

        """
        tags = list()
        if self.__alt is True:
            tags = [(tag, score) for tag, score in label]
        elif label.get_best() is not None:
            tags = [(label.get_best(), None)]

        items = list()
        for tag, score in tags:
            content = tag.get_content()
            if len(content) > 0 and content not in symbols.ortho:
                items.append((tag, score))

        return items

    # -----------------------------------------------------------------------

    @staticmethod
    def __has_tag(labels: list) -> bool:
        """Return True if at least one of the labels has a tag.

        :param labels: (list of sppasLabel)
        :return: (bool)

        """
        for label in labels:
            if label.is_tagged() is True:
                return True
        return False

    # -----------------------------------------------------------------------

    def get_use_alt(self) -> bool:
        """Return True if alternative tags are used."""
        return self.__alt

    # -----------------------------------------------------------------------

    def set_use_alt(self, value: bool) -> None:
        """Either alternative tags are used or not.

        :param value: (bool) True to use all the tags of a label, False to use only the best one

        """
        alt = bool(value)
        if alt != self.__alt:
            self.__alt = alt
            self.__estimate_counts()

    # -----------------------------------------------------------------------

    def occ(self) -> sppasTier:
        """Return a tier with occurrences of all labels.

        :example:
            input:   the | little | little | cat
            output:    1 |    2   |    2   |  1

        :return: (sppasTier) The annotations without any item are not in this tier

        """
        new_tier = sppasTier("LM-Occ-%s" % self.__tier.get_name())
        new_tier.set_meta("occurrences_of_tier", self.__tier.get_name())

        for ann in self.__tier:
            location = ann.get_location().copy()
            labels = list()
            for label in ann.get_labels():
                occ_label = sppasLabel(tag=None)
                for tag, score in self.__get_tags(label):
                    occ = self.__unigram.get_count(tag.get_content())
                    occ_label.append(sppasTag(occ, "int"), score)
                labels.append(occ_label)

            if self.__has_tag(labels) is True:
                new_tier.create_annotation(location, labels)

        return new_tier

    # -----------------------------------------------------------------------

    def rank(self) -> sppasTier:
        """Return a tier with the rank of each label.

        :example:
            input:   the | little | little | cat
            output:    1 |    1   |    2   |  1

        :return: (sppasTier) The annotations without any item are not in this tier

        """
        new_tier = sppasTier("LM-Rank-%s" % self.__tier.get_name())
        new_tier.set_meta("rank_of_tier", self.__tier.get_name())
        unigram = sppasUnigram()

        for ann in self.__tier:
            location = ann.get_location().copy()
            labels = list()
            for label in ann.get_labels():
                rank_label = sppasLabel(tag=None)
                for tag, score in self.__get_tags(label):
                    content = tag.get_content()
                    unigram.add(content)
                    occ = unigram.get_count(content)
                    rank_label.append(sppasTag(occ, "int"), score)
                labels.append(rank_label)

            if self.__has_tag(labels) is True:
                new_tier.create_annotation(location, labels)

        return new_tier
