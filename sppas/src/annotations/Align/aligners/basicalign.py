"""
:filename: sppas.src.annotations.Align.aligners.basicalign.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  An aligner to set the same duration to each sound.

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
from sppas.core.config import separators

from .basealigner import BaseAligner
from .alignerio import palign

# ---------------------------------------------------------------------------


class BasicAligner(BaseAligner):
    """Basic automatic alignment system.

    This segmentation assign the same duration to each phoneme.
    In case of phonetic variants, the first shortest pronunciation is
    selected.

    """

    def __init__(self, model_dir: str | None = None) -> None:
        """Create a BasicAligner instance.

        This class allows to align one unit assigning the same duration to
        each phoneme. It selects the shortest sequence in case of variants.

        :param model_dir: (str|None) Ignored.

        """
        super(BasicAligner, self).__init__()

        self._extensions = [palign().extension]
        self._outext = palign().extension
        self._name = "basic"

    # -----------------------------------------------------------------------

    def run_alignment(self, input_wav: str | float | None, output_align: str) -> str:
        """Perform the speech segmentation.

        Assign the same duration to each phoneme.

        :param input_wav: (str|float|None) audio input file name, or its duration, or None
        :param output_align: (str) the output file name
        :return: (str) Empty string.

        """
        if input_wav is None:
            duration = None

        elif isinstance(input_wav, (int, float)) is True:
            duration = float(input_wav)

        else:
            try:
                import audioopy.aio
                wav_speech = audioopy.aio.open(input_wav)
                duration = wav_speech.get_duration()
            except:
                duration = None

        self.run_basic(duration, output_align)

        return ""

    # ------------------------------------------------------------------------

    def run_basic(self, duration: float | None = None, output_align: str | None = None) -> list:
        """Perform the speech segmentation.

        Assign the same duration to each phoneme.

        :param duration: (float|None) the duration of the audio input
        :param output_align: (str|None) the output file name, without extension
        :return: (list) Tuples (begin, end, phone)

        """
        # Remove variants:
        # Select the first-shorter pronunciation of each token
        phones_list = []
        phonetization = self._phones.strip().split()
        tokenization = self._tokens.strip().split()

        select_phonetization = []
        for pron in phonetization:
            token = BasicAligner.select_shortest(pron)
            phones_list.extend(
                token.split(separators.phonemes))
            select_phonetization.append(
                token.replace(separators.phonemes, " "))

        # Estimate the duration of a phoneme from the given total duration
        if duration is None:
            return self.__gen_time_alignment(
                select_phonetization, tokenization, phones_list, output_align)

        else:
            # The time values are rounded to 1 millisecond, so it's the minimum
            # duration of a phoneme.
            duration_ms = int(round(duration * 1000.))
            if duration_ms < len(phones_list):
                logging.error(f"A duration of {duration_ms} ms is too short for the basic alignment "
                              f"of {len(phones_list)} phonemes.")

            # Generate the time-aligned result.
            if duration_ms < len(phones_list) or len(select_phonetization) == 0:
                return self.__gen_index_alignment([], [], [], duration, output_align)

            return self.__gen_index_alignment(select_phonetization,
                                              tokenization,
                                              phones_list,
                                              duration,
                                              output_align)

    # ------------------------------------------------------------------------
    # private
    # ------------------------------------------------------------------------

    def __gen_index_alignment(self, phonetization: list, tokenization: list, phoneslist: list, duration: float,
                              output_align: str | None = None) -> list:
        """Write an alignment in an output file with indexes for the localization.

        The indexes are in centi-seconds, which is a Julius requirement. If
        there are too many phonemes, they are decimal values, like 2.5, to be
        precise to the millisecond. The last phoneme is never the shortest.

        :param phonetization: (list) phonetization of each token
        :param tokenization: (list) each token
        :param phoneslist: (list) each phone
        :param duration: (float) the total duration in seconds
        :param output_align: (str|None) the output file name, without extension
        :return: (list) Tuples (begin, end, phone), in centi-seconds

        """
        alignments = []
        nb_phones = len(phoneslist)
        duration_cs = int(round(duration * 100.))
        duration_ms = int(round(duration * 1000.))
        for i, phon in enumerate(phoneslist):
            if nb_phones <= duration_cs:
                tv1 = (i * duration_cs) // nb_phones
                tv2 = ((i + 1) * duration_cs) // nb_phones - 1
            else:
                tv1 = ((i * duration_ms) // nb_phones) / 10.
                tv2 = (((i + 1) * duration_ms) // nb_phones) / 10.
            alignments.append((tv1, tv2, phon))

        if len(alignments) == 0:
            alignments = [(0, duration_cs, "")]

        self.__write_alignments(phonetization, tokenization, alignments, output_align)
        return alignments

    # ------------------------------------------------------------------------

    def __gen_time_alignment(self, phonetization: list, tokenization: list, phoneslist: list,
                             output_align: str | None = None) -> list:
        """Write an alignment in an output file with faked time values.

        :param phonetization: (list) phonetization of each token
        :param tokenization: (list) each token
        :param phoneslist: (list) each phone
        :param output_align: (str|None) the output file name, without extension
        :return: (list) Tuples (begin, end, phone), in seconds

        """
        time_value_start = 0.
        alignments = []
        for i, phon in enumerate(phoneslist):
            time_value_end = time_value_start + self.__get_phoneme_duration(phon)
            alignments.append((time_value_start, time_value_end, phon))
            time_value_start = time_value_end

        if len(alignments) == 0:
            alignments = [(0., 0., "")]

        # The times are written in frames of 10 ms, like Julius does.
        frames = list()
        for start, end, phon in alignments:
            frames.append((int(round(start * 100.)), int(round(end * 100.)) - 1, phon))

        self.__write_alignments(phonetization, tokenization, frames, output_align)
        return alignments

    # ------------------------------------------------------------------------

    def __write_alignments(self, phonetization: list, tokenization: list, alignments: list,
                           output_align: str | None) -> None:
        """Write an alignment in an output file.

        :param phonetization: (list) phonetization of each token
        :param tokenization: (list) each token
        :param alignments: (list) Tuples (begin, end, phone)
        :param output_align: (str|None) the output file name, without extension

        """
        if output_align is not None:
            output_align = output_align + "." + self._outext
            palign().write(phonetization, tokenization, alignments, output_align)

    # ------------------------------------------------------------------------

    @staticmethod
    def select_shortest(pron: str) -> str:
        """Return the first of the shortest pronunciations of an entry.

        :param pron: (str) The phonetization of a token
        :return: (str) pronunciation

        """
        if len(pron) == 0:
            return ""

        tab = pron.split(separators.variants)
        if len(tab) == 1:
            return pron.strip()

        i = 0
        m = len(tab[0].strip())
        for n, p in enumerate(tab):
            if len(p.strip()) < m:
                i = n
                m = len(p.strip())

        return tab[i].strip()

    # ------------------------------------------------------------------------

    @staticmethod
    def __get_phoneme_duration(pron: str) -> float:
        """Get the duration of a phoneme.

        :param pron: (str) Representation of a phoneme.
        :return: (float) duration IN SECONDS

        """
        if pron in ("#", "+", "sp", "sil", "dummy", "noise", "laugh"):
            return 0.5

        # By definition, a schwa is shorter than the other phonemes.
        if pron == "@":
            return 0.05

        return 0.12
