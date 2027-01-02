# -*- coding: utf8 -*-
"""
:filename: tests.annotations.test_align.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Alignment automatic annotation.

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

import unittest
import os
import shutil
import shlex
from unittest import mock

from sppas.core.config import sg
from sppas.core.config import paths
import sppas.src.anndata.aio.aioutils as aioutils
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasAnnotation
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasXRA
from sppas.src.utils.fileutils import sppasFileUtils
from sppas.src.resources import sppasMapping

from sppas.src.annotations.annotationsexc import SizeInputsError

from sppas.src.annotations.Align.tracksio import ListOfTracks
from sppas.src.annotations.Align.tracksio import TrackNamesGenerator
from sppas.src.annotations.Align.tracksio import TracksWriter
from sppas.src.annotations.Align.tracksio import TracksReader
from sppas.src.annotations.Align.tracksio import TracksReaderWriter
from sppas.src.annotations.Align.sppasalign import sppasAlign
from sppas.src.annotations.Align.tracksgmt import TrackSegmenter

from sppas.src.annotations.Align.aligners import sppasAligners
from sppas.src.annotations.Align.aligners.basealigner import BaseAligner
from sppas.src.annotations.Align.aligners.basicalign import BasicAligner
from sppas.src.annotations.Align.aligners.juliusalign import JuliusAligner
from sppas.src.annotations.Align.aligners.hvitealign import HviteAligner
from sppas.src.annotations.Align.aligners.alignerio import BaseAlignersReader
from sppas.src.annotations.Align.aligners.alignerio import palign, walign, mlf

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

TEMP = sppasFileUtils().set_random()
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
MODELDIR = os.path.join(paths.resources, "models")

# ---------------------------------------------------------------------------


class TestAlignersIO(unittest.TestCase):
    """Readers/writer of the output files of the aligners."""

    def test_BaseAlignersReader(self):
        b = BaseAlignersReader()
        self.assertEqual('', b.extension)
        with self.assertRaises(NotImplementedError):
            b.read('toto')

    def test_read_truncated_palign(self):
        """An IOError is raised if the file is empty or if its end is missing."""
        os.mkdir(TEMP)
        try:
            with open(os.path.join(DATA, "track_000002.palign"), "r", encoding=sg.__encoding__) as fp:
                content = fp.read()
            for end in ("phseq1", "cmscore1", "=== begin forced", "=== end forced"):
                filename = os.path.join(TEMP, "truncated.palign")
                with open(filename, "w", encoding=sg.__encoding__) as fp:
                    fp.write(content[:content.index(end)])
                with self.assertRaises(IOError):
                    palign.read(filename)

            filename = os.path.join(TEMP, "empty.palign")
            with open(filename, "w", encoding=sg.__encoding__) as fp:
                fp.write("")
            with self.assertRaises(IOError):
                palign.read(filename)
            with self.assertRaises(IOError):
                walign.read(filename)
        finally:
            shutil.rmtree(TEMP)

    def test_make_result_missing_units(self):
        """An IOError is raised if there are less units than phonemes."""
        with self.assertRaises(IOError):
            BaseAlignersReader.make_result([(0., 0.1)], ["a", "b"], [("a",), ("b",)], None)

    def test_getlines(self):
        b = BaseAlignersReader()
        lines = b.get_lines(os.path.join(DATA, "track_000002.palign"))
        self.assertEqual(311, len(lines))

    def test_get_time_units_palign(self):
        b = BaseAlignersReader()
        lines = b.get_lines(os.path.join(DATA, "track_000002.palign"))
        expected_units = [(0, 2), (3, 5), (6, 15), (16, 22), (23, 31),\
                          (32, 34), (35, 37), (38, 40), (41, 60), (61, 63),\
                          (64, 69), (70, 75), (76, 80), (81, 84), (85, 102),\
                          (103, 108), (109, 120), (121, 127), (128, 137),\
                          (138, 141), (142, 145), (146, 155), (156, 167),\
                          (168, 175), (176, 187), (188, 193), (194, 196),\
                          (197, 208), (209, 214), (215, 227), (228, 236),\
                          (237, 240), (241, 252), (253, 264), (265, 282)]

        units = b.get_units_julius(lines)
        self.assertEqual(expected_units, units)
        units = b.units_to_time(units, 100)
        self.assertEqual(0., units[0][0])
        self.assertEqual(0.03, units[0][1])
        self.assertEqual(2.65, units[-1][0])
        self.assertEqual(2.82, units[-1][1])

    def test_shift_time_units(self):
        units = [(0., 0.03), (0.03, 1.)]
        shifted = BaseAlignersReader.shift_time_units(units, 0.01)
        self.assertEqual([(0., 0.04), (0.04, 1.)], shifted)
        shifted = BaseAlignersReader.shift_time_units(shifted, -0.01)
        self.assertEqual(units, shifted)

    def test_get_words_julius_phonemes(self):
        b = BaseAlignersReader()
        lines = b.get_lines(os.path.join(DATA, "track_000002.palign"))
        phonemes = b.get_phonemes_julius(lines)
        words = b.get_words_julius(lines)
        scores = b.get_word_scores_julius(lines)
        self.assertEqual(11, len(words))
        self.assertEqual(11, len(phonemes))
        self.assertEqual(11, len(scores))

    def test_read_palign(self):
        b = palign()
        self.assertEqual("palign", b.extension)
        expected_tokens = \
            [(0.0, 0.07, 'the', None), (0.07, 0.36, 'flight', None),\
             (0.36, 0.62, 'was', None), (0.62, 0.86, 'twelve', None),\
             (0.86, 1.22, 'hours', None), (1.22, 1.43, 'long', None),\
             (1.43, 1.57, 'and', None), (1.57, 1.77, 'we', None),\
             (1.77, 2.1, 'really', None), (2.10, 2.38, 'got', None),\
             (2.38, 2.82, 'bored', None)]

        phones, tokens, prons = b.read(os.path.join(DATA, "track_000002.palign"))
        self.assertEqual(expected_tokens, tokens)
        self.assertEqual(len(expected_tokens), len(prons))
        self.assertEqual(35, len(phones))
        self.assertEqual((0., 0.07, 'dh-ax', '0.618'), prons[0])
        self.assertEqual((1.43, 1.57, 'n-d', '0.510'), prons[6])

    def test_read_walign(self):
        b = walign()
        self.assertEqual("walign", b.extension)
        tokens = b.read(os.path.join(DATA, "track_000000.walign"))
        self.assertEqual(21, len(tokens))
        self.assertEqual((0.21, 0.38, '感', '0.306'), tokens[1])

    def test_get_time_units_mlf(self):
        b = mlf()
        lines = b.get_lines(os.path.join(DATA, "track_sample.mlf"))
        expected_units = [
            (0, 200000), (200000, 400000), (400000, 800000),\
            (800000, 1200000), (1200000, 1500000), (1500000, 1800000),\
            (1800000, 1900000), (1900000, 2400000), (2400000, 2800000)]
        units = b.get_units(lines)
        self.assertEqual(expected_units, units)
        units = b.units_to_time(units, 10e6)
        self.assertEqual(0., units[0][0])
        self.assertEqual(0.02, units[0][1])
        self.assertEqual(0.28, units[-1][1])

    def test_get_phonemes_mlf(self):
        b = mlf()
        lines = b.get_lines(os.path.join(DATA, "track_sample.mlf"))
        phonemes = b.get_phonemes(lines)
        words = b.get_words(lines)
        self.assertEqual(3, len(phonemes))
        self.assertEqual(3, len(words))

    def test_read_mlf(self):
        b = mlf()
        self.assertEqual("mlf", b.extension)
        phones, tokens, prons = b.read(os.path.join(DATA, "track_sample.mlf"))
        expected_tokens = \
            [(0.0, 0.09, 'h#', None),\
             (0.09, 0.19, 'q', None),\
             (0.19, 0.28, 'iy', None)]
        self.assertEqual(expected_tokens, tokens)
        self.assertEqual(len(expected_tokens), len(prons))
        self.assertEqual((0., 0.09, 'h#_s2-h#_s3-h#_s4', None), prons[0])
        self.assertEqual(9, len(phones))

# ---------------------------------------------------------------------------


class TestAligners(unittest.TestCase):
    """Manager of the aligners implemented in the package."""

    def test_check(self):
        """Check whether the aligner name is known or not."""
        aligners = sppasAligners()
        for a in aligners.names():
            self.assertEqual(a, aligners.check(a))

        with self.assertRaises(KeyError):
            aligners.check("invalid")

    # -----------------------------------------------------------------------

    def test_extensions(self):
        """Return the extensions of all aligners, or the ones of the given one."""
        aligners = sppasAligners()
        self.assertEqual(["palign", "walign"], aligners.extensions("julius"))
        self.assertEqual("palign", aligners.default_extension("julius"))
        self.assertEqual("mlf", aligners.default_extension("HVite"))
        self.assertEqual(JuliusAligner, aligners.classes("Julius"))
        for a in aligners.names():
            self.assertEqual(aligners.extensions()[a], aligners.extensions(a))
            self.assertEqual(aligners.default_extension()[a], aligners.default_extension(a))
        self.assertEqual("palign", TrackSegmenter(aligner_name="julius").get_aligner_ext())

    # -----------------------------------------------------------------------

    def test_instantiate(self):
        """Instantiate an aligner to the appropriate Aligner system."""
        aligners = sppasAligners()
        for a in aligners.names():
            aligner = aligners.instantiate(None, a)
            self.assertTrue(isinstance(aligner,
                                       aligners.classes(a)))

        with self.assertRaises(KeyError):
            aligners.instantiate(None, "invalid")

# ---------------------------------------------------------------------------


class TestBaseAligner(unittest.TestCase):
    """Base class for any automatic alignment system."""

    def setUp(self):
        self._aligner = BaseAligner()

    def test_get_members(self):
        self.assertEqual("", self._aligner.outext())
        self.assertEqual(list(), self._aligner.extensions())
        self.assertEqual("", self._aligner.name())
    #
    # def test_infersp(self):
    #     self.assertFalse(self._aligner.get_infersp())
    #     self._aligner.set_infersp(True)
    #     self.assertTrue(self._aligner.get_infersp())
    #     self._aligner.set_infersp("ejzkjg")
    #     self.assertFalse(self._aligner.get_infersp())

    def test_norun(self):
        with self.assertRaises(NotImplementedError):
            self._aligner.run_alignment("audio", "output")

    def test_set_data(self):
        # tokens and phones must be strings
        with self.assertRaises(Exception):
            self._aligner.set_phones(3)
        with self.assertRaises(Exception):
            self._aligner.set_tokens(3)

        # tokens matching phones
        self._aligner.set_phones("a b c")
        self._aligner.set_tokens("w1 w2 w3")
        self.assertEqual("", self._aligner.check_data())  # no error msg
        self.assertEqual("w1 w2 w3", self._aligner._tokens)

        # tokens not matching phones
        self._aligner.set_tokens("w1www")
        msg = self._aligner.check_data()
        self.assertIn("tokenization (1)", msg)
        self.assertIn("phonetization (3)", msg)
        self.assertEqual("w_0 w_1 w_2", self._aligner._tokens)

# ---------------------------------------------------------------------------


class TestBasicAlign(unittest.TestCase):
    """Basic automatic alignment system."""

    def setUp(self):
        self._aligner = BasicAligner()

    def test_run_basic_indexes(self):
        self._aligner.set_phones("")
        self.assertEqual([(0, 0, "")], self._aligner.run_basic(0.))
        self.assertEqual([(0, 1, "")], self._aligner.run_basic(0.01))
        self.assertEqual([(0, 2, "")], self._aligner.run_basic(0.02))
        self.assertEqual([(0, 20, "")], self._aligner.run_basic(0.2))
        self.assertEqual([(0, 1000, "")], self._aligner.run_basic(10.))

        self._aligner.set_phones("a")
        self.assertEqual([(0, 0, "")], self._aligner.run_basic(0.))
        self.assertEqual([(0, 1, "a")], self._aligner.run_basic(0.02))
        self.assertEqual([(0, 1, "a")], self._aligner.run_basic(0.02))

        self._aligner.set_phones("a b c")
        self.assertEqual([(0., 0.6, "a"), (0.6, 1.3, "b"), (1.3, 2., "c")], self._aligner.run_basic(0.02))

        self._aligner.set_phones("a b")
        self.assertEqual([(0, 9, "a"), (10, 19, "b")],
                          self._aligner.run_basic(0.2))

        self._aligner.set_phones("a|aa b|bb")
        self.assertEqual([(0, 9, "a"), (10, 19, "b")],
                          self._aligner.run_basic(0.2))

        self._aligner.set_phones("a|A b|B")
        self.assertEqual([(0, 9, "a"), (10, 19, "b")],
                          self._aligner.run_basic(0.2))

    def test_run_basic_shares_duration(self):
        """The phonemes share the whole duration, up to 1 centi-second."""
        for nb_phones, duration in ((40, 398), (10, 11), (10, 15), (10, 19), (3, 100), (7, 50)):
            self._aligner.set_phones(" ".join(["a"] * nb_phones))
            result = self._aligner.run_basic(duration / 100.)
            self.assertEqual(nb_phones, len(result))
            self.assertEqual(0, result[0][0])
            self.assertEqual(duration - 1, result[-1][1])
            durations = [end - start + 1 for start, end, phon in result]
            self.assertLessEqual(max(durations) - min(durations), 1)
            # The last one is never the shortest
            self.assertEqual(max(durations), durations[-1])

    def test_run_basic_too_many_phonemes(self):
        """The minimum duration of a phoneme is 1 millisecond."""
        for nb_phones, duration in ((100, 1.), (101, 1.), (1000, 1.), (10, 0.05), (11, 0.104), (1, 0.001)):
            self._aligner.set_phones(" ".join(["a"] * nb_phones))
            result = self._aligner.run_basic(duration)
            self.assertEqual(nb_phones, len(result))
            for i in range(1, nb_phones):
                self.assertGreaterEqual(result[i][0] - result[i - 1][0], 0.0999)

        # No time value can be assigned to the phonemes
        self._aligner.set_phones(" ".join(["a"] * 1001))
        self.assertEqual([(0, 100, "")], self._aligner.run_basic(1.))

    def test_run_alignment_with_duration(self):
        """The given duration can be either an int or a float."""
        os.mkdir(TEMP)
        try:
            self._aligner.set_phones("a b")
            self._aligner.set_tokens("w1 w2")
            for duration in (2, 2.):
                self._aligner.run_alignment(duration, os.path.join(TEMP, "basic"))
                phones, words, prons = palign.read(os.path.join(TEMP, "basic.palign"))
                self.assertEqual([(0., 1.01), (1.01, 1.99)], [(p[0], p[1]) for p in phones])
        finally:
            shutil.rmtree(TEMP)

    def test_run_basic_times(self):
        # No phoneme
        self._aligner.set_phones("")
        self.assertEqual([(0., 0., "")], self._aligner.run_basic())

        # Only one phoneme
        self._aligner.set_phones("a")
        self.assertEqual([(0., 0.12, "a")], self._aligner.run_basic())
        self._aligner.set_phones("#")
        self.assertEqual([(0., 0.5, "#")], self._aligner.run_basic())

        # A schwa is shorter than the other phonemes
        self._aligner.set_phones("@")
        self.assertEqual([(0., 0.05, "@")], self._aligner.run_basic())

        # A sequence of phonemes
        self._aligner.set_phones("a b|bb")
        self.assertEqual([(0., 0.12, "a"), (0.12, 0.24, "b")],
                         self._aligner.run_basic())

        # Phonemes and events
        self._aligner.set_phones("a + b|bb")
        self.assertEqual([(0., 0.12, "a"), (0.12, 0.62, "+"), (0.62, 0.74, "b")],
                         self._aligner.run_basic())

# ---------------------------------------------------------------------------


class TestJuliusAlign(unittest.TestCase):

    def setUp(self):
        self._modeldir = os.path.join(MODELDIR, "models-fra")
        self._aligner = JuliusAligner(self._modeldir)

    def test_some_missing_triphones(self):
        """The error message gives the entries added in the acoustic model."""
        os.mkdir(TEMP)
        try:
            with open(os.path.join(TEMP, "result.palign"), "w", encoding=sg.__encoding__) as fp:
                fp.write("Error: voca_load_htkdict: a-b+c is unknown\n")
                fp.write("Error: voca_load_htkdict: d-e+f is unknown\n")
            self._aligner.set_phones("a b")
            self._aligner.set_tokens("w1 w2")
            with mock.patch.object(JuliusAligner, "run_julius"), \
                    mock.patch.object(JuliusAligner, "add_tiedlist", return_value=["a-b+c"]):
                with self.assertRaises(Exception) as context:
                    self._aligner.run_alignment(os.path.join(TEMP, "audio.wav"), os.path.join(TEMP, "result"))
            self.assertIn("added in the acoustic model: a-b+c.", str(context.exception))
        finally:
            shutil.rmtree(TEMP)

# ---------------------------------------------------------------------------


class TestJuliusWithoutModel(FolderTestCase):
    """Test what does not depend on the content of the acoustic model."""

    def setUp(self):
        super(TestJuliusWithoutModel, self).setUp()
        self.aligner = JuliusAligner(self.folder)
        self.aligner.set_phones("a b")
        self.aligner.set_tokens("w1 w2")

    # -----------------------------------------------------------------------

    def test_ngram_length(self):
        """The language model has the given length."""
        self.aligner.set_outext("walign")
        self.write("sentence1: w1 w2\n", "result.walign")
        for n in (1, 2, 3):
            with self.subTest(n=n):
                with mock.patch.object(JuliusAligner, "run_julius"):
                    self.aligner.run_alignment(self.path_of("audio.wav"), self.path_of("result"), N=n)
                arpa = self.read("audio.arpa")
                self.assertEqual([True] * n + [False] * (3 - n),
                                 ["\\{:d}-grams".format(i) in arpa for i in (1, 2, 3)])

    # -----------------------------------------------------------------------

    def test_undecodable_message(self):
        """The error of the message of julius is raised as it is."""
        error = UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte")
        with mock.patch("sppas.src.annotations.Align.aligners.juliusalign.Popen") as popen, \
                mock.patch("sppas.src.annotations.Align.aligners.juliusalign.u", side_effect=error):
            popen.return_value.communicate.return_value = (b"\xff", None)
            with self.assertRaises(UnicodeDecodeError) as context:
                self.aligner.run_julius("audio.wav", self.path_of("audio"), self.path_of("result.palign"))
        self.assertIs(error, context.exception)

# ---------------------------------------------------------------------------


class TestHviteAlign(unittest.TestCase):

    def setUp(self):
        self._modeldir = os.path.join(MODELDIR, "models-fra")
        self._aligner = HviteAligner(self._modeldir)
        self._aligner.set_phones("a b")
        self._aligner.set_tokens("w1 w2")
        os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    def run_with_output(self, output, audio):
        """Run the aligner with a simulated HVite and return its arguments."""
        with mock.patch("sppas.src.annotations.Align.aligners.hvitealign.Popen") as popen:
            popen.return_value.communicate.return_value = (output, None)
            self._aligner.run_alignment(audio, os.path.join(TEMP, "result"))
            return shlex.split(popen.call_args[0][0])

    def test_command_failed(self):
        """The message of HVite is in the raised error."""
        with self.assertRaises(OSError) as context:
            self.run_with_output(b"ERROR [+1234] Unknown phone", os.path.join(TEMP, "audio.wav"))
        self.assertIn("ERROR [+1234] Unknown phone", str(context.exception))

    def test_no_result(self):
        """An IOError is raised if HVite only wrote the header."""
        with open(os.path.join(TEMP, "result.mlf"), "w", encoding=sg.__encoding__) as fp:
            fp.write("#!MLF!#\n")
        with self.assertRaises(IOError):
            self.run_with_output(b"No tokens survived", os.path.join(TEMP, "audio.wav"))

    def test_audio_filename_with_whitespace(self):
        """The name of the audio file is only one argument of the command."""
        os.mkdir(os.path.join(TEMP, "a folder"))
        audio = os.path.join(TEMP, "a folder", "audio.wav")
        with open(os.path.join(TEMP, "result.mlf"), "w", encoding=sg.__encoding__) as fp:
            fp.write("#!MLF!#\n.\n")
        self.assertEqual(audio, self.run_with_output(b"", audio)[-1])

# ---------------------------------------------------------------------------


class TestTrackNamesGenerator(unittest.TestCase):
    """Manage names of the files for a given track number."""

    def test_names(self):
        """Test all generators: audio, phones, tokens, align."""
        # audio
        self.assertEqual("track_000001.wav",
                         TrackNamesGenerator.audio_filename("", 1))
        # phones
        self.assertEqual("track_000001.phn",
                         TrackNamesGenerator.phones_filename("", 1))
        # tokens
        self.assertEqual("track_000001.tok",
                         TrackNamesGenerator.tokens_filename("", 1))
        # aligned file
        self.assertEqual("track_000001",
                         TrackNamesGenerator.align_filename("", 1))
        self.assertEqual("track_000001.palign",
                         TrackNamesGenerator.align_filename("", 1, "palign"))

# ---------------------------------------------------------------------------


class TestListOfTracks(unittest.TestCase):
    """Write track files."""

    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def test_read_write_interval(self):
        """Manage the file with a list of tracks (units, ipus...)."""
        units = [(1., 2.), (2., 3.), (3., 4.)]
        ListOfTracks.write(TEMP, units)
        read_units = ListOfTracks.read(TEMP)
        self.assertEqual(units, read_units)

        with self.assertRaises(IOError):
            ListOfTracks.read("toto")

    # -----------------------------------------------------------------------

    def test_read_write_point(self):
        units = [1, 2]
        ListOfTracks.write(TEMP, units)
        read_units = ListOfTracks.read(TEMP)
        self.assertEqual([(1.0, 2.0), (2.0, 3.0)], read_units)

# ---------------------------------------------------------------------------


class TestTracksWriter(unittest.TestCase):
    """Write track files."""

    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def test_write_tokens(self):
        """Write the tokenization of a track in a file."""
        # test to write an annotation with complex labels
        l1 = sppasLabel([sppasTag("option1"), sppasTag("alt1")])
        l2 = sppasLabel([sppasTag("option2"), sppasTag("alt2")])
        ann = sppasAnnotation(sppasLocation(sppasPoint(1)), [l1, l2])
        TracksWriter._write_tokens(ann, TEMP, 1)
        fn = os.path.join(TEMP, "track_000001.tok")
        self.assertTrue(os.path.exists(fn))
        with open(fn, "r", encoding=sg.__encoding__, newline="") as fp:
            lines = fp.readlines()
            fp.close()
        self.assertEqual(1, len(lines))
        self.assertEqual("{option1|alt1} {option2|alt2}", lines[0])

        # test to write an annotation with already serialized labels
        sentence = "A serialized list of {labels|tags}"
        ann = sppasAnnotation(
            sppasLocation(sppasPoint(1)),
            sppasLabel(sppasTag(sentence)))
        TracksWriter._write_tokens(ann, TEMP, 2)
        fn = os.path.join(TEMP, "track_000002.tok")
        self.assertTrue(os.path.exists(fn))
        with open(fn, "r", encoding=sg.__encoding__, newline="") as fp:
            lines = fp.readlines()
            fp.close()
        self.assertEqual(1, len(lines))
        self.assertEqual(sentence, lines[0])

    # -----------------------------------------------------------------------

    def test_write_phonemes(self):
        """Write the phonetization of a track in a file."""
        # test to write an annotation with complex labels
        l1 = sppasLabel([sppasTag("j"), sppasTag("S")])
        l2 = sppasLabel([sppasTag("e"), sppasTag("E")])
        ann = sppasAnnotation(sppasLocation(sppasPoint(1)), [l1, l2])
        TracksWriter._write_phonemes(ann, TEMP, 1)
        fn = os.path.join(TEMP, "track_000001.phn")
        self.assertTrue(os.path.exists(fn))
        with open(fn, "r", encoding=sg.__encoding__, newline="") as fp:
            lines = fp.readlines()
            fp.close()
        self.assertEqual(1, len(lines))
        self.assertEqual("{j|S} {e|E}", lines[0])

        # test to write an annotation with already serialized labels
        sentence = "A serialized list of {labels|tags}"
        ann = sppasAnnotation(
            sppasLocation(sppasPoint(1)),
            sppasLabel(sppasTag(sentence)))
        TracksWriter._write_phonemes(ann, TEMP, 2)
        fn = os.path.join(TEMP, "track_000002.phn")
        self.assertTrue(os.path.exists(fn))
        with open(fn, "r", encoding=sg.__encoding__, newline="") as fp:
            lines = fp.readlines()
            fp.close()
        self.assertEqual(1, len(lines))
        self.assertEqual(sentence, lines[0])

    # -----------------------------------------------------------------------

    def test_create_tok_tier(self):
        """Create a tier with tokens like 'w_1 w_2...w_n' from phonemes."""
        l1 = sppasLabel([sppasTag("j"), sppasTag("S")])
        l2 = sppasLabel([sppasTag("e"), sppasTag("E")])
        tier = sppasTier("phonemes")
        tier.create_annotation(sppasLocation(sppasPoint(1)),
                               [l1, l2])
        tier.create_annotation(sppasLocation(sppasPoint(2)),
                               sppasLabel(sppasTag("{j|S} {e|E}")))
        tok_tier = TracksWriter._create_tok_tier(tier)
        self.assertEqual(2, len(tok_tier))
        content_a1 = tok_tier[0].get_best_tag().get_content()
        self.assertEqual("w_1 w_2", content_a1)
        content_a2 = tok_tier[1].get_best_tag().get_content()
        self.assertEqual("w_1 w_2", content_a2)

    # -----------------------------------------------------------------------

    def test_write_text_tracks(self):
        """Write tokenization and phonetization into separated track files."""
        l1 = sppasLabel([sppasTag("j"), sppasTag("S")])
        l2 = sppasLabel([sppasTag("e"), sppasTag("E")])
        tier_phn = sppasTier("phonemes")
        tier_phn.create_annotation(sppasLocation(sppasPoint(1)),
                                   [l1, l2])
        tier_phn.create_annotation(sppasLocation(sppasPoint(2)),
                                   sppasLabel(sppasTag("j-e s-H-i")))
        tier_tok = sppasTier("tokens")
        tier_tok.create_annotation(sppasLocation(sppasPoint(1)),
                                   sppasLabel(sppasTag("j' ai")))
        tier_tok.create_annotation(sppasLocation(sppasPoint(2)),
                                   sppasLabel(sppasTag('je suis')))

        with self.assertRaises(SizeInputsError):
            TracksWriter._write_text_tracks(tier_phn, sppasTier('toto'), None, TEMP)

        dir_tracks = os.path.join(TEMP, "test_write_text_tracks_1")
        os.mkdir(dir_tracks)
        TracksWriter._write_text_tracks(tier_phn, None, None, dir_tracks)
        created_files = os.listdir(dir_tracks)
        self.assertEqual(4, len(created_files))
        lines = list()
        for fn in created_files:
            with open(os.path.join(dir_tracks, fn), "r", encoding=sg.__encoding__, newline="") as fp:
                new_lines = fp.readlines()
                fp.close()
            self.assertEqual(1, len(new_lines))
            lines.append(new_lines[0])
        self.assertTrue("w_1 w_2" in lines)
        self.assertTrue("{j|S} {e|E}" in lines)
        self.assertTrue("j-e s-H-i" in lines)

        dir_tracks = os.path.join(TEMP, "test_write_text_tracks_2")
        os.mkdir(dir_tracks)
        TracksWriter._write_text_tracks(tier_phn, tier_tok, None, dir_tracks)
        created_files = os.listdir(dir_tracks)
        self.assertEqual(4, len(created_files))
        lines = list()
        for fn in created_files:
            with open(os.path.join(dir_tracks, fn), "r", encoding=sg.__encoding__, newline="") as fp:
                new_lines = fp.readlines()
                fp.close()
            self.assertEqual(1, len(new_lines))
            lines.append(new_lines[0])
        self.assertTrue("j' ai" in lines)
        self.assertTrue("je suis" in lines)
        self.assertTrue("{j|S} {e|E}" in lines)
        self.assertTrue("j-e s-H-i" in lines)

    # -----------------------------------------------------------------------

    def test_write_text_tracks_rescued(self):
        """The message gives the number of tokens which are not matching."""
        location = sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.)))
        tiers = list()
        for content in ("a b", "w1 w2 w3", "r1 r2"):
            tier = sppasTier("tier")
            tier.create_annotation(location.copy(), sppasLabel(sppasTag(content)))
            tiers.append(tier)
        dir_tracks = os.path.join(TEMP, "test_write_text_tracks_3")
        os.mkdir(dir_tracks)
        msg = TracksWriter._write_text_tracks(tiers[0], tiers[1], tiers[2], dir_tracks)
        self.assertIn("rescued at interval 1.", msg)
        self.assertIn("phonetization is 2 in length", msg)
        self.assertIn("tokenization is 3.", msg)
        with open(TrackNamesGenerator.tokens_filename(dir_tracks, 1), "r", encoding=sg.__encoding__) as fp:
            self.assertEqual("r1 r2", fp.read().strip())

    # -----------------------------------------------------------------------

    def test_write_audio_tracks(self):
        """Write the first channel of an audio file into separated track files."""
        pass

    # -----------------------------------------------------------------------

    def test_write_tracks(self):
        """Main method to write tracks from the given data."""
        pass

# ---------------------------------------------------------------------------


class TestTracksReader(unittest.TestCase):
    """Read time-aligned track files."""

    def test_read_alternatives(self):
        """Read a track in which the aligner returned alternative tags."""
        # An aligner returns the alternatives of a track as they were given
        # to it, so with the "{|}" system, and it must not be a part of the
        # content of the tags.
        tier = sppasTier("TokensAlign")
        TracksReader()._add_aligned_track_into_tier(
            tier, [(0., 1., "{jamais|panais}", None)], 0., 1.)
        self.assertEqual(1, len(tier))

        labels = tier[0].get_labels()
        self.assertEqual(1, len(labels))
        self.assertEqual(2, len(labels[0]))
        self.assertEqual(["jamais", "panais"],
                         [tag.get_content() for tag, score in labels[0]])

        # An aligner scores a whole alternative, so its tags are equiprobable
        self.assertEqual("{jamais=0.5|panais=0.5}", aioutils.serialize_labels(labels))

    # -----------------------------------------------------------------------

    def test_read(self):
        tier_phn, tier_tok, tier_pron = TracksReader().read_aligned_tracks(DATA)
        self.assertEqual(36, len(tier_phn))
        self.assertEqual(12, len(tier_tok))
        self.assertEqual(12, len(tier_pron))

        self.assertEqual("dh", aioutils.serialize_labels(tier_phn[1].get_labels()))
        self.assertEqual("ax", aioutils.serialize_labels(tier_phn[2].get_labels()))
        self.assertEqual("f", aioutils.serialize_labels(tier_phn[3].get_labels()))
        self.assertEqual("l", aioutils.serialize_labels(tier_phn[4].get_labels()))
        self.assertEqual("ay", aioutils.serialize_labels(tier_phn[5].get_labels()))
        self.assertEqual("t", aioutils.serialize_labels(tier_phn[6].get_labels()))

        # The score of a time-aligned token is serialized with its content
        self.assertEqual("dh-ax=0.618", aioutils.serialize_labels(tier_pron[1].get_labels()))
        self.assertTrue("f-l-ay-t" in aioutils.serialize_labels(tier_pron[2].get_labels()))

# ---------------------------------------------------------------------------


class TestTracksReaderWriter(unittest.TestCase):
    """Read/Write track files."""

    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def test_init(self):
        with self.assertRaises(TypeError):
            TracksReaderWriter("")
        t1 = TracksReaderWriter(sppasMapping())
        t2 = TracksReaderWriter(None)

    # -----------------------------------------------------------------------

    def test_split_into_tracks_alternatives_with_scores(self):
        """Test the tracks of alternative tags having a score."""
        phon_tier = sppasTier("Phones")
        phon_tier.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
            [sppasLabel([sppasTag("D-@"), sppasTag("D-i:")], [0.5, 0.5]),
             sppasLabel(sppasTag("f-l-aI-t"), 0.8)])
        tok_tier = sppasTier("Tokens")
        tok_tier.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
            [sppasLabel([sppasTag("the"), sppasTag("a")], [0.5, 0.5]),
             sppasLabel(sppasTag("flight"))])

        t = TracksReaderWriter(sppasMapping())
        t.split_into_tracks(None, phon_tier, tok_tier, None, TEMP)

        # None of the aligners supports the score of a tag, so the tracks
        # are expected to be written without any of them.
        with open(os.path.join(TEMP, "track_000001.phn"), "r", encoding=sg.__encoding__, newline="") as fp:
            phonemes = fp.read()
        self.assertEqual("D-@|D-i: f-l-aI-t", phonemes)

        with open(os.path.join(TEMP, "track_000001.tok"), "r", encoding=sg.__encoding__, newline="") as fp:
            tokens = fp.read()
        self.assertEqual("{the|a} flight", tokens)

    # -----------------------------------------------------------------------

    def test_split_into_tracks_without_mapping(self):
        """Test to read and write tracks without mapping."""
        audio = os.path.join(DATA, "oriana1.wav")
        phon = os.path.join(DATA, "oriana1-phon.xra")
        token = os.path.join(DATA, "oriana1-token.xra")
        t = sppasXRA()
        t.read(phon)
        t.read(token)
        phn_tier = t.find('Phones')
        tok_tier = t.find('Tokens')

        trks = TracksReaderWriter(None)  # no mapping table
        temp = os.path.join(TEMP, "test_split1")
        os.mkdir(temp)

        trks.split_into_tracks(audio, phn_tier, tok_tier, None, temp)
        created_files = os.listdir(temp)
        self.assertEqual(22, len(created_files))   # 21 tracks + List

        # Tokenization of the 1st IPU
        with open(os.path.join(temp, "track_000002.tok"),
                  "r", encoding=sg.__encoding__, newline="") as fp:
            new_lines = fp.readlines()
            fp.close()
        self.assertEqual(1, len(new_lines))
        self.assertEqual("the flight was twelve hours long and "
                         "we really got bored",
                         new_lines[0])

        # Phonetization of the 1st IPU
        with open(os.path.join(temp, "track_000002.phn"),
                  "r", encoding=sg.__encoding__, newline="") as fp:
            new_lines = fp.readlines()
            fp.close()
        self.assertEqual(1, len(new_lines))
        self.assertEqual("D-@|D-i:|D-V "
                         "f-l-aI-t "
                         "w-@-z|w-V-z|w-O:-z|w-A-z "
                         "t-w-E-l-v "
                         "aU-3:r-z|aU-r\-z "
                         "l-O:-N "
                         "{-n-d|@-n-d "
                         "w-i: "
                         "r\-I-l-i:|r\-i:-l-i: "
                         "g-A-t "
                         "b-O:-r\-d",
                         new_lines[0])

    # -----------------------------------------------------------------------

    def test_split_into_tracks_with_mapping(self):
        """Test to read and write tracks with mapping."""
        audio = os.path.join(DATA, "oriana1.wav")
        phon = os.path.join(DATA, "oriana1-phon.xra")
        token = os.path.join(DATA, "oriana1-token.xra")
        t = sppasXRA()
        t.read(phon)
        t.read(token)
        phn_tier = t.find('Phones')
        tok_tier = t.find('Tokens')

        trks = TracksReaderWriter(sppasMapping(
            os.path.join(DATA, "monophones.repl")
        ))
        temp = os.path.join(TEMP, "test_split2")
        os.mkdir(temp)

        trks.split_into_tracks(audio, phn_tier, tok_tier, None, temp)
        created_files = os.listdir(temp)
        self.assertEqual(22, len(created_files))  # 21 tracks + List

        # Tokenization of the 1st IPU
        with open(os.path.join(temp, "track_000002.tok"),
                  "r", encoding=sg.__encoding__, newline="") as fp:
            new_lines = fp.readlines()
            fp.close()
        self.assertEqual(1, len(new_lines))
        self.assertEqual("the flight was twelve hours long and "
                         "we really got bored",
                         new_lines[0])

        # Phonetization of the 1st IPU
        with open(os.path.join(temp, "track_000002.phn"),
                  "r", encoding=sg.__encoding__, newline="") as fp:
            new_lines = fp.readlines()
            fp.close()
        self.assertEqual(1, len(new_lines))
        self.assertEqual("dh-ax|dh-iy|dh-ah "
                         "f-l-ay-t "
                         "w-ax-z|w-ah-z|w-ao-z|w-aa-z "
                         "t-w-eh-l-v "
                         "aw-er-z|aw-r-z "
                         "l-ao-ng "
                         "ae-n-d|ax-n-d "
                         "w-iy "
                         "r-ih-l-iy|r-iy-l-iy "
                         "g-aa-t "
                         "b-ao-r-d",
                         new_lines[0])

    # -----------------------------------------------------------------------

    def test_read_aligned_tracks(self):
        trks = TracksReaderWriter(sppasMapping(
            os.path.join(DATA, "monophones.repl")
        ))

        tier_phn, tier_tok, tier_pron = trks.read_aligned_tracks(DATA)
        self.assertEqual(36, len(tier_phn))
        self.assertEqual(12, len(tier_tok))
        self.assertEqual(12, len(tier_pron))

        self.assertEqual("D", aioutils.serialize_labels(tier_phn[1].get_labels()))
        self.assertEqual("@", aioutils.serialize_labels(tier_phn[2].get_labels()))
        self.assertEqual("f", aioutils.serialize_labels(tier_phn[3].get_labels()))
        self.assertEqual("l", aioutils.serialize_labels(tier_phn[4].get_labels()))
        self.assertEqual("aI", aioutils.serialize_labels(tier_phn[5].get_labels()))
        self.assertEqual("t", aioutils.serialize_labels(tier_phn[6].get_labels()))

        self.assertTrue(aioutils.serialize_labels(tier_pron[1].get_labels()).startswith("D-@"))
        ann = tier_pron[2]
        self.assertEqual("f-l-aI-t", aioutils.serialize_labels(ann.get_labels()))

# ---------------------------------------------------------------------------


class TestAlignInputs(FolderTestCase):

    def test_extension_in_upper_case(self):
        trs = sppasXRA()
        for name in ("Phones", "Tokens"):
            tier = trs.create_tier(name)
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
                                   sppasLabel(sppasTag("a")))
        for extension in (".xra", ".XRA", ".TextGrid", ".textgrid"):
            with self.subTest(extension=extension):
                filename = self.path_of("sample-phon" + extension)
                sppasTrsRW(filename).write(trs)
                audio, phones, _, tokens = sppasAlign().get_inputs([self.path_of("sample.WAV"), filename])
                self.assertEqual(self.path_of("sample.WAV"), audio)
                self.assertEqual("Phones", phones.get_name())
                self.assertEqual("Tokens", tokens.get_name())

# ---------------------------------------------------------------------------


class TestAlign(unittest.TestCase):
    """SPPAS Alignment."""

    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def test_init(self):
        model = os.path.join(paths.resources, "models", 'models-eng')
        model1 = os.path.join(paths.resources, "models", 'models-fra')
        s = sppasAlign()
        s.load_resources(model)
        s.load_resources(model, model1)
        # with self.assertRaises(IOError):
        #     s.load_resources("toto")

    # -----------------------------------------------------------------------

    def test_convert(self):
        model = os.path.join(paths.resources, "models", 'models-eng')
        audio = os.path.join(DATA, "oriana1.wav")
        phon = os.path.join(DATA, "oriana1-phon.xra")
        token = os.path.join(DATA, "oriana1-token.xra")
        t = sppasXRA()
        t.read(phon)
        t.read(token)
        phn_tier = t.find('Phones')
        tok_tier = t.find('Tokens')

        a = sppasAlign()
        a.load_resources(model)

        tier_phn, tier_tok, tier_pron = a.convert(phn_tier, tok_tier, None, audio, TEMP)

        self.assertEqual(123, len(tier_phn))
        self.assertEqual(39, len(tier_tok))
        self.assertEqual(39, len(tier_pron))

        self.assertEqual("D", aioutils.serialize_labels(tier_phn[1].get_labels()))
        self.assertEqual("@", aioutils.serialize_labels(tier_phn[2].get_labels()))
        self.assertEqual("f", aioutils.serialize_labels(tier_phn[3].get_labels()))
        self.assertEqual("l", aioutils.serialize_labels(tier_phn[4].get_labels()))
        self.assertEqual("aI", aioutils.serialize_labels(tier_phn[5].get_labels()))
        self.assertEqual("t", aioutils.serialize_labels(tier_phn[6].get_labels()))
        # The aligner selected the "@-n-d" variant of "and" among the others
        self.assertEqual("@", aioutils.serialize_labels(tier_phn[21].get_labels()))
        self.assertEqual("@-n-d=0.812", aioutils.serialize_labels(tier_pron[7].get_labels()))

    # -----------------------------------------------------------------------

    def convert_intervals(self, intervals, audio):
        """Return the tiers aligned with the basic aligner.

        :param intervals: (list) Tuples (start, end, number of tokens)
        :param audio: (str|None) Audio file name

        """
        phn_tier = sppasTier("Phones")
        tok_tier = sppasTier("Tokens")
        for start, end, nb_tokens in intervals:
            location = sppasLocation(sppasInterval(sppasPoint(start), sppasPoint(end)))
            phn_tier.create_annotation(location, [sppasLabel(sppasTag("D-@")) for i in range(nb_tokens)])
            tok_tier.create_annotation(location.copy(), [sppasLabel(sppasTag("the")) for i in range(nb_tokens)])

        a = sppasAlign()
        a.load_resources(os.path.join(paths.resources, "models", "models-eng"))
        a.set_aligner("basic")
        return a.convert(phn_tier, tok_tier, None, audio, TEMP)

    # -----------------------------------------------------------------------

    def test_convert_last_interval_without_audio(self):
        """Without audio, the last interval is aligned with its own duration."""
        tier_phn, tier_tok, tier_pron = self.convert_intervals([(0., 1., 2), (1., 3., 2)], None)
        self.assertEqual(8, len(tier_phn))
        self.assertEqual(4, len(tier_tok))
        self.assertEqual(4, len(tier_pron))
        ends = [ann.get_highest_localization().get_midpoint() for ann in tier_tok]
        for expected, end in zip((0.5, 1., 2., 3.), ends):
            self.assertAlmostEqual(expected, end, delta=0.011)

    # -----------------------------------------------------------------------

    def test_convert_too_many_phonemes(self):
        """Too many phonemes in an interval have no effect on the other ones."""
        for audio in (None, os.path.join(DATA, "oriana1.wav")):
            # 10 phonemes from 1 to 19 milliseconds: nothing is lost
            for duration in (0.01, 0.05, 0.09, 0.1, 0.104, 0.11, 0.15, 0.19):
                intervals = [(0., 1., 1), (1., 1. + duration, 5), (1. + duration, 2., 1)]
                tier_phn, tier_tok, tier_pron = self.convert_intervals(intervals, audio)
                self.assertEqual(2 + 10 + 2, len(tier_phn))
                self.assertEqual(1 + 5 + 1, len(tier_tok))
                self.assertEqual(1 + 5 + 1, len(tier_pron))
                for i in range(1, len(tier_phn)):
                    start = tier_phn[i].get_lowest_localization().get_midpoint()
                    end = tier_phn[i].get_highest_localization().get_midpoint()
                    previous_end = tier_phn[i - 1].get_highest_localization().get_midpoint()
                    self.assertAlmostEqual(previous_end, start, places=4)
                    self.assertGreaterEqual(end - start, 0.0009)

    # -----------------------------------------------------------------------

    def test_convert_radius(self):
        """The points of the phonemes shorter than 5 milliseconds have no radius."""
        for duration, radius in ((0.01, None), (0.049, None), (0.05, 0.005), (0.1, 0.005), (0.5, 0.005)):
            intervals = [(1., 1. + duration, 5), (1. + duration, 2., 1)]
            tier_phn, tier_tok, tier_pron = self.convert_intervals(intervals, None)
            self.assertEqual(10 + 2, len(tier_phn))
            self.assertEqual(radius, tier_phn[0].get_lowest_localization().get_radius())
            self.assertEqual(radius, tier_phn[0].get_highest_localization().get_radius())
            self.assertEqual(0.005, tier_phn[-1].get_lowest_localization().get_radius())

    # -----------------------------------------------------------------------

    def test_run_without_audio_then_with_audio(self):
        """The chosen aligner is used again after a file without audio."""
        phon = os.path.join(DATA, "oriana1-phon.xra")
        a = sppasAlign()
        a.load_resources(os.path.join(paths.resources, "models", "models-eng"))
        a.set_aligner("julius")
        self.assertEqual("basic", a.run([phon]).get_meta("aligner_name"))
        trs = a.run([phon, os.path.join(DATA, "oriana1.wav")])
        self.assertEqual("julius", trs.get_meta("aligner_name"))

    # -----------------------------------------------------------------------

    def test_convert_without_durations(self):
        """Without audio nor durations, each phoneme has its own duration."""
        # The 1st text is longer than 1 second, and the 2nd one is a silence
        phn_tier = sppasTier("Phones")
        tok_tier = sppasTier("Tokens")
        texts = (["D-I"] * 5, ["the"] * 5), (["sil"], ["#"]), (["D-I"] * 2, ["the"] * 2)
        for i, (phones, tokens) in enumerate(texts):
            location = sppasLocation(sppasPoint(i + 1))
            phn_tier.create_annotation(location, [sppasLabel(sppasTag(p)) for p in phones])
            tok_tier.create_annotation(location.copy(), [sppasLabel(sppasTag(t)) for t in tokens])

        a = sppasAlign()
        a.load_resources(os.path.join(paths.resources, "models", "models-eng"))
        tier_phn, tier_tok, tier_pron = a.convert(phn_tier, tok_tier, None, None, TEMP)

        # Nothing is lost
        self.assertEqual(10 + 1 + 4, len(tier_phn))
        self.assertEqual(5 + 1 + 2, len(tier_tok))
        self.assertEqual(5 + 1 + 2, len(tier_pron))

        # A phoneme is 0.12 seconds and a silence is 0.5 seconds
        self.assertEqual(1., tier_tok.get_first_point().get_midpoint())
        ends = [ann.get_highest_localization().get_midpoint() for ann in tier_tok]
        self.assertAlmostEqual(1. + 10 * 0.12, ends[4], delta=0.001)
        self.assertAlmostEqual(ends[4] + 0.5, ends[5], delta=0.001)
        self.assertAlmostEqual(ends[5] + 4 * 0.12, ends[7], delta=0.001)

        # Each text starts when the previous one ends
        starts = [ann.get_lowest_localization().get_midpoint() for ann in tier_tok]
        for i in range(1, len(starts)):
            self.assertAlmostEqual(ends[i - 1], starts[i], delta=0.001)

    # -----------------------------------------------------------------------

    def test_convert_julius_no_result(self):
        """An interval is not lost silently if Julius finds no alignment."""
        nb_tokens = 20
        phn_labels = [sppasLabel(sppasTag("D-@")) for i in range(nb_tokens)]
        tok_labels = [sppasLabel(sppasTag("the")) for i in range(nb_tokens)]
        location = sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.)))
        phn_tier = sppasTier("Phones")
        phn_tier.create_annotation(location, phn_labels)
        tok_tier = sppasTier("Tokens")
        tok_tier.create_annotation(location.copy(), tok_labels)

        a = sppasAlign()
        a.load_resources(os.path.join(paths.resources, "models", "models-eng"))
        a.set_aligner("julius")
        audio = os.path.join(DATA, "oriana1.wav")

        # The user is informed of the failure, and the interval is empty
        a.set_basic(False)
        with self.assertLogs(level="ERROR") as logs:
            tier_phn, tier_tok, tier_pron = a.convert(phn_tier, tok_tier, None, audio, TEMP)
        self.assertIn("Julius found no alignment", " ".join(logs.output))
        self.assertEqual(0, len([ann for ann in tier_tok if len(ann.get_labels()) > 0]))

        # The interval is rescued by the basic aligner
        a.set_basic(True)
        tier_phn, tier_tok, tier_pron = a.convert(phn_tier, tok_tier, None, audio, TEMP)
        self.assertEqual(nb_tokens * 2, len(tier_phn))
        self.assertEqual(nb_tokens, len(tier_tok))

    # -----------------------------------------------------------------------

    def test_samples_fra(self):
        """... Compare if the current result is the same as the existing one."""
        self.compare_samples("fra")

    # -----------------------------------------------------------------------
    #
    def test_samples_cat(self):
        """... Compare if the current result is the same as the existing one."""
        self.compare_samples("cat")

    # -----------------------------------------------------------------------

    def test_samples_cmn(self):
        """... Compare if the current result is the same as the existing one."""
        self.compare_samples("cmn")

    # -----------------------------------------------------------------------

    def test_samples_eng(self):
        """... Compare if the current result is the same as the existing one."""
        self.compare_samples("eng")

    # -----------------------------------------------------------------------
    # internal
    # -----------------------------------------------------------------------

    def compare_samples(self, lang):
        samples_folder = os.path.join(paths.samples, "samples-"+lang)

        # the place where are the existing results samples.
        expected_result_dir = os.path.join(paths.samples,
                                           "annotation-results",
                                           "samples-" + lang)

        # Create an Aligner for the given set of samples of the given language
        sa = sppasAlign()
        sa.load_resources(os.path.join(paths.resources, "models", "models-"+lang))
        self.compare_folders(samples_folder, expected_result_dir, sa)

    # -----------------------------------------------------------------------

    def compare_folders(self, samples_folder, expected_result_dir, sa):
        # Apply Alignment on each sample
        for filename in os.listdir(os.path.join(paths.samples, samples_folder)):
            if filename.endswith(".wav") is False:
                continue

            # Get the expected result
            expected_result_filename = os.path.join(
                expected_result_dir,
                filename[:-4] + "-palign.xra")
            if os.path.exists(expected_result_filename) is False:
                print("no existing alignment result {:s}".format(expected_result_filename))
                continue
            parser = sppasTrsRW(expected_result_filename)
            expected_result = parser.read()
            expected_tier_phones = expected_result.find('PhonAlign')
            if expected_tier_phones is None:
                print("malformed alignment result for:", filename)
                continue

            # Estimate a result and check if it's like expected.
            audio_file = os.path.join(paths.samples, samples_folder, filename)
            phn_file = os.path.join(expected_result_dir, filename.replace('.wav', '-phon.xra'))
            tok_file = os.path.join(expected_result_dir, filename.replace('.wav', '-token.xra'))
            result_file = os.path.join(paths.samples, samples_folder, filename.replace('.wav', '-palign.xra'))
            expected_result = sa.run([phn_file, audio_file, tok_file], result_file)
            print('Evaluate:', audio_file)

            self.compare_tiers(expected_tier_phones,
                               expected_result.find('PhonAlign'))

    # -----------------------------------------------------------------------

    def compare_tiers(self, expected, result):
        self.assertEqual(len(expected), len(result))
        for a1, a2 in zip(expected, result):
            self.assertEqual(a1.get_location(), a2.get_location())
            self.assertEqual(len(a1.get_labels()), len(a2.get_labels()))
            for l1, l2 in zip(a1.get_labels(), a2.get_labels()):
                self.assertEqual(l1, l2)
            for key in a1.get_meta_keys():
                if key != 'id':
                    self.assertEqual(a1.get_meta(key), a2.get_meta(key))
        for key in expected.get_meta_keys():
            if key != 'id':
                self.assertEqual(expected.get_meta(key), result.get_meta(key))

# ---------------------------------------------------------------------------


class TestAlternativesScoring(unittest.TestCase):
    """Score the alternative tags of the tokens with the aligned pronunciation."""

    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    @staticmethod
    def keyed_label(contents, key=None):
        """Return a label with a tag for each given content."""
        label = sppasLabel([sppasTag(c) for c in contents])
        if key is not None:
            label.set_key(key)
        return label

    @staticmethod
    def one_annotation(labels):
        """Return an annotation of a tier, located from 0. to 1. second."""
        tier = sppasTier("tier")
        return tier.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))), labels)

    # -----------------------------------------------------------------------

    def test_get_alternatives(self):
        """Collect the phonetizations of the alternatives of the tokens."""
        annotation = TestAlternativesScoring.one_annotation(
            [TestAlternativesScoring.keyed_label(["s-a~-z", "s-a~", "s-a~-t"], "w_2")])
        annotation.set_meta("phon-w_2-1", "s-a~-z|s-a~")
        annotation.set_meta("phon-w_2-2", "s-a~-t|s-a~")
        self.assertEqual([[["s-a~-z", "s-a~"], ["s-a~-t", "s-a~"]]],
                         TracksReaderWriter.get_alternatives(annotation))

        # A token without metadata or without a key has no phonetization
        annotation = TestAlternativesScoring.one_annotation(
            [TestAlternativesScoring.keyed_label(["b-O~"], "w_1")])
        self.assertEqual([[]], TracksReaderWriter.get_alternatives(annotation))
        annotation = TestAlternativesScoring.one_annotation(
            [TestAlternativesScoring.keyed_label(["b-O~"])])
        self.assertEqual([[]], TracksReaderWriter.get_alternatives(annotation))

    # -----------------------------------------------------------------------

    def test_score_token(self):
        """Score the tags of a token with the aligned pronunciation."""
        phonetizations = [["s-a~-z", "s-a~"], ["s-a~-t", "s-a~"]]

        # All the alternatives are kept. Only one of them has the aligned
        # pronunciation, so it gets the probability of the aligner to have
        # selected the right word: "1 - confidence" is divided by the 2
        # candidate pronunciations, because selecting the wrong variant of
        # "sans" is not an error on the word.
        tok_ann = TestAlternativesScoring.one_annotation(
            [TestAlternativesScoring.keyed_label(["sans", "cent"])])
        pron_ann = TestAlternativesScoring.one_annotation(
            [sppasLabel(sppasTag("s-a~-z"), 0.8)])
        TracksReaderWriter._score_token(tok_ann, pron_ann, phonetizations)
        label = tok_ann.get_labels()[0]
        self.assertEqual([("sans", 0.9), ("cent", 0.1)],
                         [(tag.get_content(), round(score, 6)) for tag, score in label])
        self.assertEqual("sans", label.get_best().get_content())

        # Homophones are equiprobable, so no word is selected among them
        tok_ann = TestAlternativesScoring.one_annotation(
            [TestAlternativesScoring.keyed_label(["sans", "cent"])])
        pron_ann = TestAlternativesScoring.one_annotation(
            [sppasLabel(sppasTag("s-a~"), 0.7)])
        TracksReaderWriter._score_token(tok_ann, pron_ann, phonetizations)
        self.assertEqual([("sans", 0.5), ("cent", 0.5)],
                         [(tag.get_content(), score)
                          for tag, score in tok_ann.get_labels()[0]])

        # A word the transcriber judged possible is never impossible: the
        # homophones share the probability, the other word gets the rest.
        tok_ann = TestAlternativesScoring.one_annotation(
            [TestAlternativesScoring.keyed_label(["sans", "cent", "bien"])])
        pron_ann = TestAlternativesScoring.one_annotation(
            [sppasLabel(sppasTag("s-a~"), 0.9)])
        TracksReaderWriter._score_token(
            tok_ann, pron_ann, phonetizations + [["b-j-e~"]])
        self.assertEqual([("sans", 0.483333), ("cent", 0.483333), ("bien", 0.033333)],
                         [(tag.get_content(), round(score, 6))
                          for tag, score in tok_ann.get_labels()[0]])

        # Without any confidence of the aligner, nothing can be departed:
        # the words are equiprobable.
        tok_ann = TestAlternativesScoring.one_annotation(
            [TestAlternativesScoring.keyed_label(["sans", "cent"])])
        pron_ann = TestAlternativesScoring.one_annotation(
            [sppasLabel(sppasTag("s-a~-z"))])
        TracksReaderWriter._score_token(tok_ann, pron_ann, phonetizations)
        self.assertEqual([("sans", 0.5), ("cent", 0.5)],
                         [(tag.get_content(), score)
                          for tag, score in tok_ann.get_labels()[0]])

    # -----------------------------------------------------------------------

    def test_score_token_weights(self):
        """Weight the words by their number of pronunciations."""
        # "sang" has a single pronunciation, "sans" and "cent" have two of
        # them, so they were giving only one chance out of two to "s-a~".
        tok_ann = TestAlternativesScoring.one_annotation(
            [TestAlternativesScoring.keyed_label(["sans", "cent", "sang"])])
        pron_ann = TestAlternativesScoring.one_annotation(
            [sppasLabel(sppasTag("s-a~"), 0.8)])
        TracksReaderWriter._score_token(
            tok_ann, pron_ann,
            [["s-a~-z", "s-a~"], ["s-a~-t", "s-a~"], ["s-a~"]])
        self.assertEqual([("sans", 0.25), ("cent", 0.25), ("sang", 0.5)],
                         [(tag.get_content(), round(score, 6))
                          for tag, score in tok_ann.get_labels()[0]])

    # -----------------------------------------------------------------------

    def test_score_token_guards(self):
        """Do not score the tags if the phonetizations can't be trusted."""
        # The aligned pronunciation is none of the phonetizations
        tok_ann = TestAlternativesScoring.one_annotation(
            [TestAlternativesScoring.keyed_label(["sans", "cent"])])
        pron_ann = TestAlternativesScoring.one_annotation(
            [sppasLabel(sppasTag("z-z-z"), 0.5)])
        TracksReaderWriter._score_token(tok_ann, pron_ann, [["s-a~-z"], ["s-a~-t"]])
        self.assertEqual([("sans", None), ("cent", None)],
                         [(tag.get_content(), score)
                          for tag, score in tok_ann.get_labels()[0]])

        # The number of tags is not the number of phonetizations
        tok_ann = TestAlternativesScoring.one_annotation(
            [TestAlternativesScoring.keyed_label(["sans"])])
        pron_ann = TestAlternativesScoring.one_annotation(
            [sppasLabel(sppasTag("s-a~-z"), 0.5)])
        TracksReaderWriter._score_token(tok_ann, pron_ann, [["s-a~-z"], ["s-a~-t"]])
        self.assertEqual([("sans", None)],
                         [(tag.get_content(), score)
                          for tag, score in tok_ann.get_labels()[0]])

    # -----------------------------------------------------------------------

    def test_score_alternatives(self):
        """Score the tokens of the tracks with their aligned pronunciation."""
        phon_tier = sppasTier("Phones")
        phon_ann = phon_tier.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
            [TestAlternativesScoring.keyed_label(["b-j-e~"], "w_1"),
             TestAlternativesScoring.keyed_label(["s-a~-z", "s-a~", "s-a~-t"], "w_2")])
        phon_ann.set_meta("phon-w_2-1", "s-a~-z|s-a~")
        phon_ann.set_meta("phon-w_2-2", "s-a~-t|s-a~")

        tok_tier = sppasTier("Tokens")
        tok_tier.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
            [TestAlternativesScoring.keyed_label(["bien"], "w_1"),
             TestAlternativesScoring.keyed_label(["sans", "cent"], "w_2")])

        t = TracksReaderWriter(sppasMapping())
        t.split_into_tracks(None, phon_tier, tok_tier, None, TEMP)

        # The tracks, as an aligner returned them: one annotation per token
        aligned_tok = sppasTier("TokensAlign")
        aligned_pron = sppasTier("PronTokAlign")
        for (begin, end), tokens, pron, score in (
                ((0., 0.5), ["bien"], "b-j-e~", 0.9),
                ((0.5, 1.), ["sans", "cent"], "s-a~-z", 0.812)):
            location = sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end)))
            aligned_tok.create_annotation(
                location, TestAlternativesScoring.keyed_label(tokens))
            aligned_pron.create_annotation(
                location.copy(), sppasLabel(sppasTag(pron), score))

        t._score_alternatives(TEMP, aligned_tok, aligned_pron)

        # The token without alternative is unchanged
        self.assertEqual("bien", aioutils.serialize_labels(aligned_tok[0].get_labels()))
        # A single word is matching the aligned pronunciation: it is THE word,
        # and the alternative it was chosen among is kept.
        self.assertEqual([("sans", 0.906), ("cent", 0.094)],
                         [(tag.get_content(), round(score, 6))
                          for tag, score in aligned_tok[1].get_labels()[0]])
        self.assertEqual("sans", aligned_tok[1].get_labels()[0].get_best().get_content())
