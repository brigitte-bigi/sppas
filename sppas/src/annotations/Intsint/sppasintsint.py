"""
:filename: sppas.src.annotations.Intsint.sppasintsint.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  SPPAS integration of the INTSINT automatic annotation.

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

from sppas.core.coreutils import IOExtensionError
from sppas.src.anndata.aio.phonedit import sppasSignaix
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag

from sppas.src.anndata.anndataexc import AnnDataTypeError
from sppas.src.anndata.anndataexc import AnnDataEqError

from ..annotationsexc import EmptyInputError
from ..annotationsexc import NoTierInputError
from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..searchtier import sppasFindTier
from ..autils import sppasFiles

from .intsint import Intsint

# ---------------------------------------------------------------------------


class sppasIntsint(sppasBaseAnnotation):
    """SPPAS integration of the INTSINT automatic annotation.

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new instance.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        super(sppasIntsint, self).__init__("intsint.json", log)
        self.__intsint = Intsint()

    # -----------------------------------------------------------------------
    # Methods to annotate
    # -----------------------------------------------------------------------

    @staticmethod
    def tier_to_anchors(momel_tier: sppasTier) -> list:
        """Return the anchors of a tier.

        :param momel_tier: (sppasTier) A PointTier with float values.
        :raises: AnnDataTypeError: A label or a localization is not a number
        :return: (list of tuple) List of (time, f0 value)

        """
        targets = list()
        for ann in momel_tier:
            # Get the f0 value
            tag = ann.get_best_tag(label_idx=0)
            try:
                f0 = float(tag.get_content())
            except TypeError:
                raise AnnDataTypeError(tag, 'float')
            except ValueError:
                raise AnnDataTypeError(tag, 'float')

            # Get the time value
            try:
                time = float(ann.get_highest_localization().get_midpoint())
            except TypeError:
                raise AnnDataTypeError(ann.get_highest_localization(), 'float')
            except ValueError:
                raise AnnDataTypeError(ann.get_highest_localization(), 'float')

            targets.append((time, f0))

        return targets

    # -------------------------------------------------------------------

    @staticmethod
    def tones_to_tier(tones: list, anchors_tier: sppasTier) -> sppasTier:
        """Convert the INTSINT result into a tier.

        :param tones: (list of str) The tone of each anchor
        :param anchors_tier: (sppasTier) The tier with the anchors
        :raises: AnnDataEqError: Not the same number of tones and anchors
        :return: (sppasTier)

        """
        if len(tones) != len(anchors_tier):
            raise AnnDataEqError("tones:"+str(len(tones)), "anchors:"+str(len(anchors_tier)))

        tier = sppasTier("INTSINT")
        for tone, anchor_ann in zip(tones, anchors_tier):
            # Create the label
            tag = sppasTag(tone)
            # Create the location
            location = anchor_ann.get_location().copy()
            # Create the annotation
            tier.create_annotation(location, sppasLabel(tag))

        return tier

    # -----------------------------------------------------------------------

    def get_inputs(self, input_files: list) -> sppasTier:
        """Return the tier with Momel anchors.

        :param input_files: (list of str) Names of the annotated files
        :raises: IOExtensionError: No tier, and a file is not supported
        :raises: NoTierInputError: No tier with anchors
        :raises: EmptyInputError: The tier has no annotation
        :raises: AnnDataTypeError: The tier is not a tier of points (sppasTier) Tier of type Point
        :return: (sppasTier) Tier of type Point

        """
        tier = None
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
                # A .hz file contains the pitch values, never the anchors
                continue

            if tier is None:
                tier = sppasFindTier.pitch_anchors(trs_input)
            if tier is None:
                # There's no tier name in a PitchTier file
                tier = sppasFindTier.pitch(trs_input)
            if tier is not None:
                break

        # Check input tier
        if tier is None:
            logging.error("Tier with Momel anchors not found.")
            if extension_error is not None:
                raise extension_error
            raise NoTierInputError
        if tier.is_empty() is True:
            raise EmptyInputError(name=tier.get_name())
        if tier.is_point() is False:
            logging.error("The tier with Momel anchors should be of type: Point.")
            raise AnnDataTypeError(tier.get_name(), 'PointTier')

        return tier

    # -----------------------------------------------------------------------
    # Apply the annotation on one given file
    # -----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        :param input_files: (list of str) Momel anchors
        :param output: (str|None) The output file name
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        # Get the tier to be annotated.
        tier_input = self.get_inputs(input_files)

        # Annotate the tier
        targets = sppasIntsint.tier_to_anchors(tier_input)
        tones = self.__intsint.annotate(targets)
        tier_intsint = sppasIntsint.tones_to_tier(tones, tier_input)

        # Create the transcription result
        trs_output = sppasTranscription(self.name)
        trs_output.set_meta('annotation_result_of', input_files[0])
        trs_output.append(tier_intsint)

        # Save in a file
        if output is not None:

            output_file = self.fix_out_file_ext(output)
            parser = sppasTrsRW(output_file)
            parser.write(trs_output)
            return [output_file]

        return trs_output

    # -----------------------------------------------------------------------

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename.

        :return: (str)

        """
        return self._options.get("outputpattern", "-intsint")

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_extensions() -> list:
        """Extensions that the annotation expects for its input filename.

        INTSINT requires momel anchors which can either be stored in
        a TextGrid file or in a PitchTier file. They can't be in a .hz file:
        it contains the pitch values.

        :return: (list of list of str)

        """
        extensions = sppasFiles.get_informat_extensions("ANNOT")
        return [[ext for ext in extensions if ext != ".hz"]]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_filetypes() -> list:
        """Types of file the annotation expects for its inputs, one list per input.

        The types are those of sppasFiles, and the inputs are in the order of
        get_input_extensions().

        :return: (list of list of str)

        """
        return [["ANNOT"]]
