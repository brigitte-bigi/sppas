# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.Syll.sppassyll.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  SPPAS integration of Syllabification automatic annotation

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

from sppas.core.config import symbols
from sppas.core.config import annots
from sppas.core.coreutils import info
from sppas.core.coreutils import sppasUnicode

from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLabel

from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..searchtier import sppasFindTier
from ..annotationsexc import AnnotationOptionError
from ..annotationsexc import EmptyOutputError
from ..annotationsexc import NoTierInputError

from .syllabify import Syllabifier

# ----------------------------------------------------------------------------


class sppasSyll(sppasBaseAnnotation):
    """SPPAS integration of the automatic syllabification annotation.

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasSyll instance with only the general rules.

        Log is used for a better communication of the annotation process and its
        results. If None, logs are redirected to the default logging system.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        super(sppasSyll, self).__init__("syllabify.json", log)
        self.__syllabifier = Syllabifier()
        self.__lang = "und"

    # -----------------------------------------------------------------------

    def load_resources(self, config_filename: str, lang: str = "und", **kwargs) -> None:
        """Fix the syllabification rules from a configuration file.

        :param config_filename: (str) Name of the configuration file with the rules
        :param lang: (str) Iso639-3 of the language or "und" if unknown.

        """
        self.__lang = lang
        self.__syllabifier = Syllabifier(config_filename)

    # -----------------------------------------------------------------------
    # Methods to fix options
    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        Available options are:

            - usesintervals
            - usesphons
            - tiername
            - createclasses
            - createstructs

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()
            if "usesintervals" == key:
                self.set_usesintervals(opt.get_value())

            elif "usesphons" == key:
                self.set_usesphons(opt.get_value())

            elif "tiername" == key:
                self.set_tiername(opt.get_value())

            elif "createclasses" == key:
                self.set_create_tier_classes(opt.get_value())

            elif "createstructs" == key:
                self.set_create_tier_structures(opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # ------------------------------------------------------------------------

    def set_usesintervals(self, mode: bool) -> None:
        """Fix the usesintervals option.

        :param mode: (bool) True to syllabify inside specific (given) intervals.

        """
        self._options['usesintervals'] = mode

    # ----------------------------------------------------------------------

    def set_usesphons(self, mode: bool) -> None:
        """Fix the usesphons option.

        :param mode: (bool) True to syllabify by using only the tier with phonemes.

        """
        self._options['usesphons'] = mode

    # ----------------------------------------------------------------------

    def set_create_tier_classes(self, create: bool = True) -> None:
        """Fix the createclasses option.

        :param create: (bool) True to create the tier with the classes

        """
        self._options['createclasses'] = bool(create)

    # ----------------------------------------------------------------------

    def set_create_tier_structures(self, create: bool = True) -> None:
        """Fix the createstructs option.

        :param create: (bool) True to create the tier with the structures

        """
        self._options['createstructs'] = bool(create)

    # ----------------------------------------------------------------------

    def set_tiername(self, tier_name: str) -> None:
        """Fix the tiername option.

        :param tier_name: (str) Name of the tier with the intervals

        """
        self._options['tiername'] = sppasUnicode(tier_name).to_strip()

    # ----------------------------------------------------------------------
    # Syllabification of time-aligned phonemes stored into a tier
    # ----------------------------------------------------------------------

    def convert(self, phonemes: sppasTier, intervals: sppasTier | None = None) -> sppasTier:
        """Syllabify labels of a time-aligned phones tier.

        :param phonemes: (sppasTier) time-aligned phonemes tier
        :param intervals: (sppasTier|None) intervals to syllabify, None to use the ones between breaks
        :return: (sppasTier) Time-aligned syllables

        """
        if intervals is None:
            intervals = sppasSyll._phon_to_intervals(phonemes)

        syllables = sppasTier("SyllAlign")
        syllables.set_meta('syllabification_of_tier', phonemes.get_name())
        syllables.set_meta("linguistic_resource_rules", self.__syllabifier.get_rules_filename())

        for interval in intervals:

            # get the index of the phonemes containing the begin
            # of the interval
            start_phon_idx = phonemes.lindex(
                interval.get_lowest_localization())
            if start_phon_idx == -1:
                start_phon_idx = phonemes.mindex(
                    interval.get_lowest_localization(),
                    bound=-1)

            # get the index of the phonemes containing the end of the interval
            end_phon_idx = phonemes.rindex(interval.get_highest_localization())
            if end_phon_idx == -1:
                end_phon_idx = phonemes.mindex(
                    interval.get_highest_localization(),
                    bound=1)

            # syllabify within the interval
            if start_phon_idx != -1 and end_phon_idx != -1:
                self.syllabify_interval(phonemes,
                                        start_phon_idx,
                                        end_phon_idx,
                                        syllables)
            else:
                self.logfile.print_message(
                    (info(1224, "annotations")).format(interval),
                    indent=2, status=annots.warning)

        return syllables

    # ----------------------------------------------------------------------

    def make_classes(self, syllables: sppasTier) -> sppasTier:
        """Create the tier with syllable classes.

        :param syllables: (sppasTier) Time-aligned syllables
        :return: (sppasTier)

        """
        classes = sppasTier("SyllClassAlign")
        classes.set_meta('classes_of_tier', syllables.get_name())

        for syll in syllables:
            location = syll.get_location().copy()
            syll_tag = syll.get_best_tag()
            class_tag = sppasTag(
                self.__syllabifier.classes_phonetized(syll_tag.get_typed_content()))
            classes.create_annotation(location, sppasLabel(class_tag))

        return classes

    # ----------------------------------------------------------------------

    def make_structures(self, syllables: sppasTier) -> sppasTier:
        """Create the tier with syllable structures.

        :param syllables: (sppasTier) Time-aligned syllables
        :return: (sppasTier)

        """
        classes = sppasTier("SyllStructsAlign")
        classes.set_meta('structures_of_tier', syllables.get_name())

        for syll in syllables:
            location = syll.get_location().copy()
            syll_tag = syll.get_best_tag()
            class_tag = sppasTag(self.__syllabifier.structures_phonetized(syll_tag.get_typed_content()))
            classes.create_annotation(location, sppasLabel(class_tag))

        return classes

    # ----------------------------------------------------------------------

    def syllabify_interval(self, phonemes: sppasTier, from_p: int, to_p: int, syllables: sppasTier) -> None:
        """Perform the syllabification of one interval.

        :param phonemes: (sppasTier) Time-aligned phonemes
        :param from_p: (int) index of the first phoneme to be syllabified
        :param to_p: (int) index of the last phoneme to be syllabified
        :param syllables: (sppasTier) The tier in which the syllables are added

        """
        # create the sequence of phonemes to syllabify
        p = list()
        for ann in phonemes[from_p:to_p+1]:
            tag = ann.get_best_tag()
            p.append(tag.get_typed_content())

        # create the sequence of syllables
        s = self.__syllabifier.annotate(p)

        # add the syllables into the tier
        for i, syll in enumerate(s):
            start_idx, end_idx = syll

            # create the location
            begin = phonemes[start_idx+from_p].get_lowest_localization().copy()
            end = phonemes[end_idx+from_p].get_highest_localization().copy()
            location = sppasLocation(sppasInterval(begin, end))

            # create the label
            syll_string = Syllabifier.phonetize_syllables(p, [syll])
            label = sppasLabel(sppasTag(syll_string))

            # add the syllable
            syllables.create_annotation(location, label)

    # ----------------------------------------------------------------------
    # Apply the annotation on one given file
    # -----------------------------------------------------------------------

    def get_inputs(self, input_files: list) -> tuple:
        """Return the tier with aligned phonemes and the one with the intervals.

        :param input_files: (list of str) Names of the annotated files, None is ignored
        :raises: NoTierInputError: No tier with time-aligned phonemes
        :return: (sppasTier, sppasTier|None) Phonemes, intervals

        """
        tier = None
        intervals = None

        for filename in input_files:
            if filename is None:
                continue
            parser = sppasTrsRW(filename)
            trs_input = parser.read()
            if intervals is None:
                intervals = trs_input.find(self._options['tiername'])
            if tier is None:
                tier = sppasFindTier.aligned_phones(trs_input)

        # Check input tier
        if tier is None:
            logging.error("A tier with a time-aligned phonemes was not found.")
            raise NoTierInputError

        return tier, intervals

    # -----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        :param input_files: (list of str) Time-aligned phonemes
        :param output: (str|None) The output file name
        :raises: NoTierInputError: No tier with time-aligned phonemes
        :raises: EmptyOutputError: There are no tiers in the result
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        # Get the tier to syllabify
        tier_input, intervals = self.get_inputs(input_files)

        # Create the transcription result
        trs_output = sppasTranscription(self.name)
        trs_output.set_meta('annotation_result_of', input_files[0])
        trs_output.add_language_metadata(self.__lang)

        # Syllabify the tier
        if self._options['usesphons'] is True:
            tier_syll = self.convert(tier_input)
            trs_output.append(tier_syll)
            if self._options['createclasses']:
                trs_output.append(self.make_classes(tier_syll))
            if self._options['createstructs']:
                trs_output.append(self.make_structures(tier_syll))

        # Extra tier: syllabify between given intervals
        if self._options['usesintervals'] is True:
            if intervals is None:
                self.logfile.print_message(
                    (info(1264, "annotations")).format(tiername=self._options['tiername']),
                    indent=2,
                    status=annots.warning)
            else:
                tier_syll_int = self.convert(tier_input, intervals)
                tier_syll_int.set_name("SyllAlign-Intervals")
                tier_syll_int.set_meta('syllabification_used_intervals',
                                       intervals.get_name())
                trs_output.append(tier_syll_int)
                if self._options['createclasses']:
                    t = self.make_classes(tier_syll_int)
                    t.set_name("SyllClassAlign-Intervals")
                    trs_output.append(t)
                if self._options['createstructs']:
                    t = self.make_structures(tier_syll_int)
                    t.set_name("SyllStructsAlign-Intervals")
                    trs_output.append(t)

        # Save in a file
        if output is not None:
            if len(trs_output) > 0:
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
        return self._options.get("outputpattern", "-syll")

    def get_input_pattern(self) -> str:
        """Return the pattern this annotation expects for its input filename.

        :return: (str)

        """
        return self._options.get("inputpattern", "-palign")

    # -----------------------------------------------------------------------
    # Utilities:
    # -----------------------------------------------------------------------

    @staticmethod
    def _phon_to_intervals(phonemes: sppasTier) -> sppasTier:
        """Create the intervals to be syllabified.

        The symbols which were previously used into SPPAS are added to the ones
        of symbols.phone, for backward compatibility.

        :param phonemes: (sppasTier) Time-aligned phonemes
        :return: (sppasTier) The intervals between the breaks

        """
        stop = list(symbols.phone.keys())
        stop.append('#')
        stop.append('@@')
        stop.append('+')
        stop.append('gb')
        stop.append('lg')

        return phonemes.export_to_intervals(stop)
