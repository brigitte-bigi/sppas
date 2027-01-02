# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.annotations.IVA.sppasiva.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  SPPAS integration of the IVA automatic annotation.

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
from sppas.core.coreutils import IOExtensionError
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLabel
from sppas.src.anndata.aio.aioutils import serialize_labels
from sppas.src.anndata.aio.phonedit import sppasSignaix

from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..annotationsexc import AnnotationOptionError
from ..annotationsexc import NoTierInputError
from ..annotationsexc import BadInputError
from ..annotationsexc import EmptyInputError
from ..annotationsexc import EmptyOutputError
from ..autils import sppasFiles

from .intervalvaluesanalysis import IntervalValuesAnalysis

# ----------------------------------------------------------------------------


class sppasIVA(sppasBaseAnnotation):
    """Estimate IVA on a tier.

    Get or create segments then map them into a dictionary where:

        - key is a label assigned to the segment;
        - value is the list of observed values in the segment.

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasIVA instance.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        super(sppasIVA, self).__init__("iva.json", log)

        # List of the tags to create segments
        self._separators = ['#', '+', '*', '@', 'dummy']

    # -----------------------------------------------------------------------
    # Methods to fix options
    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()
            if "iva_prefix_label" == key:
                self.set_sgmt_prefix_label(opt.get_value())

            elif "values" == key:
                self.set_input_tiername_values(opt.get_value())

            elif "segments" == key:
                self.set_input_tiername_segments(opt.get_value())

            elif "separators" == key:
                self.set_segments_separators(opt.get_value())

            elif "occ" == key:
                self.set_eval(occ=opt.get_value())

            elif "total" == key:
                self.set_eval(total=opt.get_value())

            elif "mean" == key:
                self.set_eval(mean=opt.get_value())

            elif "median" == key:
                self.set_eval(median=opt.get_value())

            elif "stdev" == key:
                self.set_eval(stdev=opt.get_value())

            elif "linreg" == key:
                self.set_eval(linreg=opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------

    def set_sgmt_prefix_label(self, prefix: str) -> None:
        """Fix the prefix to add to each segment.

        :param prefix: (str) Default is 'sgmt_'

        """
        sp = sppasUnicode(prefix)
        tg = sp.to_strip()
        if len(tg) > 0:
            self._options['iva_prefix_label'] = tg

    # -----------------------------------------------------------------------

    def set_input_tiername_values(self, tiername: str) -> None:
        """Fix the name of the tier with values.

        :param tiername: (str) Default is 'PitchTier'

        """
        sp = sppasUnicode(tiername)
        tg = sp.to_strip()
        if len(tg) > 0:
            self._options['values'] = tg

    # -----------------------------------------------------------------------

    def set_input_tiername_segments(self, tiername: str) -> None:
        """Fix the name of the tier with segments.

        :param tiername: (str) Default is 'TokensAlign'

        """
        sp = sppasUnicode(tiername)
        tg = sp.to_strip()
        if len(tg) > 0:
            self._options['segments'] = tg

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

    # -----------------------------------------------------------------------

    def set_eval(self, occ: bool | None = None, total: bool | None = None, mean: bool | None = None,
                 median: bool | None = None, stdev: bool | None = None, linreg: bool | None = None) -> None:
        """Set IVA evaluations to perform.

        An evaluation is not changed if its value is None.

        :param occ: (bool|None) Estimates the number of values in segments.
        :param total: (bool|None) Estimates total of values in segments.
        :param mean: (bool|None) Estimates mean of values in segments.
        :param median: (bool|None) Estimates median of values in segments.
        :param stdev: (bool|None) Estimates standard deviation of values in segments.
        :param linreg: (bool|None) Estimates linear regression of values in segments.

        """
        if occ is not None:
            self._options['occ'] = bool(occ)
        if total is not None:
            self._options['total'] = bool(total)
        if mean is not None:
            self._options['mean'] = bool(mean)
        if median is not None:
            self._options['median'] = bool(median)
        if stdev is not None:
            self._options['stdev'] = bool(stdev)
        if linreg is not None:
            self._options['linreg'] = bool(linreg)

    # -----------------------------------------------------------------------
    # Workers
    # -----------------------------------------------------------------------

    def tier_to_segments(self, input_tier: sppasTier) -> sppasTier:
        """Create segment intervals.

        Without separators, each annotation of the given tier is a segment.

        :param input_tier: (sppasTier) A tier with intervals
        :return: (sppasTier) The segments, labelled with the prefix and their number

        """
        if len(self._separators) > 0:
            intervals = input_tier.export_to_intervals(self._separators)
        else:
            # The labels of the segments are neither in the controlled vocabulary
            # of the tier nor necessarily of the same type.
            intervals = input_tier.copy()
            intervals.set_ctrl_vocab(None)
            for ann in intervals:
                ann.set_labels(None)
        intervals.set_name("IVA-Segments")

        for i, tg in enumerate(intervals):
            tag_str = self._options['iva_prefix_label']
            tag_str += str(i+1)
            tg.set_labels([sppasLabel(sppasTag(tag_str))])

        return intervals

    # ----------------------------------------------------------------------

    def tier_to_labelled_segments(self, segments: sppasTier, input_tier_values: sppasTier) -> tuple:
        """Create the segment intervals within the values.

        If a value has alternatives, only the best one is in the dict.

        :param segments: (sppasTier) segment intervals to get values
        :param input_tier_values: (sppasTier) tags are float/int values
        :return: (dict, sppasTier) Values of each segment, labelled segments

        """
        intervals_tier = segments.copy()
        intervals_tier.gen_id()
        intervals_tier.set_name("IVA-Values")
        for i, tg in enumerate(intervals_tier):
            tg.set_labels(None)

        iva_items = dict()

        for i, tg in enumerate(intervals_tier):
            iva_ann = segments[i]
            iva_label = serialize_labels(iva_ann.get_labels())

            values_anns = input_tier_values.find(tg.get_lowest_localization(), tg.get_highest_localization())
            all_labels = list()
            for ann in values_anns:
                ann_labels = ann.get_labels()
                all_labels.extend(ann_labels)
            tg.set_labels(all_labels)

            # Append in the list of values of this IVA
            iva_items[iva_label] = list()
            for label in all_labels:
                tag = label.get_best()
                if tag is not None:
                    iva_items[iva_label].append(tag.get_typed_content())

        return iva_items, intervals_tier

    # -----------------------------------------------------------------------

    @staticmethod
    def iva_to_tier(iva_result: dict, sgmts_tier: sppasTier, tier_name: str, tag_type: str = "float") -> sppasTier:
        """Create a tier from one of the IVA result (mean, sd, ...).

        The annotation of a segment without result has no label.

        :param iva_result: (dict) One of the results of IVA
        :param sgmts_tier: (sppasTier) Tier with the segments
        :param tier_name: (str) Name of the output tier
        :param tag_type: (str) Type of the sppasTag to be included
        :return: (sppasTier)

        """
        tier = sppasTier(tier_name)

        for iva_ann in sgmts_tier:
            iva_label = serialize_labels(iva_ann.get_labels())
            loc = iva_ann.get_location().copy()
            if iva_label not in iva_result:
                tier.create_annotation(loc)
                continue

            tag_value = iva_result[iva_label]
            if tag_type == "float":
                tag_value = round(tag_value, 5)

            tier.create_annotation(loc, sppasLabel(sppasTag(tag_value, tag_type)))

        return tier

    # ----------------------------------------------------------------------

    @staticmethod
    def iva_to_tier_reglin(iva_result: dict, sgmts_tier: sppasTier, intercept: bool = True) -> sppasTier:
        """Create a tier with either the intercept or the slope of the IVA result.

        The annotation of a segment without result has no label.

        :param iva_result: (dict) Key is the label of the segment, value is (intercept, slope)
        :param sgmts_tier: (sppasTier) Tier with the segments
        :param intercept: (bool) Export the intercept. If False, export Slope.
        :return: (sppasTier)

        """
        if intercept is True:
            tier = sppasTier('IVA-Intercept')
        else:
            tier = sppasTier('IVA-Slope')

        for iva_ann in sgmts_tier:
            iva_label = serialize_labels(iva_ann.get_labels())
            loc = iva_ann.get_location().copy()
            if iva_label not in iva_result:
                tier.create_annotation(loc)
                continue

            if intercept is True:
                tag_value = iva_result[iva_label][0]
            else:
                tag_value = iva_result[iva_label][1]

            tag_value = round(tag_value, 5)
            tier.create_annotation(loc, sppasLabel(sppasTag(tag_value, "float")))

        return tier

    # ----------------------------------------------------------------------

    def convert(self, input_tier_values: sppasTier, input_tier_segments: sppasTier) -> sppasTranscription:
        """Estimate IVA on the given input tier with values.

        :param input_tier_values: (sppasTier) Tier with numerical values.
        :param input_tier_segments: (sppasTier) Tier with intervals.
        :return: (sppasTranscription) The segments, their values and the results

        """
        trs_out = sppasTranscription("IntervalValuesAnalysis")

        # Create the segments: intervals between separators
        segments = self.tier_to_segments(input_tier_segments)
        segments.set_meta('segments_of_tier', input_tier_segments.get_name())
        trs_out.append(segments)

        # Create the segments labelled with the values and values' items
        iva_items, val_segs_tier = self.tier_to_labelled_segments(segments, input_tier_values)
        trs_out.append(val_segs_tier)

        # Estimate IVA on items of the dict
        ts = IntervalValuesAnalysis(iva_items)

        # Nothing can be measured in a segment without any value
        measured_items = dict()
        for iva_label in iva_items:
            if len(iva_items[iva_label]) > 0:
                measured_items[iva_label] = iva_items[iva_label]
        measures = IntervalValuesAnalysis(measured_items)

        # Put IVA results into tiers
        if self._options['occ'] is True:
            tier = sppasIVA.iva_to_tier(ts.len(), segments, "IVA-Occurrences", "int")
            trs_out.append(tier)

        if self._options['total'] is True:
            tier = sppasIVA.iva_to_tier(ts.total(), segments, "IVA-Total")
            trs_out.append(tier)

        if self._options['mean'] is True:
            tier = sppasIVA.iva_to_tier(measures.mean(), segments, "IVA-Mean")
            trs_out.append(tier)

        if self._options['median'] is True:
            tier = sppasIVA.iva_to_tier(measures.median(), segments, "IVA-Median")
            trs_out.append(tier)

        if self._options['stdev'] is True:
            tier = sppasIVA.iva_to_tier(measures.stdev(), segments, "IVA-StdDev")
            trs_out.append(tier)

        if self._options['linreg'] is True:
            tier = sppasIVA.iva_to_tier_reglin(measures.intercept_slope(), segments, True)
            trs_out.append(tier)

            tier = sppasIVA.iva_to_tier_reglin(measures.intercept_slope(), segments, False)
            trs_out.append(tier)

        return trs_out

    # -----------------------------------------------------------------------

    def get_input_tiers(self, input_files: list) -> tuple:
        """Return tiers with values and segments.

        The files which are not annotated ones are ignored. The pitch values of
        a .hz file are also available in a tier with name "PitchTier".

        :param input_files: (list of str) Names of the annotated files
        :raises: IOExtensionError: A tier is missing, and a file is not supported
        :raises: NoTierInputError: A tier is not in the files
        :raises: EmptyInputError: A tier has no annotation
        :raises: BadInputError: The segments are not intervals, or the values are not numbers
        :return: (sppasTier, sppasTier) Values, segments

        """
        # Get the tiers with values and segments
        tier_values_input = None
        tier_segments_input = None
        extension_error = None

        for filename in input_files:
            try:
                parser = sppasTrsRW(filename)
                trs_input = parser.read()
            except IOExtensionError as e:
                logging.info("Not an annotated file: {:s}.".format(filename))
                if extension_error is None:
                    extension_error = e
                continue

            if isinstance(trs_input, sppasSignaix) is True:
                trs_input.append(trs_input.to_pitch_tier())

            if tier_values_input is None:
                tier_values_input = trs_input.find(self._options['values'])
            if tier_segments_input is None:
                tier_segments_input = trs_input.find(self._options['segments'])

        # Check input tiers
        if tier_values_input is None:
            logging.error("Tier with values not found: {:s}".format(self._options['values']))
            if extension_error is not None:
                raise extension_error
            raise NoTierInputError
        if tier_segments_input is None:
            logging.error("Tier with segments not found: {:s}".format(self._options['segments']))
            if extension_error is not None:
                raise extension_error
            raise NoTierInputError
        for tier in (tier_values_input, tier_segments_input):
            if tier.is_empty() is True:
                raise EmptyInputError(name=tier.get_name())
        if tier_segments_input.is_interval() is False:
            logging.error("The tier with segments should be of type: Interval")
            raise BadInputError
        if any((tier_values_input.is_float(), tier_values_input.is_int())) is False:
            raise BadInputError
        
        return tier_values_input, tier_segments_input

    # -----------------------------------------------------------------------
    # Apply the annotation on one given file
    # -----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        :param input_files: (list of str) Values and Segments in a single file or in different ones
        :param output: (str|None) The output file name
        :raises: EmptyOutputError: No segment, no file is created
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        tier_values, tier_segments = self.get_input_tiers(input_files)
        
        # Estimate IVA on the tiers
        trs_output = self.convert(tier_values, tier_segments)
        trs_output.set_meta('iva_result_of', input_files[0])

        # Save result in a file
        if output is not None:
            if trs_output.find("IVA-Segments").is_empty() is False:
                output_file = self.fix_out_file_ext(output)
                parser = sppasTrsRW(output_file)
                parser.write(trs_output)
                return [output_file]
            else:
                raise EmptyOutputError

        return trs_output

    # ----------------------------------------------------------------------

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename.

        :return: (str)

        """
        return self._options.get("outputpattern", "-iva")

    # -----------------------------------------------------------------------

    def get_input_patterns(self) -> list:
        """Return the patterns this annotation expects for its input filenames.

        :return: (list of str) Pattern of the values and the one of the segments

        """
        return [
            self._options.get("inputpattern1", ""),
            self._options.get("inputpattern2", "-palign")
            ]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_extensions() -> list:
        """Return the extensions this annotation expects for its input filenames.

        An annotated file with measure values (pitch, intensity...), and
        an annotated file with a sppasTier of type 'interval'.

        :return: (list of list of str)

        """
        return [
            sppasFiles.get_informat_extensions("ANNOT_MEASURE"),
            sppasFiles.get_informat_extensions("ANNOT_ANNOT")
            ]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_filetypes() -> list:
        """Types of file the annotation expects for its inputs, one list per input.

        The types are those of sppasFiles, and the inputs are in the order of
        get_input_extensions().

        :return: (list of list of str)

        """
        return [["ANNOT_MEASURE"], ["ANNOT_ANNOT"]]
