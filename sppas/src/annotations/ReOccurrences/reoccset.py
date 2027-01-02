# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.ReOccurrences.reoccset.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  data structure for a set of re-occurrences.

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

from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasAnnotation
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLabel

from sppas.src.filters import sppasBaseValueSet

# ---------------------------------------------------------------------------


class sppasAnnReOccSet(sppasBaseValueSet):
    """Manager for a set of re-occurrences annotations.

    A sppasAnnReOccSet() manages a dictionary with:

        - key: an annotation
        - value: a list of re-occurring annotations

    """

    def __init__(self) -> None:
        """Create a sppasAnnReOccSet instance."""
        super(sppasAnnReOccSet, self).__init__()

    # -----------------------------------------------------------------------

    def copy(self) -> sppasAnnReOccSet:
        """Make a deep copy of self.

        Overridden to return a sppasAnnReOccSet() instead of a sppasBaseValueSet().

        :return: (sppasAnnReOccSet)

        """
        d = sppasAnnReOccSet()
        for data, value in self._data_set.items():
            d.append(data, value)

        return d

    # -----------------------------------------------------------------------

    def to_tier(self) -> list:
        """Create tiers from the data set.

        :return: (list of sppasTier) Sources, number of re-occurrences, re-occurrences

        """
        tier_src = sppasTier("Src")
        tier_nb = sppasTier("SrcNbReOcc")
        tier_reocc = sppasTier("ReOcc")

        for i, ann in enumerate(self._data_set):

            anns_reocc = self._data_set[ann]

            # the "source" annotation
            new_ann1 = tier_src.create_annotation(
                ann.get_location().copy(),
                sppasLabel(sppasTag("S" + str(i))))
            self.__ann_copy_metadata(ann, new_ann1)

            # the "nb re-occ" annotation
            new_ann2 = tier_nb.create_annotation(
                ann.get_location().copy(),
                sppasLabel(sppasTag(len(anns_reocc), "int")))
            self.__ann_copy_metadata(ann, new_ann2)

            # the "values", i.e. the re-occurrences themselves
            for reocc in anns_reocc:
                label = sppasLabel(sppasTag("R" + str(i)))
                self.__add_reocc(tier_reocc, reocc, label)

        return [tier_src, tier_nb, tier_reocc]

    # -----------------------------------------------------------------------

    @staticmethod
    def __add_reocc(tier_reocc: sppasTier, reocc: sppasAnnotation, label: sppasLabel) -> None:
        """Add a re-occurrence in the tier, or only its label if it already exists.

        The same annotation can be the re-occurrence of several sources: it
        has then a label for each source.

        :param tier_reocc: (sppasTier) Tier of the re-occurrences
        :param reocc: (sppasAnnotation) Re-occurrence to add
        :param label: (sppasLabel) Name of the re-occurrence

        """
        begin = reocc.get_lowest_localization()
        end = reocc.get_highest_localization()

        # Some other re-occurrences can overlap this one: the times have to be the same.
        already = None
        for ann in tier_reocc.find(begin, end, overlaps=False):
            if ann.get_lowest_localization().get_midpoint() == begin.get_midpoint() and \
                    ann.get_highest_localization().get_midpoint() == end.get_midpoint():
                already = ann
                break

        if already is None:
            tier_reocc.create_annotation(reocc.get_location().copy(), label)
        else:
            already.append_label(label)

    # -----------------------------------------------------------------------

    def __ann_copy_metadata(self, src: sppasAnnotation, dest: sppasAnnotation) -> None:
        """Copy all metadata, except the 'id'.

        :param src: (sppasAnnotation) The annotation with the metadata
        :param dest: (sppasAnnotation) The annotation in which they are copied

        """
        for key in src.get_meta_keys():
            if key != 'id':
                dest.set_meta(key, src.get_meta(key))

    # -----------------------------------------------------------------------

    def __and__(self, other: sppasAnnReOccSet) -> sppasAnnReOccSet:
        """Implements the '&' operator between 2 data sets.

        Overridden to return a sppasAnnReOccSet() instead of a sppasBaseValueSet().

        :param other: (sppasAnnReOccSet)
        :return: (sppasAnnReOccSet) The annotations which are in both sets

        """
        d = sppasAnnReOccSet()
        for data in self:
            if data in other:
                d.append(data, self.get_value(data))
                d.append(data, other.get_value(data))

        return d
