# -*- coding : UTF-8 -*-
"""
:filename: sppas.src.annotations.StopWords.sppaswtpwds.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  SPPAS integration of the StopWords automatic annotation.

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
import os

from sppas.core.config import symbols
from sppas.core.coreutils import sppasUnicode
from sppas.core.coreutils import IOExtensionError

from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag

from ..annotationsexc import NoTierInputError
from ..annotationsexc import EmptyOutputError
from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..annotationsexc import AnnotationOptionError
from .stpwds import StopWords

# ----------------------------------------------------------------------------


class sppasStopWords(sppasBaseAnnotation):
    """SPPAS integration of the identification of stop words in a tier.

    The tier is the one with the time-aligned tokens of a speaker. The
    stop-words are the ones of the list of the language, if any, and the ones
    which are estimated from the tokens of the tier: see StopWords for the
    definition and its publication.

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new instance.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        super(sppasStopWords, self).__init__("stopwords.json", log)
        self._stops = StopWords()
        self.__lang = "und"

    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()

            if "alpha" == key:
                self.set_alpha(opt.get_value())

            elif "tiername" == key:
                self.set_tiername(opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------

    def set_alpha(self, alpha: float) -> None:
        """Fix the alpha option.

        Alpha is a coefficient to add specific stop-words in the list.
        Use 0 to not add any stopwords and use only the original list.

        :param alpha: (float) A value in range [0., 4.]
        :raises: IndexRangeException: The value is not in the range

        """
        self._stops.set_alpha(alpha)
        self._options['alpha'] = alpha

    # -----------------------------------------------------------------------

    def set_tiername(self, tier_name: str) -> None:
        """Fix the tiername option.

        :param tier_name: (str) Name of the tier with the tokens, not case-sensitive

        """
        self._options['tiername'] = sppasUnicode(tier_name).to_strip()

    # -----------------------------------------------------------------------

    def load_resources(self, lang_resources: str, lang: str | None = None) -> None:
        """Load a list of stop-words.

        The existing list is replaced. It is empty if the file can't be loaded.

        :param lang_resources: (str) Name of a file: its extension is replaced by '.stp'
        :param lang: (str|None) Iso639-3 of the language or None if unknown.

        """
        self.__lang = lang
        fn, fe = os.path.splitext(lang_resources)

        try:
            stp = fn + '.stp'
            self._stops.load(stp, merge=False)
            self.logfile.print_message(
                "The initial list contains {:d} stop-words"
                "".format(len(self._stops)), indent=0)

        except Exception as e:
            self._stops.clear()
            self.logfile.print_message(
                "No stop-words loaded: {:s}".format(str(e)), indent=1)

    # -----------------------------------------------------------------------

    def make_stp_tier(self, tier: sppasTier) -> sppasTier:
        """Return a tier indicating if entries are stop-words.

        The symbols of an orthographic transcription and the empty labels are
        ignored.

        :param tier: (sppasTier) Time-aligned tokens
        :raises: EmptyInputError: The tier has no annotation
        :raises: TooSmallInputError: There are not enough tokens in the tier
        :return: (sppasTier) One boolean label per token, its key is the token

        """
        # Evaluate the new list of stop words
        stops = self._stops.copy()
        nb = stops.evaluate(tier, merge=True)
        self.logfile.print_message(
            "Number of stop-words added to the list: {:d}".format(nb),
            indent=1)
        self.logfile.print_message(
            "The list contains {:d} stop-words"
            "".format(len(stops)), indent=1)
        logging.info("Vocabulary size: {:d}".format(stops.get_v()))
        logging.info("Threshold proba: {:f}".format(stops.get_threshold()))

        stp_tier = sppasTier('IsStopWord')
        for ann in tier:
            new_labels = list()
            for label in ann.get_labels():
                tag = label.get_best()
                if tag is None:
                    continue

                content = tag.get_content()
                if len(content) == 0 or content in symbols.ortho:
                    continue

                stp = stops.is_in(content)
                _label = sppasLabel(sppasTag(stp, tag_type="bool"))
                _label.set_key(content)
                new_labels.append(_label)

            stp_tier.create_annotation(ann.get_location().copy(), new_labels)

        return stp_tier

    # -----------------------------------------------------------------------
    # Apply the annotation on one given file
    # -----------------------------------------------------------------------

    def get_inputs(self, input_files: list) -> sppasTier:
        """Return the tier with aligned tokens.

        The files which are not annotated ones are ignored.

        :param input_files: (list of str) Names of the annotated files
        :raises: IOExtensionError: No tier, and a file is not supported
        :raises: NoTierInputError: The tier is not in the files
        :return: (sppasTier)

        """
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

            tier = trs_input.find(self._options['tiername'], case_sensitive=False)
            if tier is not None:
                return tier

        # No tier was found
        logging.error("A tier with name {:s} was not found."
                      "".format(self._options['tiername']))
        if extension_error is not None:
            raise extension_error
        raise NoTierInputError

    # ----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        :param input_files: (list of str) Time-aligned tokens
        :param output: (str|None) The output file name
        :raises: EmptyOutputError: No token in the tier, no file is created
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        # Get the tier to be used
        tier = self.get_inputs(input_files)

        # Detection
        stp_tier = self.make_stp_tier(tier)

        # Create the transcription result
        trs_output = sppasTranscription(self.name)
        trs_output.set_meta('annotation_result_of', input_files[0])
        trs_output.add_language_metadata(self.__lang)
        trs_output.append(stp_tier)

        # Save in a file
        if output is not None:
            if sppasStopWords.__has_labels(stp_tier) is True:
                output_file = self.fix_out_file_ext(output)
                parser = sppasTrsRW(output_file)
                parser.write(trs_output)
                return [output_file]
            else:
                raise EmptyOutputError

        return trs_output

    # ----------------------------------------------------------------------

    @staticmethod
    def __has_labels(tier: sppasTier) -> bool:
        """Return True if at least one annotation of the tier has a label.

        :param tier: (sppasTier)
        :return: (bool)

        """
        for ann in tier:
            if len(ann.get_labels()) > 0:
                return True

        return False

    # ----------------------------------------------------------------------

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename.

        :return: (str)

        """
        return self._options.get("outputpattern", "-stops")
