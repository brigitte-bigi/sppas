"""
:filename: sppas.src.annotations.Align.tracksgmt.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Automatic segmentation of the data into track segments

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
import os

from sppas.core.config import sg
from sppas.core.coreutils import info
from sppas.core.coreutils import sppasUnicode

from .aligners import sppasAligners
from .aligners.basealigner import BaseAligner

# ---------------------------------------------------------------------------


class TrackSegmenter(object):
    """Automatic segmentation of a unit of speech.

    Speech segmentation of a unit of speech (IPU/utterance/sentence/segment)
    at phones and tokens levels.

    This class is mainly an interface with external automatic aligners.

    It is expected that all the following data were previously properly
    fixed:
        - audio file: 1 channel, 16000 Hz, 16 bits;
        - tokenization: UTF-8 encoding file (optional);
        - phonetization: UTF-8 encoding file;
        - acoustic model: HTK-ASCII (Julius or HVite expect this format);

    and that:
        - both the AC and phonetization are based on the same phone set
        - both the tokenization and phonetization contain the same nb of words

    """

    aligners = sppasAligners()
    DEFAULT_ALIGNER = aligners.default_aligner_name()

    # -----------------------------------------------------------------------

    def __init__(self, model: str | None = None, aligner_name: str = DEFAULT_ALIGNER) -> None:
        """Create a TrackSegmenter instance.

        It is expected that the AC model contains at least a file with name
        "hmmdefs", and a file with name "monophones" for HVite command.
        It can also contain:

            - tiedlist file;
            - monophones.repl file;
            - config file.

        Any other file will be ignored.

        :param model: (str|None) Name of the directory of the acoustic model.
        :param aligner_name: (str) The identifier name of the aligner.

        """
        # The acoustic model directory
        self._model_dir = None

        # The automatic alignment system, and the "basic".
        # The basic aligner is used:
        #   - when the track segment contains only one phoneme;
        #   - when the track segment does not contain phonemes.
        self._aligner = None
        self.set_aligner(aligner_name)

        self._basic_aligner = TrackSegmenter.aligners.instantiate(None)

        if model is not None:
            self.set_model(model)

    # -----------------------------------------------------------------------

    def set_model(self, model: str) -> None:
        """Fix an acoustic model to perform time-alignment.

        :param model: (str) Name of the directory of the acoustic model.

        """
        self._model_dir = model

        # re-instantiate the same aligner with the appropriate model
        self._instantiate_aligner(self._aligner.name())

    # -----------------------------------------------------------------------

    def set_aligner(self, aligner_name: str) -> None:
        """Fix the name of the aligner, one of aligners.ALIGNERS_TYPES.

        :param aligner_name: (str) Case-insensitive name of an aligner system.
        :raises: KeyError: Unknown aligner name

        """
        self._instantiate_aligner(aligner_name)

    # -----------------------------------------------------------------------

    def get_aligner_name(self) -> str:
        """Return the name of the instantiated aligner.

        :return: (str)

        """
        return self._aligner.name()

    # -----------------------------------------------------------------------

    def get_aligner_ext(self) -> str:
        """Return the output file extension the aligner will use.

        :return: (str)

        """
        return self._aligner.outext()

    # -----------------------------------------------------------------------

    def set_aligner_ext(self, ext: str) -> None:
        """Fix the output file extension the aligner will use.

        :param ext: (str) One of the extensions of the aligner

        """
        self._aligner.set_outext(ext)

    # -----------------------------------------------------------------------

    def get_model_dirname(self) -> str | None:
        """Return the model directory name.

        :return: (str|None)

        """
        return self._model_dir

    # -----------------------------------------------------------------------

    def segment(self, audio: str | float | None, phon_name: str | None, token_name: str | None,
                align_name: str) -> str:
        """Call an aligner to perform speech segmentation and manage errors.

        :param audio: (str|float|None) the audio file name of an IPU or its duration or None
        :param phon_name: (str|None) file name with the phonetization
        :param token_name: (str|None) file name with the tokenization
        :param align_name: (str) file name to save the result WITHOUT ext.
        :raises: IOError: Audio file does not exist
        :return: (str) A message of the aligner in case of any problem, or
        an empty string if success.

        """
        if isinstance(audio, str) is True and os.path.exists(audio) is False:
            raise IOError(f"Audio file {audio} does not exist.")

        # Get the phonetization and tokenization strings to time-align.
        phones = ""
        tokens = ""

        if phon_name is not None:
            phones = self._readline(phon_name)
        self._aligner.set_phones(phones)
        self._basic_aligner.set_phones(phones)

        if token_name is not None:
            tokens = self._readline(token_name)
        self._aligner.set_tokens(tokens)
        self._basic_aligner.set_tokens(tokens)

        # Do not align nothing!
        if len(phones) == 0:
            self._basic_aligner.run_alignment(0., align_name)
            return info(1222, "annotations")

        # If no audio available...
        # if os.path.exists(audio_filename) is False:
        if audio is None or isinstance(audio, (float, int)) is True:
            ret = self._basic_aligner.run_alignment(audio, align_name)

        else:
            # Do not align only one phoneme!
            if len(phones.split()) <= 1 and "-" not in phones:
                self._basic_aligner.run_alignment(audio, align_name)
                return ""

            # Execute Alignment
            ret = self._aligner.check_data()
            ret += self._aligner.run_alignment(audio, align_name)

        return ret

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def _instantiate_aligner(self, name: str) -> None:
        """Instantiate self._aligner to the appropriate Aligner system.

        :param name: (str) Case-insensitive name of an aligner system.

        """
        self._aligner = TrackSegmenter.aligners.instantiate(
            self._model_dir, name)

    # -----------------------------------------------------------------------

    def _readline(self, filename: str) -> str:
        """Return the first line of a file as a unicode formatted string.

        :param filename: (str) Name of the file to read
        :return: (str) An empty string if the file can't be read

        """
        line = ""
        try:
            with open(filename, 'r', encoding=sg.__encoding__, newline="") as fp:
                sp = sppasUnicode(fp.readline())
                line = sp.to_strip()
                fp.close()
        except:
            return ""

        return line
