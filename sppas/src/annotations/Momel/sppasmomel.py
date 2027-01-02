# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.Momel.sppasmomel.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  SPPAS integration of the Momel automatic annotation.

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

from sppas.src.anndata.aio.praat import sppasPitchTier
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag

from sppas.src.structs import sppasOption

from sppas.core.config import annots
from sppas.core.coreutils import info
from sppas.core.coreutils import IOExtensionError

from ..autils import sppasFiles
from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..searchtier import sppasFindTier
from ..annotationsexc import AnnotationOptionError
from ..annotationsexc import EmptyInputError
from ..annotationsexc import EmptyOutputError
from ..annotationsexc import NoTierInputError

from .momel import Momel

# ---------------------------------------------------------------------------


class sppasMomel(sppasBaseAnnotation):
    """SPPAS integration of Momel.

    """

    # Duration of a frame, in seconds: there's one pitch value for each frame.
    __FRAME_DURATION = 0.01

    # Minimum number of consecutive frames without pitch between two IPUs.
    __PAUSE_NFRAMES = 25

    # -----------------------------------------------------------------------

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasMomel instance.

        Log is used for a better communication of the annotation process and its
        results. If None, logs are redirected to the default logging system.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        super(sppasMomel, self).__init__("momel.json", log)
        self.__momel = Momel()

    # -----------------------------------------------------------------------
    # Methods to fix options
    # -----------------------------------------------------------------------

    def fix_options(self, options: list | dict) -> None:
        """Fix all options.

        Available options are:

            - win1
            - lo
            - hi
            - maxerr
            - win2
            - mind
            - minr
            - elim_glitch

        :param options: (list of sppasOption | dict) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            if isinstance(opt, sppasOption):
                key = opt.get_key()
                value = opt.get_value()
            else:
                key = opt
                value = options[key]

            if "win1" == key:
                self.set_option_win1(value)

            elif "lo" == key:
                self.set_option_lo(value)

            elif "hi" == key:
                self.set_option_hi(value)

            elif "maxerr" == key:
                self.set_option_maxerr(value)

            elif "win2" == key:
                self.set_option_win2(value)

            elif "mind" == key:
                self.set_option_mind(value)

            elif "minr" == key:
                self.set_option_minr(value)

            elif "elim_glitch" == key:
                self.set_option_elim_glitch(value)

            elif "pattern" in key:
                self._options[key] = value

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------

    def set_option_win1(self, value: int) -> None:
        """Set the window length to search for the target points.

        :param value: (int) Number of pitch values

        """
        self._options['win1'] = value

    # -----------------------------------------------------------------------

    def set_option_lo(self, value: int) -> None:
        """Set the f0 threshold.

        :param value: (int) Frequency, in Hz

        """
        self._options['lo'] = value

    # -----------------------------------------------------------------------

    def set_option_hi(self, value: int) -> None:
        """Set the f0 ceiling.

        :param value: (int) Frequency, in Hz

        """
        self._options['hi'] = value

    # -----------------------------------------------------------------------

    def set_option_maxerr(self, value: float) -> None:
        """Set the maximum error.

        :param value: (float)

        """
        self._options['maxerr'] = value

    # -----------------------------------------------------------------------

    def set_option_win2(self, value: int) -> None:
        """Set the window length to reduce the target points.

        :param value: (int) Number of pitch values

        """
        self._options['win2'] = value

    # -----------------------------------------------------------------------

    def set_option_mind(self, value: int) -> None:
        """Set the minimal distance between two anchors.

        :param value: (int) Number of pitch values

        """
        self._options['mind'] = value

    # -----------------------------------------------------------------------

    def set_option_minr(self, value: float) -> None:
        """Set the minimal frequency ratio between two anchors.

        :param value: (float)

        """
        self._options['minr'] = value

    # -----------------------------------------------------------------------

    def set_option_elim_glitch(self, value: bool) -> None:
        """Enable or disable the elimination of the glitches.

        :param value: (bool)

        """
        self._options['elim_glitch'] = value

    # -----------------------------------------------------------------------
    # Annotate
    # -----------------------------------------------------------------------

    @staticmethod
    def fix_pitch(input_filename: str) -> list:
        """Load pitch values from a file.

        It is supposed that the given file contains a tier with name "Pitch"
        with a pitch value every 10ms, or a tier with name "PitchTier".

        :param input_filename: (str) Name of the file with the pitch values
        :raises: NoTierInputError: No tier with pitch values
        :raises: EmptyInputError: No pitch value in the tier
        :return: (list of float) One pitch value each 10 ms

        """
        parser = sppasTrsRW(input_filename)
        trs = parser.read()
        pitch_tier = sppasFindTier.pitch(trs)
        if pitch_tier is None:
            raise NoTierInputError

        if isinstance(trs, sppasPitchTier) is True:
            # Pitch values were estimated by Praat.
            pitch_list = trs.to_pitch()
            sppasMomel.__remove_pauses(pitch_tier, pitch_list)
        else:
            pitch_list = [round(a.get_best_tag().get_typed_content(), 6)
                          for a in pitch_tier]

        if len(pitch_list) == 0:
            raise EmptyInputError(name="Pitch")

        return pitch_list

    # -----------------------------------------------------------------------

    @staticmethod
    def __remove_pauses(pitch_tier: sppasTier, pitch_list: list) -> None:
        """Set the pitch values of the pauses of a PitchTier to 0.

        There's no point in the pauses of a PitchTier, but the values between
        two points are interpolated when it is converted into pitch values.

        :param pitch_tier: (sppasTier) Points of the PitchTier
        :param pitch_list: (list of float) Pitch values, modified in-place

        """
        frames = list()
        for ann in pitch_tier:
            time = ann.get_lowest_localization().get_midpoint()
            frames.append(int(round(time / sppasMomel.__FRAME_DURATION, 6)))

        for i in range(1, len(frames)):
            nb_empty = frames[i] - frames[i-1] - 1
            if nb_empty >= sppasMomel.__PAUSE_NFRAMES:
                pitch_list[frames[i-1]+1:frames[i]] = [0.] * nb_empty

    # -----------------------------------------------------------------------

    def estimate_momel(self, ipu_pitch: list, current_time: float) -> list:
        """Estimate momel on an IPU.

        :param ipu_pitch: (list of float) Pitch values of an IPU.
        :param current_time: (float) Time value of the last pitch value
        :return: (list of Anchor) An empty list if the anchors can't be estimated

        """
        self.__momel.set_option_win1(self._options['win1'])
        self.__momel.set_option_lo(self._options['lo'])
        self.__momel.set_option_hi(self._options['hi'])
        self.__momel.set_option_maxerr(self._options['maxerr'])
        self.__momel.set_option_win2(self._options['win2'])
        self.__momel.set_option_mind(self._options['mind'])
        self.__momel.set_option_minr(self._options['minr'])
        self.__momel.set_option_elim_glitch(self._options['elim_glitch'])

        # Estimates the real start time of the IPU
        ipu_start_time = current_time - (len(ipu_pitch)) + 1

        # Search for anchors
        try:
            anchors = self.__momel.annotate(ipu_pitch)
        except Exception as e:
            self.logfile.print_message(
                    info(1322, "annotations").format(ipu_start_time * 0.01, current_time * 0.01, str(e)),
                    indent=2, status=annots.warning)
            anchors = list()
            pass

        # Adjust time values in the anchors
        for i in range(len(anchors)):
            anchors[i].x += ipu_start_time

        return anchors

    # -----------------------------------------------------------------------

    @staticmethod
    def anchors_to_tier(anchors: list) -> sppasTier:
        """Transform anchors to a sppasTier.

        Anchors are stored in frames. It is converted to seconds (a frame is
        during 10ms). The time of a frame is its middle, like in the files
        with pitch values.

        :param anchors: (list of Anchor)
        :return: (sppasTier) Tier of type Point

        """
        tier = sppasTier('Momel')
        for anchor in anchors:
            tier.create_annotation(
                sppasLocation(sppasPoint((anchor.x + 0.5) * sppasMomel.__FRAME_DURATION, 0.005)),
                sppasLabel(sppasTag(anchor.y, "float"))
            )

        return tier

    # -----------------------------------------------------------------------

    def convert(self, pitch: list) -> sppasTier:
        """Search for momel anchors.

        :param pitch: (list of float) pitch values samples at 10ms
        :return: (sppasTier) Tier of type Point

        """
        # Selected values (anchor points) for this set of pitch values
        targets = list()

        # List of pitch values of one **estimated** Inter-Pausal-Unit (ipu)
        ipu_pitch = []
        # Number of consecutive null F0 values
        nbzero = 0
        # Current time value
        curtime = 0
        # For each f0 value of the wav file
        for p in pitch:
            if p == 0.:
                nbzero += 1
            else:
                nbzero = 0
            ipu_pitch.append(p)

            # If the number of 0. values exceed 250ms,
            # we consider this is a silence and we estimate Momel
            # on the recorded list of pitch values of the **estimated** IPU.
            if nbzero >= sppasMomel.__PAUSE_NFRAMES:
                if len(ipu_pitch) > 0 and (len(ipu_pitch) > nbzero):
                    ipu_anchors = self.estimate_momel(ipu_pitch, curtime)
                    # add this targets to the targets list
                    targets.extend(ipu_anchors)
                    ipu_pitch = list()

            curtime += 1

        # last ipu -- if the pitch values are not ending by a pause
        if len(ipu_pitch) > nbzero:
            ipu_anchors = self.estimate_momel(ipu_pitch, curtime - 1)
            targets.extend(ipu_anchors)

        return sppasMomel.anchors_to_tier(targets)

    # -----------------------------------------------------------------------
    # Apply the annotation on one given file
    # -----------------------------------------------------------------------

    def get_inputs(self, input_files: list) -> list:
        """Return the pitch values, one every 10 ms.

        The files of a workspace are searched with get_input_extensions(),
        but the pitch values can also be in another file, like an .xra one.

        :param input_files: (list of str) Names of the annotated files
        :raises: IOExtensionError: No pitch values, and a file is not supported
        :raises: NoTierInputError: No tier with pitch values
        :raises: EmptyInputError: No pitch value in the tier
        :return: (list of float) Pitch values, in Hz

        """
        extension_error = None
        for filename in input_files:
            try:
                return self.fix_pitch(filename)
            except IOExtensionError as e:
                logging.info("Not an annotated file: {:s}.".format(filename))
                if extension_error is None:
                    extension_error = e
            except NoTierInputError:
                logging.info("No pitch values in file {:s}.".format(filename))

        logging.error("A file with pitch values was not found.")
        if extension_error is not None:
            raise extension_error
        raise NoTierInputError

    # -----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        :param input_files: (list of str) Pitch values
        :param output: (str|None) The output file name
        :raises: EmptyOutputError: No anchor, no file is created
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        # Get pitch values from the input
        pitch = self.get_inputs(input_files)

        # Search for anchors
        anchors_tier = self.convert(pitch)
        self.logfile.print_message(info(1320, "annotations").format(len(anchors_tier)),
                                   indent=2, status=annots.info)

        # Fix result
        trs_output = sppasTranscription(self.name)
        trs_output.append(anchors_tier)
        trs_output.set_meta('annotation_result_of', input_files[0])

        if output is not None:
            if len(anchors_tier) > 0:
                output_file = self.fix_out_file_ext(output)
                parser = sppasTrsRW(output_file)
                parser.write(trs_output)
                return [output_file]
            else:
                raise EmptyOutputError

        return trs_output

    # -----------------------------------------------------------------------

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename.

        :return: (str)

        """
        return self._options.get("outputpattern", "-momel")

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_extensions() -> list:
        """Extensions that the annotation expects for its input filename.

        There's no pitch value in an .IntensityTier file.

        :return: (list of list of str)

        """
        extensions = sppasFiles.get_informat_extensions("ANNOT_MEASURE")
        return [[ext for ext in extensions if ext != ".IntensityTier"]]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_filetypes() -> list:
        """Types of file the annotation expects for its inputs, one list per input.

        The types are those of sppasFiles, and the inputs are in the order of
        get_input_extensions().

        :return: (list of list of str)

        """
        return [["ANNOT_MEASURE"]]
