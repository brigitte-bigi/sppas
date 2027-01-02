# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.ReOccurrences.sppasreocc.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  SPPAS integration of ReOccurrences automatic annotation

.. _This file is part of SPPAS: <https://sppas.org/>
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

from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import sppasUnicode
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTranscription

from ..annotationsexc import AnnotationOptionError
from ..annotationsexc import EmptyInputError
from ..annotationsexc import EmptyOutputError
from ..annotationsexc import NoTierInputError
from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport

from .reoccurrences import ReOccurences
from .reoccset import sppasAnnReOccSet

# ----------------------------------------------------------------------------


class sppasReOcc(sppasBaseAnnotation):
    """SPPAS integration of the automatic re-occurrences annotation.

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasReOcc instance with only the general rules.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        super(sppasReOcc, self).__init__("reoccurrences.json", log)
        self.__reocc = ReOccurences()
        self.max_span = 20

    # -----------------------------------------------------------------------
    # Methods to fix options
    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        Available options are:

            - tiername: name of the tier with the annotations
            - span: maximum number of annotations to search for re-occurrences

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()
            if "tiername" == key:
                self.set_tiername(opt.get_value())

            elif "span" == key:
                self.set_span(opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------
    # Getters and Setters
    # -----------------------------------------------------------------------

    def set_tiername(self, tier_name: str) -> None:
        """Fix the tiername option.

        :param tier_name: (str) Name of the tier with the annotations, not case-sensitive

        """
        self._options['tiername'] = sppasUnicode(tier_name).to_strip()

    # -----------------------------------------------------------------------

    def set_span(self, span: int) -> None:
        """Fix the span option.

        Span is the maximum number of annotations to search for re-occ.
        A value of 1 means to search only in the next annotation.

        :param span: (int) Value between 1 and 20
        :raises: IndexRangeException: Invalid span value

        """
        span = int(span)
        if 0 < span <= self.max_span:
            self._options['span'] = span
        else:
            raise IndexRangeException(span, 1, self.max_span)

    # ----------------------------------------------------------------------
    # The search for re-occurrences is here
    # ----------------------------------------------------------------------

    def detection(self, tier_spk1: sppasTier, tier_spk2: sppasTier) -> list:
        """Search for the re-occurrences of annotations.

        A re-occurrence starts after the end of the annotation. If the times
        are in seconds, it can also start until 40 ms before this end.

        The symbols of an orthographic transcription and the intervals without
        label are ignored: they are neither a source nor a re-occurrence, and
        they are not counted in the span.

        :param tier_spk1: (sppasTier) Annotations of the speaker
        :param tier_spk2: (sppasTier) Annotations of the interlocutor
        :raises: EmptyInputError: No annotation in the tier of the interlocutor
        :return: (list of sppasTier) Sources, number of re-occurrences and re-occurrences

        """
        if tier_spk2.is_empty() is True:
            raise EmptyInputError(tier_spk2.get_name())

        annset = sppasAnnReOccSet()
        is_float = isinstance(tier_spk2[-1].get_highest_localization().get_midpoint(), float)

        # Index of the first annotation of spk2 which can be after the current one of spk1
        first = 0
        for ann1 in tier_spk1:

            # Localization of the begin and the end of the current annotation of spk1
            begin_loc = ann1.get_lowest_localization()
            cur_loc = ann1.get_highest_localization()
            if is_float is True or isinstance(cur_loc.get_midpoint(), float):
                begin_loc = sppasPoint(float(begin_loc.get_midpoint()), 0.04)
                cur_loc = sppasPoint(float(cur_loc.get_midpoint()), 0.04)

            # The annotations of spk2 before the current one are also before the next ones
            while first < len(tier_spk2) and tier_spk2[first].get_lowest_localization() < begin_loc:
                first += 1

            # Search for the end of the next N annotations of spk2
            last_loc = None
            nb = 0
            idx = first
            while idx < len(tier_spk2) and nb < self._options["span"]:
                ann2 = tier_spk2[idx]
                ann2_begin = ann2.get_lowest_localization()
                ann2_end = ann2.get_highest_localization()
                if ann2_begin >= cur_loc:
                    if last_loc is None or ann2_end > last_loc:
                        last_loc = ann2_end
                    if ann2_begin > cur_loc and len(self.__reocc.get_filled_labels(ann2)) > 0:
                        nb += 1
                idx += 1

            # Select only the next N annotations of spk2
            anns2 = list()
            if last_loc is not None:
                for ann2 in tier_spk2.find(cur_loc, last_loc, overlaps=False):
                    if len(anns2) == self._options["span"]:
                        break
                    if len(self.__reocc.get_filled_labels(ann2)) > 0:
                        anns2.append(ann2)

            # Search for the re-occurring labels of annotations
            # -------------------------------------------------
            reoccs = self.__reocc.eval(ann1, anns2)
            if len(reoccs) > 0:
                annset.append(ann1, reoccs)

        return annset.to_tier()

    # ----------------------------------------------------------------------
    # Apply the annotation on a given file
    # -----------------------------------------------------------------------

    def get_inputs(self, input_files: list | tuple) -> tuple:
        """Return 2 tiers with name given in options.

        :param input_files: (list|tuple) Names of the files of each speaker
        :raises: Exception: Not exactly two lists of files
        :raises: NoTierInputError: The tier is not in the files of a speaker
        :return: (sppasTier, sppasTier) Speaker, interlocutor

        """
        if len(input_files) != 2:
            raise Exception("Invalid format of input files.")

        tier_src = None
        for filename in input_files[0]:
            parser = sppasTrsRW(filename)
            trs_input = parser.read()
            if tier_src is None:
                tier_src = trs_input.find(self._options['tiername'], case_sensitive=False)
        if tier_src is None:
            logging.error("A source tier with time-aligned items was expected but not found.")
            raise NoTierInputError

        tier_echo = None
        for filename in input_files[1]:
            parser = sppasTrsRW(filename)
            trs_input = parser.read()
            if tier_echo is None:
                tier_echo = trs_input.find(self._options['tiername'], case_sensitive=False)
        if tier_echo is None:
            logging.error("An echo tier with time-aligned items was expected but not found.")
            raise NoTierInputError

        return tier_src, tier_echo

    # -----------------------------------------------------------------------

    def run(self, input_files: list | tuple, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        Input files is a list with 2 lists of files:
        the main speaker and the echoing speaker.

        :param input_files: (list|tuple) Time-aligned items, Time-aligned items
        :param output: (str|None) The output file name
        :raises: NoTierInputError: No tier with the expected name
        :raises: EmptyInputError: No annotation in the tier of the interlocutor
        :raises: EmptyOutputError: No re-occurrence to save in the output file
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        # Get the tiers to be used
        tier_spk1, tier_spk2 = self.get_inputs(input_files)

        # Re-occurrences Automatic Detection
        new_tiers = self.detection(tier_spk1, tier_spk2)

        # Create the transcription result
        trs_output = sppasTranscription(self.name)
        trs_output.set_meta('annotation_result_of', input_files[0][0])
        for tier in new_tiers:
            trs_output.append(tier)

        # Save in a file
        if output is not None:
            if len(new_tiers[0]) > 0:
                output_file = self.fix_out_file_ext(output)
                parser = sppasTrsRW(output_file)
                parser.write(trs_output)
                # self.print_filename(output_file)
                return [output_file]
            else:
                raise EmptyOutputError

        return trs_output

    # ----------------------------------------------------------------------

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename.

        :return: (str)

        """
        return self._options.get("outputpattern", "-reocc")
