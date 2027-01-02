# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.Activity.sppasactivity.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  SPPAS integration of Activity automatic annotation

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
import os
import logging

from sppas.core.coreutils import info
from sppas.core.config import annots
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint

from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..annotationsexc import AnnotationOptionError
from ..searchtier import sppasFindTier
from ..annotationsexc import NoTierInputError
from .activity import Activity

# ---------------------------------------------------------------------------

MSG_EXTRA_TIER = (info(1270, "annotations"))

# ---------------------------------------------------------------------------


class sppasActivity(sppasBaseAnnotation):
    """SPPAS integration of the Activity generation.

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasActivity instance.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        sppasBaseAnnotation.__init__(self, "activity.json", log)
        self.__activity = Activity()

    # -----------------------------------------------------------------------
    # Methods to fix options
    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        Available options are:

            - duration

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()

            if "duration" == key:
                self.set_duration_tier(opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------

    def set_duration_tier(self, value: bool) -> None:
        """Fix the activity duration option.

        :param value: (bool) True to create the tier ActivityDuration

        """
        self._options['duration'] = bool(value)

    # -----------------------------------------------------------------------
    # Automatic annotation
    # -----------------------------------------------------------------------

    def convert(self, tier: sppasTier, tmin: sppasPoint, tmax: sppasPoint) -> tuple:
        """Create an Activity and ActivityDuration tier.

        The duration is None if the option is disabled. Both are None if the
        activity can't be created: a warning is added to the logs.

        :param tier: (sppasTier) Time-aligned tokens
        :param tmin: (sppasPoint) Beginning of the activity tier
        :param tmax: (sppasPoint) End of the activity tier
        :return: (sppasTier|None, sppasTier|None) Activity, duration

        """
        try:
            activity = self.__activity.get_tier(tier, tmin, tmax)
        except Exception as e:
            self.logfile.print_message(
                MSG_EXTRA_TIER.format(
                    tiername="Activity", message=str(e)),
                    indent=2, status=annots.warning)
            return None, None

        duration = None
        if self._options['duration'] is True:
            duration = sppasTier('ActivityDuration')
            for a in activity:
                interval = a.get_location().get_best()
                dur = round(interval.duration().get_value(), 6)
                duration.create_annotation(
                    sppasLocation(interval.copy()),
                    sppasLabel(sppasTag(dur, tag_type="float"))
                )

        return activity, duration

    # -----------------------------------------------------------------------

    def get_inputs(self, input_files: list) -> tuple:
        """Return the tier with aligned tokens and its limits.

        :param input_files: (list of str) Names of the annotated files
        :raises: NoTierInputError: No tier with time-aligned tokens
        :return: (sppasTier, sppasPoint, sppasPoint) Tier, beginning, end

        """
        tier = None
        annot_ext = [e.lower() for e in self.get_input_extensions()[0]]

        for filename in input_files:
            fn, fe = os.path.splitext(filename)

            if tier is None and fe.lower() in annot_ext:
                parser = sppasTrsRW(filename)
                trs_input = parser.read()
                tier = sppasFindTier.aligned_tokens(trs_input)
                if tier is not None:
                    tmin = trs_input.get_min_loc()
                    tmax = trs_input.get_max_loc()
                    return tier, tmin, tmax

        # Check input tier
        logging.error("Tier with time-aligned tokens not found.")
        raise NoTierInputError

    # -----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        Important: options could be changed!

        :param input_files: (list of str) Time-aligned tokens
        :param output: (str|None) The output file name
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        tok_tier, tmin, tmax = self.get_inputs(input_files)
        activity, duration = self.convert(tok_tier, tmin, tmax)

        trs_output = sppasTranscription(self.name)
        trs_output.set_meta('annotation_result_of', input_files[0])
        trs_output.append(activity)
        if duration is not None:
            trs_output.append(duration)

        # Save results
        if output is not None:
            output_file = self.fix_out_file_ext(output)
            parser = sppasTrsRW(output_file)
            parser.write(trs_output)
            return [output_file]

        return trs_output

    # -----------------------------------------------------------------------

    def get_input_patterns(self) -> list:
        """Return the patterns this annotation expects for its input filenames.

        :return: (list of str) One pattern per input

        """
        return [self._options.get("inputpattern", '-palign')]

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename.

        :return: (str)

        """
        return self._options.get("outputpattern", "-activity")
