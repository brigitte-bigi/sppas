# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.Align.sppasalign.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  SPPAS integration of Alignment automatic annotation.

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
import shutil
import os
import logging
import traceback
import audioopy.aio

from sppas.core.config import paths
from sppas.core.config import annots
from sppas.core.coreutils import info
from sppas.core.coreutils import NoDirectoryError
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasMedia
from sppas.src.resources.mapping import sppasMapping
from sppas.src.utils.fileutils import sppasFileUtils

from ..annotationsexc import AudioChannelError
from ..baseannot import sppasBaseAnnotation
from ..report import sppasAnnReport
from ..searchtier import sppasFindTier
from ..annotationsexc import AnnotationOptionError
from ..annotationsexc import EmptyDirectoryError
from ..annotationsexc import NoTierInputError
from ..autils import sppasFiles

from .modelmixer import sppasModelMixer
from .tracksio import TracksReaderWriter
from .tracksgmt import TrackSegmenter

# ---------------------------------------------------------------------------

MSG_MODEL_L1_FAILED = (info(1210, "annotations"))
MSG_ALIGN_TRACK = (info(1220, "annotations"))
MSG_ALIGN_FAILED = (info(1230, "annotations"))
MSG_BASIC = (info(1240, "annotations"))
MSG_ACTION_SPLIT_INTERVALS = (info(1250, "annotations"))
MSG_ACTION_ALIGN_INTERVALS = (info(1252, "annotations"))
MSG_ACTION_MERGE_INTERVALS = (info(1254, "annotations"))
MSG_ACTION_EXTRA_TIER = (info(1256, "annotations"))
MSG_TOKENS_DISABLED = (info(1260, "annotations"))
MSG_NO_TOKENS_ALIGN = (info(1262, "annotations"))
MSG_EXTRA_TIER = (info(1270, "annotations"))
MSG_WORKDIR = (info(1280, "annotations"))

# ---------------------------------------------------------------------------


