"""
:filename: sppas.src.annotations.Align.aligners.alignerio.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Aligners Input/Output readers and writers

.. _This file is part of SPPAS: <https://sppas.org/>
..
    ---------------------------------------------------------------------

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

    ---------------------------------------------------------------------

"""

from __future__ import annotations
import os
import logging

from sppas.core.config import sg
from sppas.core.config import separators
from sppas.core.coreutils import sppasUnicode

# ---------------------------------------------------------------------------


class BaseAlignersReader(object):
    """Base class for readers/writers of time-aligned files.

    """

    def __init__(self) -> None:
        """Create a reader, without any file extension."""
        self.extension = ""

    # -----------------------------------------------------------------------

    @staticmethod
    def read(filename: str) -> None:
        """Read a time-aligned file.

        :param filename: (str) The input file name.
        :raises: NotImplementedError: The method is not overridden

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    @staticmethod
    def get_lines(filename: str) -> list:
        """Return the lines of a file with the SPPAS encoding.

        :param filename: (str) file to load
        :return: (list of str) decoded lines

        """
        with open(filename, 'rb') as f:
            lines = []
            lines_b = f.readlines()
            i = 0
            for line_b in lines_b:
                i += 1
                try:
                    line = line_b.decode(sg.__encoding__).strip('\n')
                    lines.append(line)
                except UnicodeDecodeError:
                    logging.warning("UnicodeDecodeError: line {:d} is ignored.".format(i))
            f.close()
        #with codecs.open(filename, 'r', sg.__encoding__) as fp:
        #    lines = fp.readlines()
        #    fp.close()
        return lines

    # -----------------------------------------------------------------------

    @staticmethod
    def get_units_julius(lines: list) -> list:
        """Return the units of a palign/walign file (in frames).

        :param lines: (list of str) Lines of the file
        :raises: IOError: The units are not found
        :return: (list) Tuples (start, end)

        """
        units = list()
        i = 0
        while i < len(lines) and "=== begin forced alignment ===" not in lines[i]:
            i += 1
        if i == len(lines):
            raise IOError('Time units not found')

        while "=== end forced alignment ===" not in lines[i]:
            i += 1
            if i == len(lines):
                raise IOError('Time units not found in alignment result')
            if lines[i].startswith('['):
                # New phonemes
                line = lines[i].replace("[", "")
                line = line.replace("]", "")
                line = sppasUnicode(line).to_strip()
                tab = line.split()
                # tab 0: first frame
                # tab 1: last frame
                # tab 2: score of the segmentation (log proba)
                # tab 3: triphone used
                # The frames are decimal values only if the phonemes are
                # shorter than a frame. Julius never does it.
                if "." in tab[0]:
                    units.append((float(tab[0]), float(tab[1])))
                else:
                    units.append((int(tab[0]), int(tab[1])))
        return units

    # -----------------------------------------------------------------------

    @staticmethod
    def get_phonemes_julius(lines: list) -> list:
        """Return the pronunciation of all words.

        :param lines: (list of str) Lines of the file
        :raises: IOError: The phonemes are not found
        :return: (list) Tuples (ph1 ph2...phN)

        """
        phonemes = list()
        i = 0
        while i < len(lines) and lines[i].startswith('phseq1') is False:
            i += 1
        if i == len(lines):
            raise IOError('Phonemes sequence not found.')
        line = lines[i]
        line = line[7:].strip()
        if len(line) == 0:
            raise IOError('Empty phonemes sequence.')
        words = line.split('|')
        for phn in words:
            phn = phn.strip()
            phonemes.append(tuple(phn.split()))
        return phonemes

    # -----------------------------------------------------------------------

    @staticmethod
    def get_words_julius(lines: list) -> list:
        """Return all words.

        :param lines: (list of str) Lines of the file
        :raises: IOError: The words are not found
        :return: (list of str)

        """
        i = 0
        while i < len(lines) and lines[i].startswith('sentence1') is False:
            i += 1
        if i == len(lines):
            raise IOError('Words not found in alignment result')
        line = lines[i]
        line = line[10:]
        line = line.strip()
        return line.split()

    # -----------------------------------------------------------------------

    @staticmethod
    def get_word_scores_julius(lines: list) -> list:
        """Return all scores of words.

        :param lines: (list of str) Lines of the file
        :raises: IOError: The scores are not found
        :return: (list of str)

        """
        i = 0
        while i < len(lines) and lines[i].startswith('cmscore1') is False:
            i += 1
        if i == len(lines):
            raise IOError('Scores not found in alignment result')
        line = lines[i]
        line = line[9:]
        line = line.strip()
        return line.split()

    # -----------------------------------------------------------------------

    @staticmethod
    def units_to_time(units: list, samplerate: int | float) -> list:
        """Return the conversion of units.

        Convert units (in frames) into time values (in seconds).

        :param units: (list) Tuples (start, end), in frames
        :param samplerate: (int|float) Sample rate to be applied to the units.
        :return: (list) Tuples (start, end), in seconds

        NOTE: DANS LES VERSIONS PREC. ON DECALAIT TOUT DE 10ms A DROITE.

        """
        samplerate = float(samplerate)
        u = list()
        i = 0
        while i < len(units):

            # Fix the begin of this annotation
            s = round(float(units[i][0]) / samplerate, 3)

            if i+1 < len(units):
                # Fix the end of this annotation to the begin of the next one
                e = round(float(units[i+1][0]) / samplerate, 3)
            else:
                e = round(float(units[i][1]) / samplerate, 3)

            u.append((s, e))
            i += 1

        return u

    # -----------------------------------------------------------------------

    @staticmethod
    def shift_time_units(units: list, delta: float) -> list:
        """Return the units shifted of a delta time.

        The first start time and the last end time are not shifted.

        :param units: (list of tuples) Time units
        :param delta: (float) Delta time value in range [-0.02;0.02]
        :return: (list of tuples) Shifted time units

        """
        if delta > 0.02:
            delta = 0.02
        if delta < -0.02:
            delta = -0.02

        shifted = list()
        i = 0
        while i < len(units):
            start, end = units[i]
            if i > 0:
                start += delta
            if i + 1 < len(units):
                end += delta
            shifted.append((round(start, 3), round(end, 3)))
            i += 1
        return shifted

    # -----------------------------------------------------------------------

    @staticmethod
    def make_result(units: list, words: list, phonemes: list, scores: list | None) -> tuple:
        """Make a unique data structure from the given data.

        :param units: (list of tuples) Tuples (start, end)
        :param words: (list of str)
        :param phonemes: (list of tuples) The phonemes of each word
        :param scores: (list|None) The score of each word
        :raises: IOError: The phonemes and the units are not matching
        :return: (list, list) Two data structures:
            1. List of (start_time end_time phoneme None)
            2. List of (start_time end_time word score)

        """
        if scores is None:
            scores = [None]*len(words)
        aligned_words = list()
        aligned_phones = list()
        i = 0
        for wd, phn_seq, sc in zip(words, phonemes, scores):

            if i == len(units):
                raise IOError('Phonemes/Units are not matching '
                              'in alignment result')
            start_wd = units[i][0]
            for phn in phn_seq:
                if i == len(units):
                    raise IOError('Phonemes/Units are not matching '
                                  'in alignment result')
                start_phn, end_phn = units[i]
                aligned_phones.append((start_phn, end_phn, phn, None))
                i += 1

            end_wd = units[i - 1][1]
            aligned_words.append((start_wd, end_wd, wd, sc))

        return aligned_phones, aligned_words

# ---------------------------------------------------------------------------


class palign(BaseAlignersReader):
    """palign reader/writer of time-aligned files (Julius CSR Engine).

    """

    def __init__(self) -> None:
        """Create a palign instance to read palign files of Julius."""
        super(palign, self).__init__()
        self.extension = "palign"

    # -----------------------------------------------------------------------

    @staticmethod
    def read(filename: str) -> tuple:
        """Read an alignment file in the format of Julius CSR engine.

        :param filename: (str) The input file name.
        :raises: IOError: The phonemes, words and scores are not found or not matching
        :return: (list, list, list) 3 lists of tuples:
            1. List of (start-time end-time phoneme None)
            2. List of (start-time end-time word None)
            3. List of (start-time end-time pron_word score)

        """
        b = BaseAlignersReader()
        lines = b.get_lines(filename)
        try:
            phonemes = b.get_phonemes_julius(lines)
        except IOError:
            logging.error('Got no time-aligned phonemes in file {:s}:'
                          ''.format(filename))
            raise

        words = b.get_words_julius(lines)
        pron_words = [separators.phonemes.join(phn) for phn in phonemes]
        scores = b.get_word_scores_julius(lines)

        if len(words) != len(phonemes):
            logging.error('Words/Phonemes are not matching in file: {:s}'
                          ''.format(filename))
            logging.error('   - words: {}'.format(words))
            logging.error('   - phonemes: {}'.format(phonemes))
            raise IOError("Words/Phonemes are not matching "
                          "in alignment result of file {:s}".format(filename))

        if len(words) != len(scores):
            logging.error('Words/Scores are not matching in file: {:s}'
                          ''.format(filename))
            logging.error('   - words: {}'.format(words))
            logging.error('   - scores: {}'.format(scores))
            raise IOError("Words/Scores are not matching in alignment result "
                          "of file {:s}".format(filename))

        units = b.get_units_julius(lines)
        shift = palign.__is_shiftable(units)
        units = b.units_to_time(units, 100)
        if shift is True:
            units = b.shift_time_units(units, 0.01)

        data_phon, data_words = b.make_result(units, words, phonemes, None)
        d, data_pron = b.make_result(units, pron_words, phonemes, scores)
        return data_phon, data_words, data_pron

    # -----------------------------------------------------------------------

    @staticmethod
    def __is_shiftable(units: list) -> bool:
        """Return False if a shift of one frame removes the last phoneme.

        It happens if the last phoneme is not longer than one frame: its start
        is shifted but its end is not.

        :param units: (list of tuples) First and last frames of the phonemes
        :return: (bool)

        """
        if len(units) == 0:
            return False
        first_frame, last_frame = units[-1]

        return isinstance(first_frame, int) and last_frame > first_frame

    # -----------------------------------------------------------------------

    @staticmethod
    def write(phoneslist: list, tokenslist: list, alignments: list, outputfilename: str) -> None:
        """Write an alignment output file.

        :param phoneslist: (list) The phonetization of each token
        :param tokenslist: (list) Each token
        :param alignments: (list) Tuples (start-time end-time phoneme)
        :param outputfilename: (str) Output file name (a Julius-like output).

        """
        with open(outputfilename, 'w', encoding=sg.__encoding__, newline="") as fp:

            fp.write("----------------------- System Information begin "
                     "---------------------\n")
            fp.write("\n")
            fp.write("                        Basic Alignment\n")
            fp.write("\n")
            fp.write("----------------------- System Information end "
                     "-----------------------\n")

            fp.write("\n### Recognition: 1st pass\n")

            fp.write("pass1_best: ")
            fp.write("{:s}\n".format(" ".join(tokenslist)))

            fp.write("pass1_best_wordseq: ")
            fp.write("{:s}\n".format(" ".join(tokenslist)))

            fp.write("pass1_best_phonemeseq: ")
            fp.write("{:s}\n".format(" | ".join(phoneslist)))

            fp.write("\n### Recognition: 2nd pass\n")

            fp.write("ALIGN: === phoneme alignment begin ===\n")

            fp.write("sentence1: ")
            fp.write("{:s}\n".format(" ".join(tokenslist)))

            fp.write("wseq1: ")
            fp.write("{:s}\n".format(" ".join(tokenslist)))

            fp.write("phseq1: ")
            fp.write("{:s}\n".format(" | ".join(phoneslist)))

            fp.write("cmscore1: ")
            fp.write("{:s}\n".format("0.000 "*len(phoneslist)))

            fp.write("=== begin forced alignment ===\n")
            fp.write("-- phoneme alignment --\n")
            fp.write(" id: from  to    n_score    unit\n")
            fp.write(" ----------------------------------------\n")
            for tv1, tv2, phon in alignments:
                fp.write("[ {} ".format(tv1))
                fp.write(" {}]".format(tv2))
                fp.write(" -30.000000 " + str(phon) + "\n")
            fp.write("=== end forced alignment ===\n")

            fp.close()

# ---------------------------------------------------------------------------


class walign(BaseAlignersReader):
    """walign reader of time-aligned files (Julius CSR Engine).

    """

    def __init__(self) -> None:
        """Create a walign instance to read walign files of Julius."""
        super(walign, self).__init__()
        self.extension = "walign"

    # -----------------------------------------------------------------------

    @staticmethod
    def read(filename: str) -> list:
        """Read an alignment file in the format of Julius CSR engine.

        :param filename: (str) The input file name.
        :raises: IOError: The words, scores and units are not found or not matching
        :return: (list) Tuples (start-time end-time word score)

        """
        b = BaseAlignersReader()
        lines = b.get_lines(filename)
        words = b.get_words_julius(lines)
        scores = b.get_word_scores_julius(lines)
        if len(words) != len(scores):
            logging.error('Got words: {}'.format(words))
            logging.error('Got scores: {}'.format(scores))
            raise IOError("Words/Scores are not matching in alignment result")
        units = b.get_units_julius(lines)
        units = b.units_to_time(units, 100)
        units = b.shift_time_units(units, 0.01)

        aligned_words = list()
        i = 0
        for wd, sc in zip(words, scores):
            if i == len(units):
                logging.error('Got words: {}'.format(words))
                logging.error('Got units: {}'.format(units))
                raise IOError('Phonemes/Units are not matching '
                              'in alignment result')

            start_wd = units[i][0]
            end_wd = units[i][1]
            aligned_words.append((start_wd, end_wd, wd, sc))
            i += 1

        return aligned_words

# ---------------------------------------------------------------------------


class mlf(BaseAlignersReader):
    """mlf reader of time-aligned files (HTK Toolkit).

    When the -m option is used, the transcriptions output by HVITE would by
    default contain both the model level and word level transcriptions .
    For example, a typical fragment of the output might be:

        7500000  8700000 f  -1081.604736 FOUR 30.000000
        8700000  9800000 ao  -903.821350
        9800000 10400000 r   -665.931641
       10400000 10400000 sp    -0.103585
       10400000 11700000 s  -1266.470093 SEVEN 22.860001
       11700000 12500000 eh  -765.568237
       12500000 13000000 v   -476.323334
       13000000 14400000 n  -1285.369629
       14400000 14400000 sp    -0.103585

    """

    def __init__(self) -> None:
        """Create a mlf instance to parse mlf files from HVite."""
        super(mlf, self).__init__()
        self.extension = "mlf"

    # -----------------------------------------------------------------------

    @staticmethod
    def is_integer(s: str) -> bool:
        """Check whether a string is an integer or not.

        :param s: (str) The string to check
        :return: (bool)

        """
        try:
            int(s)
            return True
        except ValueError:
            pass

        try:
            import unicodedata
            unicodedata.numeric(s)
            return True
        except (TypeError, ValueError):
            pass

        return False

    # -----------------------------------------------------------------------

    @staticmethod
    def get_units(lines: list) -> list:
        """Return the units of a mlf file (in nano-seconds).

        :param lines: (list of str) Lines of the file
        :return: (list) Tuples (start, end)

        """
        units = list()
        for line in lines:
            columns = line.split()
            if len(columns) > 3:
                if mlf.is_integer(columns[0]) and mlf.is_integer(columns[1]):
                    units.append((int(columns[0]), int(columns[1])))
        return units

    # -----------------------------------------------------------------------

    @staticmethod
    def get_phonemes(lines: list) -> list:
        """Return the pronunciation of all words.

        :param lines: (list of str) Lines of the file
        :return: (list) Tuples (ph1 ph2...phN)

        """
        phonemes = list()
        phon_seq = list()
        for line in lines:
            columns = line.split()
            if len(columns) > 3:
                if mlf.is_integer(columns[0]) and mlf.is_integer(columns[1]):
                    phon = columns[2]
                    if len(columns) >= 5:
                        if len(phon_seq) > 0:
                            phonemes.append(tuple(phon_seq))
                            phon_seq = list()
                    phon_seq.append(phon)
        if len(phon_seq) > 0:
            phonemes.append(tuple(phon_seq))

        return phonemes

    # -----------------------------------------------------------------------

    @staticmethod
    def get_words(lines: list) -> list:
        """Return all words.

        :param lines: (list of str) Lines of the file
        :return: (list of str)

        """
        words = list()
        for line in lines:
            columns = line.split()
            if len(columns) > 3:
                if mlf.is_integer(columns[0]) and mlf.is_integer(columns[1]):
                    if len(columns) >= 5:
                        words.append(columns[4])
        return words

    # -----------------------------------------------------------------------

    @staticmethod
    def read(filename: str) -> tuple:
        """Read an alignment file (a mlf file).

        :param filename: (str) the input file (a HVite mlf output file).
        :raises: IOError: The words, phonemes and units are not matching
        :return: (list, list, list) 3 lists of tuples:
            - (start-time end-time phoneme None)
            - (start-time end-time word None)
            - (start-time end-time pron_word None)

        """
        b = BaseAlignersReader()
        lines = b.get_lines(filename)
        units = mlf.get_units(lines)
        units = b.units_to_time(units, 10e6)
        units = b.shift_time_units(units, 0.01)

        phonemes = mlf.get_phonemes(lines)
        pron_words = [separators.phonemes.join(phn) for phn in phonemes]
        words = mlf.get_words(lines)
        if len(words) != len(phonemes):
            logging.error('Got words: {}'.format(words))
            logging.error('Got phonemes: {}'.format(phonemes))
            raise IOError("Words/Phonemes are not matching "
                          "in alignment result")

        data_phon, data_words = b.make_result(units, words, phonemes, None)
        data_phon, data_pron = b.make_result(units, pron_words, phonemes, None)
        return data_phon, data_words, data_pron

# ---------------------------------------------------------------------------


class AlignerIO(object):
    """Reader/writer of the output files of the aligners.

    AlignerIO implements methods to read/write files of the external aligner
    systems.

    """

    # List of file extensions this class is able to read and/or write.
    EXTENSIONS_READ = {palign().extension: palign,
                       mlf().extension: mlf,
                       walign().extension: walign}
    EXTENSIONS_WRITE = {palign().extension: palign}

    # -----------------------------------------------------------------------

    @staticmethod
    def read_aligned(basename: str) -> tuple | list:
        """Find an aligned file and read it.

        The score can be None. An extension with the words only has one list.

        todo: The "phoneme" column can be a sequence of alternative phonemes.

        :param basename: (str) File name without extension
        :raises: IOError: No time-aligned file is existing, or it can't be read
        :return: (tuple|list) Lists of tuples with phones, words and pronunciations:
            - (start-time end-time phoneme score)
            - (start-time end-time word score)
            - (start-time end-time pron_word score)

        """
        for ext in AlignerIO.EXTENSIONS_READ:
            track_name = basename + "." + ext
            if os.path.isfile(track_name) is True:
                return AlignerIO.EXTENSIONS_READ[ext]().read(track_name)

        raise IOError('No time-aligned file was found for {:s}'
                      ''.format(basename))
