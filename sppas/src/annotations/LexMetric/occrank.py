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

from sppas.core.coreutils import sppasTypeError
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLabel
from sppas.src.resources import sppasUnigram

# ---------------------------------------------------------------------------


class OccRank(object):
    """A class to estimate occurrences and ranks of items of a tier.

    """

    def __init__(self, tier, alt=True):
        """Create an instance of OccRank.

        :param tier: (sppasTier)
        :param alt: (bool) Use alternative tags to estimate counts and rank

        """
        if isinstance(tier, sppasTier) is False:
            raise sppasTypeError(tier, "sppasTier")

        self.__tier = tier
        self.__alt = True
        self.set_use_alt(alt)
        self.__unigram = sppasUnigram()
        self.__estimate_counts()

    # -----------------------------------------------------------------------

    def __estimate_counts(self):
        self.__unigram = sppasUnigram()
        for ann in self.__tier:
            for label in ann.get_labels():
                if self.__alt is True:
                    for tag, score in label:
                        self.__unigram.add(tag.get_content())
                else:
                    tag = label.get_best()
                    if tag is not None:
                        self.__unigram.add(tag.get_content())

    # -----------------------------------------------------------------------

    def get_use_alt(self):
        """Return True if alternative tags are used."""
        return self.__alt

    # -----------------------------------------------------------------------

    def set_use_alt(self, value):
        """Either alternative tags are used or not.

        :param value: (bool)

        """
        alt = bool(value)
        if alt != self.__alt:
            self.__alt = alt
            self.__estimate_counts()

    # -----------------------------------------------------------------------

    def occ(self):
        """Return a tier with occurrences of all labels.

        :Example:
            input:   the | little | little | cat
            output:    1 |    2   |    2   |  1

        """
        new_tier = sppasTier("LM-Occ-%s" % self.__tier.get_name())
        new_tier.set_meta("occurrences_of_tier", self.__tier.get_name())

        for ann in self.__tier:
            location = ann.get_location().copy()
            labels = list()
            for label in ann.get_labels():
                if self.__alt is True:
                    occ_label = sppasLabel(tag=None)
                    for tag, score in label:
                        content = tag.get_content()
                        occ = self.__unigram.get_count(content)
                        occ_label.append(sppasTag(occ, "int"), score)
                    labels.append(occ_label)

                else:
                    tag = label.get_best()
                    if tag is None:
                        labels.append(sppasLabel(None))
                    else:
                        content = tag.get_content()
                        occ = self.__unigram.get_count(content)
                        labels.append(sppasLabel(sppasTag(occ, "int")))

            if len(labels) > 0:
                new_tier.create_annotation(location, labels)

        return new_tier

    # -----------------------------------------------------------------------

    def rank(self):
        """Return a tier with the rank of each label.

        :Example:
            input:   the | little | little | cat
            output:    1 |    1   |    2   |  1

        """
        new_tier = sppasTier("LM-Rank-%s" % self.__tier.get_name())
        new_tier.set_meta("rank_of_tier", self.__tier.get_name())
        unigram = sppasUnigram()

        for ann in self.__tier:
            location = ann.get_location().copy()
            labels = list()
            for label in ann.get_labels():
                if self.__alt is True:
                    rank_label = sppasLabel(tag=None)
                    for tag, score in label:
                        content = tag.get_content()
                        unigram.add(content)
                        occ = unigram.get_count(content)
                        rank_label.append(sppasTag(occ, "int"), score)
                    labels.append(rank_label)

                else:
                    tag = label.get_best()
                    if tag is None:
                        labels.append(sppasLabel(None))
                    else:
                        content = tag.get_content()
                        unigram.add(content)
                        occ = unigram.get_count(content)
                        labels.append(sppasLabel(sppasTag(occ, "int")))

            if len(labels) > 0:
                new_tier.create_annotation(location, labels)

        return new_tier