class sppasAlign(sppasBaseAnnotation):
    """SPPAS integration of the Alignment automatic annotation.

    This class can produce 1 up to 3 tiers with names:

        - PhonAlign
        - TokensAlign (if tokens are given in the input)
        - PronTokAlign

    :example:
    >>> a = sppasAlign()
    >>> a.set_aligner('julius')
    >>> a.load_resources(model_dirname)
    >>> a.run([audio, phones, tokens], output)

    """

    def __init__(self, log: sppasAnnReport | None = None) -> None:
        """Create a new sppasAlign instance.

        Log is used for a better communication of the annotation process and
        its results.
        If None, logs are redirected to the default logging system.

        :param log: (sppasAnnReport) Human-readable logs.

        """
        sppasBaseAnnotation.__init__(self, "alignment.json", log)
        self.mapping = sppasMapping()
        self._segmenter = TrackSegmenter(model=None, aligner_name="basic")
        self._tracksrw = TracksReaderWriter(sppasMapping())
        self.__lang = "und"

    # -----------------------------------------------------------------------

    def load_resources(self, model: str, model_L1: str | None = None, lang: str = "und", **kwargs) -> None:
        """Fix the acoustic model directory.

        If the model of the mother language of the speaker is given, both models
        are mixed.

        :param model: (str) Directory of the acoustic model of the language of the text
        :param model_L1: (str|None) Directory of the acoustic model of the mother language of the speaker
        :param lang: (str) Language code

        """
        self.__lang = lang
        if model_L1 is not None:
            try:
                model_mixer = sppasModelMixer()
                model_mixer.read(model, model_L1)
                output_dir = os.path.join(paths.resources,
                                          "models", "models-mix")
                model_mixer.mix(output_dir, gamma=0.6)
                model = output_dir
            except Exception as e:
                self.logfile.print_message(
                    MSG_MODEL_L1_FAILED.format(str(e)), indent=2,
                    status=annots.warning)

        # Map phoneme names from model-specific to SAMPA and vice-versa
        mapping_filename = os.path.join(model, "monophones.repl")
        if os.path.isfile(mapping_filename):
            try:
                mapping = sppasMapping(mapping_filename)
            except:
                mapping = sppasMapping()
                logging.warning('No mapping file was found in model {:s}'
                                ''.format(model))
        else:
            mapping = sppasMapping()

        # Managers of the automatic alignment task
        self._tracksrw = TracksReaderWriter(mapping)
        self._segmenter.set_model(model)

    # -----------------------------------------------------------------------
    # Methods to fix options
    # -----------------------------------------------------------------------

    def fix_options(self, options: list) -> None:
        """Fix all options.

        Available options are:

            - clean
            - basic
            - aligner

        :param options: (list of sppasOption) Options with their value
        :raises: AnnotationOptionError: A key is not an option of this annotation

        """
        for opt in options:

            key = opt.get_key()

            if "clean" == key:
                self.set_clean(opt.get_value())

            elif "basic" == key:
                self.set_basic(opt.get_value())

            elif "aligner" == key:
                self.set_aligner(opt.get_value())

            elif "pattern" in key:
                self._options[key] = opt.get_value()

            else:
                raise AnnotationOptionError(key)

    # -----------------------------------------------------------------------

    def set_clean(self, clean: bool) -> None:
        """Fix the clean option.

        :param clean: (bool) If clean is set to True then temporary files
        will be removed.

        """
        self._options['clean'] = clean

    # -----------------------------------------------------------------------

    def set_aligner(self, aligner_name: str) -> None:
        """Fix the name of the aligner.

        :param aligner_name: (str) Case-insensitive name of the aligner.

        """
        self._options['aligner'] = aligner_name

    # -----------------------------------------------------------------------

    def set_basic(self, basic: bool) -> None:
        """Fix the basic option.

        :param basic: (bool) If basic is set to True, a basic segmentation
        will be performed if the main aligner fails.

        """
        self._options['basic'] = basic

    # -----------------------------------------------------------------------
    # Automatic Speech Segmentation
    # -----------------------------------------------------------------------

    def _segment_track_with_basic(self, audio: str, phn: str, token: str, align: str) -> None:
        """Segmentation of a track with the basic alignment system.

        :param audio: (str) Name of the audio file of the track
        :param phn: (str) Name of the file with the phonetization
        :param token: (str) Name of the file with the tokenization
        :param align: (str) Name of the file to save the result, without extension

        """
        self.logfile.print_message(MSG_BASIC, indent=2)
        aligner_id = self._segmenter.get_aligner_name()
        self._segmenter.set_aligner('basic')
        msg = self._segmenter.segment(audio, phn, token, align)
        if len(msg) > 0:
            self.logfile.print_message(msg, indent=2, status=annots.info)
        self._segmenter.set_aligner(aligner_id)

    # -----------------------------------------------------------------------

    def _segment_tracks(self, workdir: str, has_durations: bool = True) -> None:
        """Call the Aligner to align each unit of a directory.

        :param workdir: (str) directory to get units and put alignments.
        :param has_durations: (bool) The durations of the units are known.
        :raises: EmptyDirectoryError: No unit in the directory

        """
        # Search for the number of tracks
        nb_tracks = len(self._tracksrw.get_units(workdir))
        if nb_tracks == 0:
            raise EmptyDirectoryError(workdir)

        # Store the duration of each track --
        durations = list()
        if has_durations is True:
            with open(os.path.join(workdir, "tracks.list"), "r") as fp:
                for line in fp:
                    v1, v2 = line.split(" ")
                    durations.append(float(v2) - float(v1))

        # Align each track
        track_number = 0
        while track_number < nb_tracks:

            # Fix track number (starts from 1)
            track_number += 1
            logging.info(MSG_ALIGN_TRACK.format(number=track_number))

            # Fix the expected filenames for this track
            (audio, phn, token, align) = self._tracksrw.get_filenames(workdir, track_number)

            # Perform speech segmentation
            try:
                if os.path.exists(audio) is False:
                    if track_number <= len(durations):
                        msg = self._segmenter.segment(durations[track_number-1], phn, token, align)
                    else:
                        msg = self._segmenter.segment(None, phn, token, align)
                else:
                    msg = self._segmenter.segment(audio, phn, token, align)
                if len(msg) > 0:
                    self.logfile.print_message(MSG_ALIGN_TRACK.format(number=track_number), indent=1)
                    self.logfile.print_message(msg, indent=2, status=annots.warning)

            except Exception as e:
                self.logfile.print_message(MSG_ALIGN_TRACK.format(number=track_number), indent=1)
                # Something went wrong and the aligner failed
                self.logfile.print_message(
                    MSG_ALIGN_FAILED.format(name=self._segmenter.get_aligner_name()),
                    indent=2,
                    status=annots.error)
                self.logfile.print_message(str(e), indent=3, status=annots.error)
                logging.error(traceback.format_exc())

                # Execute BasicAlign
                if self._options['basic'] is True:
                    self.logfile.print_message(
                        "Segment is rescued by assigning the same duration to each phoneme.",
                        indent=2, status=annots.error)
                    self._segment_track_with_basic(audio, phn, token, align)
                # or Create an empty alignment,
                # to get an empty interval in the final result
                else:
                    self._segmenter.segment(audio, None, None, align)

    # -----------------------------------------------------------------------

    def convert(self, phon_tier: sppasTier, tok_tier: sppasTier | None, tok_faked_tier: sppasTier | None,
                input_audio: str | None, workdir: str) -> tuple:
        """Perform speech segmentation of data.

        :param phon_tier: (sppasTier) phonetization.
        :param tok_tier: (sppasTier|None) tokenization.
        :param tok_faked_tier: (sppasTier|None) rescue tokenization.
        :param input_audio: (str|None) Audio file name.
        :param workdir: (str) The working directory
        :raises: NoDirectoryError: The working directory does not exist
        :return: (sppasTier, sppasTier, sppasTier) Phonemes, tokens and pronunciations

        """
        # Without audio, only the basic aligner can be used. The option is not
        # changed, because it's also the one of the next files to be aligned.
        if input_audio is None:
            self._segmenter.set_aligner("basic")
        else:
            self._segmenter.set_aligner(self._options['aligner'])
            self._options['aligner'] = self._segmenter.get_aligner_name()

        # Verify if the directory exists
        if os.path.exists(workdir) is False:
            raise NoDirectoryError(workdir)

        # Split input into tracks
        self.logfile.print_message(MSG_ACTION_SPLIT_INTERVALS, indent=1)
        if os.path.exists(workdir) is False:
            os.mkdir(workdir)
        if phon_tier.is_point() is True:
            self._tracksrw.set_radius(0.)
        else:
            self._tracksrw.set_radius(0.005)
        errmsg = self._tracksrw.split_into_tracks(input_audio, phon_tier, tok_tier, tok_faked_tier, workdir)
        if len(errmsg) > 0:
            self.logfile.print_message(errmsg, indent=2, status=annots.warning)

        # Align each track. The duration of a point is unknown: it's the one
        # of its phonemes.
        has_durations = phon_tier.is_point() is False
        self._segment_tracks(workdir, has_durations)
        if has_durations is False:
            self._tracksrw.update_units(workdir)

        # Merge track alignment results
        self.logfile.print_message(MSG_ACTION_MERGE_INTERVALS, indent=1)
        tier_phn, tier_tok, tier_pron = self._tracksrw.read_aligned_tracks(workdir)
        self.__add_meta_in_tier(tier_phn)
        self.__add_meta_in_tier(tier_tok)
        self.__add_meta_in_tier(tier_pron)

        return tier_phn, tier_tok, tier_pron

    # -----------------------------------------------------------------------

    @staticmethod
    def fix_workingdir(inputaudio: str | None = None) -> str:
        """Fix the working directory to store temporarily the data.

        :param inputaudio: (str|None) Audio file name, copied into the directory
        :return: (str) Name of the directory

        """
        sf = sppasFileUtils()
        workdir = sf.set_random()
        while os.path.exists(workdir) is True:
            workdir = sf.set_random()
        os.mkdir(workdir)

        if inputaudio is not None:

            audio_file = os.path.basename(inputaudio)
            sf = sppasFileUtils(audio_file)
            formatted_audio_file = sf.format()
            shutil.copy(inputaudio, os.path.join(workdir, formatted_audio_file))

        return workdir

    # -----------------------------------------------------------------------

    def get_inputs(self, input_files: list) -> tuple:
        """Return the audio file name and the tiers.

        :param input_files: (list of str) Names of the audio file and the annotated files
        :raises: NoTierInputError: No tier with a phonetization
        :return: (tuple) Audio file name, or None, and the tiers with the phonetization,
            the standard tokens and the faked ones. The tiers of the tokens can be None.

        """
        # Get the tier and the channel
        ext = self.get_input_extensions()
        audio_ext = [e.lower() for e in ext[0]]
        annot_ext = [e.lower() for e in ext[1]]
        tier_phon = None
        tier_tok_faked = None
        tier_tok_std = None
        audio_filename = None
        for filename in input_files:
            if filename is None:
                continue
            fn, fe = os.path.splitext(filename)
            if audio_filename is None and fe.lower() in audio_ext:
                audio_filename = filename
            if fe.lower() in annot_ext:
                parser = sppasTrsRW(filename)
                trs_input = parser.read()
                if tier_phon is None:
                    # a raw transcription is expected. "raw" must be in the name.
                    tier_phon = sppasFindTier.phonetization(trs_input)
                if tier_tok_std is None:
                    tier_tok_std = sppasFindTier.tokenization(trs_input, "std")
                if tier_tok_faked is None:
                    tier_tok_faked = sppasFindTier.tokenization(trs_input)

        if tier_tok_std is None and tier_tok_faked is None:
            self.logfile.print_message(MSG_TOKENS_DISABLED, indent=2, status=annots.warning)

        if tier_phon is None:
            logging.error("A tier with a phonetization is required but was not found")
            raise NoTierInputError

        return audio_filename, tier_phon, tier_tok_std, tier_tok_faked

    # -----------------------------------------------------------------------

    def run(self, input_files: list, output: str | None = None) -> sppasTranscription | list:
        """Run the automatic annotation process on an input.

        :param input_files: (list of str) Phonemes, and optionally tokens, audio
        :param output: (str|None) The output file name
        :return: (sppasTranscription or list of str) The result, or the name of the created file

        """
        # Get the phonemes tier to be time-aligned
        audio_filename, phon_tier, tok_tier, tok_faked_tier = self.get_inputs(input_files)

        framerate = None
        if audio_filename is not None:
            audio_speech = audioopy.aio.open(audio_filename)
            n = audio_speech.get_nchannels()
            framerate = audio_speech.get_framerate()
            if n != 1:
                audio_speech.close()
                raise AudioChannelError(n)
            audio_speech.close()
        else:
            msg = ("Either the audio file or 'AudiooPy' library is unavailable. "
                   "The automatic aligner is set to 'basic' and no extra option is available.")
            logging.warning(msg)
            if self.logfile is not None:
                self.logfile.print_message(msg, indent=1, status=annots.warning)

        # Prepare data
        workdir = sppasAlign.fix_workingdir(audio_filename)
        if self._options['clean'] is False:
            self.logfile.print_message(
                MSG_WORKDIR.format(dirname=workdir), indent=3, status=None)

        # Set media
        media = None
        if audio_filename is not None:
            extm = os.path.splitext(audio_filename)[1].lower()[1:]
            media = sppasMedia(audio_filename, mime_type="audio/"+extm)
            logging.info("Alignment of {:s}".format(audio_filename))

        # Processing...
        try:
            tier_phn, tier_tok, tier_pron = self.convert(
                phon_tier,
                tok_tier,
                tok_faked_tier,
                audio_filename,
                workdir
            )
            if media is not None:
                tier_phn.set_media(media)
                tier_tok.set_media(media)
                tier_pron.set_media(media)

            trs_output = sppasTranscription(self.name)
            trs_output.set_meta('annotation_result_of', input_files[0])
            trs_output.set_meta('aligner_name', self._segmenter.get_aligner_name())
            trs_output.add_language_metadata(self.__lang)

            if framerate is not None:
                trs_output.set_meta("media_sample_rate", str(framerate))

            trs_output.append(tier_phn)
            if tier_tok is not None:
                tier_tok.set_media(media)
                trs_output.append(tier_tok)
                # try:
                #     trs_output.add_hierarchy_link("TimeAlignment", tier_phn, tier_tok)
                # except:
                #     logging.error('No hierarchy was created between phonemes and tokens')

            if tier_pron is not None:
                tier_pron.set_media(media)
                trs_output.append(tier_pron)
                # try:
                #     if tier_tok is not None:
                #         trs_output.add_hierarchy_link("TimeAssociation", tier_tok, tier_pron)
                #     else:
                #         trs_output.add_hierarchy_link("TimeAlignment", tier_phn, tier_pron)
                # except:
                #     logging.error('No hierarchy was created between'
                #                   'phonemes and tokens')

        except Exception as e:
            self.logfile.print_message(str(e))
            if self._options['clean'] is True:
                shutil.rmtree(workdir)
            raise

        # Save results
        error = None
        output_file = list()

        if output is not None:
            output_file = self.fix_out_file_ext(output)
            try:
                # Save in a file
                parser = sppasTrsRW(output_file)
                parser.write(trs_output)
            except Exception as e:
                error = e

        # Remove the working directory we created
        if self._options['clean'] is True:
            shutil.rmtree(workdir)

        if error is not None:
            raise error

        if output is not None:
            return [output_file]

        return trs_output

    # -----------------------------------------------------------------------

    def get_output_pattern(self) -> str:
        """Return the pattern this annotation uses in an output filename.

        :return: (str)

        """
        return self._options.get("outputpattern", "-palign")

    def get_input_patterns(self) -> list:
        """Return the patterns this annotation expects for its input filenames.

        :return: (list of str) One pattern per input

        """
        return [
            self._options.get("inputpattern1", ""),
            self._options.get("inputpattern2", "-phon"),
            self._options.get("inputpattern3", '-token')
            ]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_input_extensions() -> list:
        """Return the extensions this annotation expects for its input filenames.

        :return: (list of list of str) One list of extensions per input

        """
        return [
            sppasFiles.get_informat_extensions("AUDIO"),
            sppasFiles.get_informat_extensions("ANNOT_ANNOT"),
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
        return [["AUDIO"], ["ANNOT_ANNOT"], ["ANNOT_ANNOT"]]

    # -----------------------------------------------------------------------

    def __add_meta_in_tier(self, tier: sppasTier) -> None:
        """Add metadata into a time-aligned tier.

        :param tier: (sppasTier)

        """
        tier.set_meta("linguistic_resource_model", self._segmenter.get_model_dirname())
        tier.set_meta("aligner_name", self._segmenter.get_aligner_name())
        tier.set_meta("language", "0")
