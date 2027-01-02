# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.Align.models.tiermapping.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Map tags of annotated tiers.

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

from sppas.core.coreutils import u
from sppas.src.resources import sppasMapping
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasAnnotation
from sppas.src.anndata import sppasTier

# ---------------------------------------------------------------------------


class sppasMappingTier(sppasMapping):
    """Map content of annotations of a tier from a mapping table.

    A conversion table is used to map symbols of labels of a tier with new
    symbols. This class can convert either individual symbols or strings of
    symbols (syllables, words, ...) if a separator is given.

    Any symbols in the transcription tier which is not in the conversion
    table is replaced by a specific symbol (by default '*').

    """

    def __init__(self, dict_name: str | None = None) -> None:
        """Create a sppasMappingTier instance.

        :param dict_name: (str|None) The mapping dictionary.

        """
        super(sppasMappingTier, self).__init__(dict_name)
        self._delimiters = sppasMapping.DEFAULT_SEP
        self._map_symbols = False

    # -----------------------------------------------------------------------

    def get_delimiters(self) -> tuple | list:
        """Return the list of delimiters.

        :return: (tuple|list) One character each

        """
        return self._delimiters

    # -----------------------------------------------------------------------

    def set_delimiters(self, delimit_list: list | tuple) -> None:
        """Fix the list of characters to be used as symbol delimiters.

        If delimit_list is an empty list, the mapping system will map with a
        longest matching algorithm.

        :param delimit_list: (list|tuple) List of characters, for example [" ", ".", "-"]

        """
        delimit_list = list(delimit_list)
        # Each element of the list must contain only one character
        for i, c in enumerate(delimit_list):
            delimit_list[i] = u(c)[0]

        # Set the delimiters as Iterable() and not as List()
        self._delimiters = tuple(delimit_list)

    # -----------------------------------------------------------------------

    def set_map_symbols(self, value: bool) -> None:
        """Define if symbols have to be mapped or not.

        :param value: (bool)

        """
        self._map_symbols = value

    # -----------------------------------------------------------------------

    def map_tier(self, tier: sppasTier) -> sppasTier:
        """Run the mapping process on an input tier.

        :param tier: (sppasTier) The tier instance to map label symbols.
        :return: (sppasTier) a new tier

        """
        # Create the output tier
        new_tier = sppasTier(tier.get_name()+"-map")
        new_tier.set_media(tier.get_media())
        for key in tier.get_meta_keys():
            if key != 'id':
                new_tier.set_meta(key, tier.get_meta(key))
        new_tier.set_meta('tier_was_mapped_from', tier.get_name())

        # if no annotations
        if len(tier) == 0:
            return new_tier

        # always map, even if empty mapping table: it will copy annotations
        for ann in tier:
            new_tier.add(self.map_annotation(ann))

        return new_tier

    # -----------------------------------------------------------------------

    def map_annotation(self, annotation: sppasAnnotation) -> sppasAnnotation:
        """Run the mapping process on an annotation.

        :param annotation: (sppasAnnotation) annotation with symbols to map
        :return: (sppasAnnotation) a new annotation, its 'id' is another one

        """
        # Annotation without label
        if annotation.is_labelled() is False:
            a = annotation.copy()
            a.gen_id()
            return a

        # Map all tags of all labels, if tags are strings
        new_labels = list()
        for label in annotation.get_labels():
            new_labels.append(self.map_label(label))

        # Create an annotation with the new version of labels
        a = sppasAnnotation(annotation.get_location().copy(), new_labels)
        for m in annotation.get_meta_keys():
            if m != 'id':
                a.set_meta(m, annotation.get_meta(m))

        return a

    # -----------------------------------------------------------------------

    def map_label(self, label: sppasLabel) -> sppasLabel:
        """Run the mapping process on a label.

        :param label: (sppasLabel) label with symbols to map
        :return: (sppasLabel)

        """
        new_label = sppasLabel(None)
        for tag, score in label:
            new_tags = self.map_tag(tag)
            for new_tag in new_tags:
                s = None
                if score is not None:
                    s = float(score) / float(len(new_tags))
                new_label.append(new_tag, s)

        return new_label

    # -----------------------------------------------------------------------

    def map_tag(self, tag: sppasTag) -> list:
        """Run the mapping process on a tag.

        :param tag: (sppasTag) tag with symbols to map
        :return: (list of sppasTag) One tag per variant

        """
        # only non-empty strings can me mapped
        if tag.get_type() == 'str' and tag.is_empty() is False:
            # only speech can be mapped, not the symbols.
            if tag.is_speech() is True or self._map_symbols is True:

                result = list()
                content = tag.get_content()
                if content.startswith('{') and content.endswith('}'):
                    content = content[1:-1]
                mapped_content = self.map(content, self._delimiters)
                for content in mapped_content.split('|'):
                    result.append(sppasTag(content))
                return result

        return [tag.copy()]
