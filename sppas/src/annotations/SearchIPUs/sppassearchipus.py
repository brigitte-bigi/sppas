# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.SearchIPUs.sppassearchipus.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: SPPAS integration of Search for IPUs automatic search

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
import audioopy.aio
from audioopy.ipus import SearchForIPUs
from audioopy.channel import Channel

from sppas.core.config import symbols
from sppas.core.config import annots
from sppas.core.coreutils import info
from sppas.core.coreutils import sppasTrash
from sppas.core.coreutils import u
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasMedia
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTrsRW

from ..autils import sppasFiles
from ..annotationsexc import AnnotationOptionError
from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport

# ---------------------------------------------------------------------------

SIL_ORTHO = list(
    symbols.ortho.keys()
    )[list(symbols.ortho.values()).index("silence")]

# ---------------------------------------------------------------------------


def _info(msg_id: int) -> str:
    """Return the message of the annotations with the given number.

    :param msg_id: (int) Number of the message
    :return: (str) The translated message

    """
    return u(info(msg_id, "annotations"))

# ---------------------------------------------------------------------------


class sppasSearchIPUs(sppasBaseAnnotation):
    """SPPAS integration of the IPUs detection.

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasSearchIPUs instance.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        super(sppasSearchIPUs, self).__init__("searchipus.json", log)

    # -----------------------------------------------------------------------
    # Methods to fix options
    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        Available options are:

            - threshold: volume threshold to decide a window is silence or not
            - win_length: length of window to estimate the volume values
            - min_sil: minimum duration of a silence
            - min_ipu: minimum duration of an ipu
            - shift_start: start boundary shift value.
            - shift_end: end boundary shift value.

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()
            if "threshold" == key:
                self.set_threshold(opt.get_value())

            elif "win_length" == key:
                self.set_win_length(opt.get_value())

            elif "min_sil" == key:
                self.set_min_sil(opt.get_value())

            elif "min_ipu" == key:
                self.set_min_ipu(opt.get_value())

            elif "shift_start" == key:
                self.set_shift_start(opt.get_value())

            elif "shift_end" == key:
                self.set_shift_end(opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------

    def get_threshold(self) -> int:
        """Return the threshold volume, or 0 if it has to be estimated.

        :return: (int)

        """
        return self._options['threshold']

    def get_win_length(self) -> float:
        """Return the length of the window to estimate the volume values.

        :return: (float) Duration in seconds

        """
        return self._options['win_length']

    def get_min_sil(self) -> float:
        """Return the minimum duration of a silence.

        :return: (float) Duration in seconds

        """
        return self._options['min_sil']

    def get_min_ipu(self) -> float:
        """Return the minimum duration of an IPU.

        :return: (float) Duration in seconds

        """
        return self._options['min_ipu']

    def get_shift_start(self) -> float:
        """Return the start boundary shift value.

        :return: (float) Duration in seconds

        """
        return self._options['shift_start']

    def get_shift_end(self) -> float:
        """Return the end boundary shift value.

        :return: (float) Duration in seconds

        """
        return self._options['shift_end']

    # -----------------------------------------------------------------------

    def set_threshold(self, value: int) -> None:
        """Fix the threshold volume.

        :param value: (int) RMS value used as volume threshold, or 0 to estimate it

        """
        self._options['threshold'] = value

    # -----------------------------------------------------------------------

    def set_win_length(self, value: float) -> None:
        """Set a new length of window to estimate the volume values.

        TAKE CARE:
        it cancels any previous estimation of volume and silence search.

        :param value: (float) generally between 0.01 and 0.04 seconds.

        """
        self._options['win_length'] = value

    # -----------------------------------------------------------------------

    def set_min_sil(self, value: float) -> None:
        """Fix the default minimum duration of a silence.

        :param value: (float) Duration in seconds.

        """
        self._options['min_sil'] = value

    # -----------------------------------------------------------------------

    def set_min_ipu(self, value: float) -> None:
        """Fix the default minimum duration of an IPU.

        :param value: (float) Duration in seconds.

        """
        self._options['min_ipu'] = value

    # -----------------------------------------------------------------------

    def set_shift_start(self, value: float) -> None:
        """Fix the start boundary shift value.

        :param value: (float) Duration in seconds.

        """
        self._options['shift_start'] = value

    # -----------------------------------------------------------------------

    def set_shift_end(self, value: float) -> None:
        """Fix the end boundary shift value.

        :param value: (float) Duration in seconds.

        """
        self._options['shift_end'] = value

    # -----------------------------------------------------------------------
    # Annotate
    # -----------------------------------------------------------------------

    @staticmethod
    def tracks_to_tier(tracks: list, end_time: float, vagueness: float) -> sppasTier:
        """Create a sppasTier object from tracks.

        :param tracks: (list of tuple) with (from, to) values in seconds
        :param end_time: (float) End-time of the tier
        :param vagueness: (float) vagueness used for silence search
        :raises: IOError: There are no tracks
        :return: (sppasTier) The silences and the numbered IPUs

        """
        if len(tracks) == 0:
            raise IOError('No IPUs to write.\n')

        tier = sppasTier("IPUs")
        tier.set_meta('number_of_ipus', str(len(tracks)))
        i = 0
        to_prec = 0.

        for (from_time, to_time) in tracks:

            if from_time == 0. or to_time == end_time:
                radius = 0.
            else:
                radius = vagueness / 2.

            # From the previous track to the current track: silence
            if to_prec < from_time:
                tier.create_annotation(
                    sppasLocation(
                        sppasInterval(sppasPoint(to_prec, radius),
                                      sppasPoint(from_time, radius))),
                    sppasLabel(
                        sppasTag(SIL_ORTHO))
                )

            # New track with speech
            tier.create_annotation(
                sppasLocation(
                    sppasInterval(sppasPoint(from_time, radius),
                                  sppasPoint(to_time, radius))),
                sppasLabel(
                    sppasTag("ipu_%d" % (i+1)))
            )

            # Go to the next
            i += 1
            to_prec = to_time

        # The end is a silence? Fill...
        begin = sppasPoint(to_prec, vagueness / 2.)
        if begin < end_time:
            tier.create_annotation(
                sppasLocation(
                    sppasInterval(begin, sppasPoint(end_time))),
                sppasLabel(
                    sppasTag(SIL_ORTHO))
            )

        return tier

    # -----------------------------------------------------------------------

    def _set_meta(self, searcher: SearchForIPUs, tier: sppasTier) -> None:
        """Set meta values to the tier, and print them in the logs.

        :param searcher: (SearchForIPUs) The object which found the IPUs
        :param tier: (sppasTier) The tier with the IPUs

        """
        tier.set_meta('required_threshold_volume', str(searcher.get_vol_threshold()))
        tier.set_meta('estimated_threshold_volume', str(searcher.get_effective_threshold()))
        tier.set_meta('minimum_silence_duration', str(searcher.get_min_sil_dur()))
        tier.set_meta('minimum_ipus_duration', str(searcher.get_min_ipu_dur()))
        tier.set_meta('shift_ipus_start', str(searcher.get_shift_start()))
        tier.set_meta('shift_ipus_end', str(searcher.get_shift_end()))

        meta = ("rms_min", "rms_max", "rms_mean", "rms_median", "rms_coefvar")
        for key, value in zip(meta, searcher.get_rms_stats()):
            tier.set_meta(str(key), str(value))

        self.logfile.print_message("Information: ", indent=1)
        if searcher.get_vol_threshold() == 0:
            self.logfile.print_message(
                "Automatically estimated threshold volume value: {:d}"\
                "".format(searcher.get_effective_threshold()),
                indent=2)
        self.logfile.print_message(
            "Number of IPUs found: {:s}".format(tier.get_meta("number_of_ipus")),
            indent=2)

    # -----------------------------------------------------------------------
    # Apply the annotation on one or several given files
    # -----------------------------------------------------------------------

    def convert(self, channel: Channel) -> sppasTier:
        """Search for IPUs in the given channel.

        :param channel: (Channel) Input channel
        :raises: IOError: No IPU was found
        :return: (sppasTier) The silences and the numbered IPUs

        """
        # Create the searcher instance
        searcher = SearchForIPUs(channel=channel)

        # Fix options
        searcher.set_vol_threshold(self._options['threshold'])
        searcher.set_win_length(self._options['win_length'])
        searcher.set_min_sil(self._options['min_sil'])
        searcher.set_min_ipu(self._options['min_ipu'])
        searcher.set_shift_start(self._options['shift_start'])
        searcher.set_shift_end(self._options['shift_end'])

        # Process the data.
        tracks = searcher.get_tracks(time_domain=True)
        tier = self.tracks_to_tier(tracks, channel.get_duration(), searcher.get_vagueness())
        self._set_meta(searcher, tier)

        return tier

    # -----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        :param input_files: (list of str) Name of the audio file
        :param output: (str|None) The output file name
        :raises: IOError: No IPU was found, or several channels
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        # Get audio and the channel we'll work on
        audio_speech = audioopy.aio.open(input_files[0])
        framerate = audio_speech.get_framerate()
        n = audio_speech.get_nchannels()
        if n != 1:
            raise IOError("An audio file with only one channel is expected. "
                          "Got {:d} channels.".format(n))

        # Extract the channel
        idx = audio_speech.extract_channel(0)
        channel = audio_speech.get_channel(idx)
        tier = self.convert(channel)

        # Create the transcription to put the result
        trs_output = sppasTranscription(self.name)
        trs_output.set_meta("media_sample_rate", str(framerate))
        trs_output.set_meta('annotation_result_of', input_files[0])
        trs_output.append(tier)

        extm = os.path.splitext(input_files[0])[1].lower()[1:]
        media = sppasMedia(os.path.abspath(input_files[0]), mime_type="audio/"+extm)
        tier.set_media(media)

        # Save in a file
        if output is not None:
            output_file = self.fix_out_file_ext(output)
            # An existing file is not deleted: it is put into the trash.
            sppasTrash().put_file_into(output_file)
            parser = sppasTrsRW(output_file)
            parser.write(trs_output)
            return [output_file]

        return trs_output

    # -----------------------------------------------------------------------

    def run_for_batch_processing(self, input_files: list) -> list:
        """Perform the annotation on a file.

        This method is called by 'batch_processing'. It fixes the name of the
        output file. If the output file is already existing, the annotation
        is cancelled (the file won't be overridden), except if this file can't
        be read. If not, it calls the run method.

        :param input_files: (list of str) the inputs to perform a run
        :return: (list of str) Names of the created files

        """
        # Fix input/output file name
        root_pattern = self.get_out_name(input_files[0])

        # Is there already an existing output file (in any format)!
        ext = []
        for e in sppasTrsRW.annot_extensions():
            if e != "txt":
                ext.append("." + e)
        exist_out_names = [sppasBaseAnnotation._get_filename(root_pattern, [e]) for e in ext]
        exist_out_names = [name for name in exist_out_names if name is not None]

        unreadable = list()
        if len(exist_out_names) > 0:
            out_name = self.fix_out_file_ext(root_pattern)

            # The output file is the first one to be read: if it is readable, it is never replaced.
            same_names = [name for name in exist_out_names if name.lower() == out_name.lower()]
            other_names = [name for name in exist_out_names if name.lower() != out_name.lower()]

            for exist_out_name in same_names + other_names:
                try:
                    parser = sppasTrsRW(exist_out_name)
                    t = parser.read()
                    if exist_out_name.lower() == out_name.lower():
                        return list()

                    # it's existing... but not in the expected format: convert!
                    # An unreadable output file is put into the trash.
                    sppasTrash().put_file_into(out_name)
                    parser.set_filename(out_name)
                    parser.write(t)
                    self.logfile.print_message(_info(1302).format(out_name), indent=2, status=annots.warning)
                    return [out_name]
                except Exception:
                    # Another existing file can be readable.
                    unreadable.append(exist_out_name)

        # None of the existing files can be used: the annotation is performed.
        for name in unreadable:
            self.logfile.print_message(_info(1314).format(name), indent=2, status=annots.warning)

        try:
            # Execute annotation
            new_files = self.run(input_files, root_pattern)
        except Exception as e:
            new_files = list()
            self.logfile.print_message("{:s}\n".format(str(e)), indent=2, status=-1)

        return new_files

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_extensions() -> list:
        """Return the extensions this annotation expects for its input filenames.

        :return: (list of list of str) One list of extensions per input

        """
        return [sppasFiles.get_informat_extensions("AUDIO")]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_filetypes() -> list:
        """Types of file the annotation expects for its inputs, one list per input.

        The types are those of sppasFiles, and the inputs are in the order of
        get_input_extensions().

        :return: (list of list of str)

        """
        return [["AUDIO"]]
