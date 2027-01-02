# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.annotations.LexMetric.sppaslexmetric.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: SPPAS integration of the LexMetric automatic annotation.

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
import logging

from sppas.core.coreutils import sppasUnicode
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLabel

from ..annotationsexc import NoTierInputError
from ..annotationsexc import EmptyInputError
from ..annotationsexc import EmptyOutputError
from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..annotationsexc import AnnotationOptionError
from .occrank import OccRank

# ----------------------------------------------------------------------------


class sppasLexMetric(sppasBaseAnnotation):
    """SPPAS integration of the occ and rank estimator.

    The result has a tier with the number of occurrences of each label and
    a tier with its rank. If the input is a tier of intervals, it also has
    the number of annotations and the number of labels in each segment. The
    segments are delimited by the separators, the empty intervals and the
    holes.

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasLexMetric instance.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        super(sppasLexMetric, self).__init__("lexmetric.json", log)

        # List of the tags to create segments
        self._separators = list()
        self.set_segments_separators(self._options['separators'])

    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()

            if "alt" == key:
                self.set_alt(opt.get_value())

            elif "tiername" == key:
                self.set_tiername(opt.get_value())

            elif "separators" == key:
                self.set_segments_separators(opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------

    def set_alt(self, alt: bool) -> None:
        """Fix the alt option, used to estimate occ and rank.

        :param alt: (bool) Use alternative tags

        """
        self._options['alt'] = bool(alt)

    # -----------------------------------------------------------------------

    def set_tiername(self, tier_name: str) -> None:
        """Fix the tiername option.

        :param tier_name: (str) Name of the tier to be used, not case-sensitive

        """
        self._options['tiername'] = sppasUnicode(tier_name).to_strip()

    # -----------------------------------------------------------------------

    def set_segments_separators(self, entry: str) -> None:
        """Fix the separators to create segments.

        :param entry: (str) Entries separated by whitespace.

        """
        sp = sppasUnicode(entry)
        tg = sp.to_strip()
        self._options['separators'] = tg
        if len(tg) > 0:
            self._separators = tg.split()
        else:
            self._separators = list()

    # ----------------------------------------------------------------------
    # Annotate
    # ----------------------------------------------------------------------

    def tier_to_segment_occ(self, input_tier: sppasTier) -> tuple:
        """Create segment intervals and eval the number of occurrences.

        Without separators, each annotation with a label is a segment.

        :param input_tier: (sppasTier) A tier with intervals
        :return: (sppasTier, sppasTier) Number of annotations and number of labels

        """
        if len(self._separators) > 0:
            occ_ann = input_tier.export_to_intervals(self.__get_typed_separators(input_tier))
        else:
            occ_ann = sppasTier("segments")
            for ann in input_tier:
                if ann.label_is_filled() is True:
                    occ_ann.create_annotation(ann.get_location().copy())
        occ_ann.set_name("LM-OccAnnInSegments")

        occ_lab = occ_ann.copy()
        occ_lab.gen_id()
        occ_lab.set_name("LM-OccLabInSegments")

        for tg1, tg2 in zip(occ_ann, occ_lab):
            values_anns = input_tier.find(tg1.get_lowest_localization(), tg1.get_highest_localization())
            tg1.set_labels([sppasLabel(sppasTag(str(len(values_anns)), "int"))])

            nbl = 0
            for a in values_anns:
                for label in a.get_labels():
                    tag = label.get_best()
                    if tag is not None and len(tag.get_content()) > 0:
                        nbl += 1
            tg2.set_labels([sppasLabel(sppasTag(str(nbl), "int"))])

        return occ_ann, occ_lab

    # ----------------------------------------------------------------------

    def __get_typed_separators(self, tier: sppasTier) -> list:
        """Return the separators, and their values in the type of the labels.

        :param tier: (sppasTier) A tier with texts, numbers or booleans
        :return: (list)

        """
        separators = list(self._separators)
        for ann in tier:
            for label in ann.get_labels():
                tag = label.get_best()
                if tag is not None and tag.get_content() in self._separators:
                    value = tag.get_typed_content()
                    if value not in separators:
                        separators.append(value)

        return separators

    # ----------------------------------------------------------------------

    def get_input_tier(self, input_files: list) -> sppasTier:
        """Return the input tier from the inputs.

        :param input_files: (list of str) Names of the files in which the tier is searched for
        :raises: NoTierInputError: The tier is not in the files
        :return: (sppasTier) The first tier with the expected name

        """
        for filename in input_files:
            parser = sppasTrsRW(filename)
            trs_input = parser.read()
            tier_spk = trs_input.find(self._options['tiername'], case_sensitive=False)
            if tier_spk is not None:
                return tier_spk

        logging.error("Tier with name '{:s}' not found in input file."
                      "".format(self._options['tiername']))
        raise NoTierInputError

    # -----------------------------------------------------------------------
    # Apply the annotation on one given file
    # -----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        :param input_files: (list of str) Time-aligned tokens, or other
        :param output: (str|None) The output file name
        :raises: NoTierInputError: The tier is not in the files
        :raises: EmptyInputError: The tier has no annotation
        :raises: EmptyOutputError: No label to be counted, no file is created
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        # Get the tier to be used
        tier = self.get_input_tier(input_files)
        if tier.is_empty() is True:
            raise EmptyInputError(name=tier.get_name())

        # Evaluate
        ocrk = OccRank(tier, self._options['alt'])
        occ_tier = ocrk.occ()
        rank_tier = ocrk.rank()

        # Create the transcription result
        trs_output = sppasTranscription(self.name)
        trs_output.set_meta('token_lexmetric_result_of', input_files[0])
        trs_output.append(occ_tier)
        trs_output.append(rank_tier)

        # A segment is an interval: it can't be created from points
        if tier.is_point() is False:
            sgmt_occ_ann_tier, sgmt_occ_lab_tier = self.tier_to_segment_occ(tier)
            trs_output.append(sgmt_occ_ann_tier)
            trs_output.append(sgmt_occ_lab_tier)

        # Save in a file
        if output is not None:
            if occ_tier.is_empty() is False:
                output_file = self.fix_out_file_ext(output)
                parser = sppasTrsRW(output_file)
                parser.write(trs_output)
                return [output_file]
            else:
                raise EmptyOutputError

        return trs_output

    # ----------------------------------------------------------------------

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename."""
        return self._options.get("outputpattern", "-lexm")
