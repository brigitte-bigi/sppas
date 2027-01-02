# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_anonym.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the intervals which are selected by sppasAnonym().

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

import contextlib
import io
import math
import os
import struct
import sys
import unittest
import wave
from unittest.mock import patch

from audioopy.channel import Channel

from sppas.bin.anonymize import anonymize
from sppas.core.config import annots
from sppas.src.anndata import sppasCtrlVocab
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.Anonym.anonymaudio import ChannelAnonymizer
from sppas.src.annotations.Anonym.sppasanonym import sppasAnonym
from sppas.src.annotations.annotationsexc import BadInputError
from sppas.src.annotations.annotationsexc import EmptyInputError
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.imgdata import sppasCoords
from sppas.src.videodata import sppasVideoReader
from tests.resources.folder_case import FolderTestCase
from tests.videodata.test_video import create_video
from tests.videodata.test_video import frame_index

# ---------------------------------------------------------------------------


class TestChannelAnonymizer(unittest.TestCase):
    """Test the samples which replace the ones of the channel."""

    def test_same_format(self):
        """The samples are not converted if the channel has the same format."""
        anonymizer = ChannelAnonymizer(Channel(16000, 2, b"\x00\x00" * 100))
        self.assertIs(ChannelAnonymizer.HUM_SAMPLES, anonymizer._mm)

    # -----------------------------------------------------------------------

    def test_other_format(self):
        """The samples are converted to the sample width or the rate of the channel."""
        nb_samples = len(ChannelAnonymizer.HUM_SAMPLES)

        anonymizer = ChannelAnonymizer(Channel(16000, 4, b"\x00\x00\x00\x00" * 100))
        self.assertEqual(nb_samples, len(anonymizer._mm))
        self.assertGreater(max(anonymizer._mm), 32767)

        anonymizer = ChannelAnonymizer(Channel(32000, 2, b"\x00\x00" * 100))
        self.assertAlmostEqual(2 * nb_samples, len(anonymizer._mm), delta=2)

# ---------------------------------------------------------------------------


class TestAnonymIntervals(unittest.TestCase):
    """Test the selection of the intervals to be anonymized."""

    def setUp(self):
        self.tier = sppasTier("TokensAlign")
        for i, content in enumerate(("hello", "$Paul", "and", "$Mary")):
            self.tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i+1))),
                                        sppasLabel(sppasTag(content)))
        self.anonym = sppasAnonym()

    # -----------------------------------------------------------------------

    def __contents(self):
        """Return the content of the intervals which are selected."""
        tier = self.anonym.filter_intervals(self.tier)
        self.assertEqual("Buzzed", tier.get_name())
        return [ann.get_best_tag().get_content() for ann in tier]

    # -----------------------------------------------------------------------

    def test_default(self):
        """By default, the intervals with a tag containing $."""
        self.assertEqual(["$Paul", "$Mary"], self.__contents())

    # -----------------------------------------------------------------------

    def test_filters(self):
        self.anonym.set_buzz("$paul")
        expected = {
            "exact": list(),
            "iexact": ["$Paul"],
            "istartswith": ["$Paul"],
            "not_iexact": ["hello", "and", "$Mary"]
        }
        for name in expected:
            with self.subTest(name=name):
                self.anonym.set_filter(name)
                self.assertEqual(expected[name], self.__contents())

    # -----------------------------------------------------------------------

    def test_all_filters(self):
        """Each filter of the option is a function of the filters of a tier."""
        self.anonym.set_buzz("and")
        for name in sppasAnonym.FILTERS:
            with self.subTest(name=name):
                self.anonym.set_filter(name)
                self.assertEqual(name.startswith("not_"), "and" not in self.__contents())

        with self.assertRaises(KeyError):
            self.anonym.set_filter("equals")

    # -----------------------------------------------------------------------

    def test_labels(self):
        """An interval is selected if any of its labels is matching.

        It is not if it has no tag.

        """
        self.tier[0].set_labels([sppasLabel(sppasTag("hello")), sppasLabel(sppasTag("$Paul"))])
        self.tier[1].set_labels(sppasLabel(None))
        selected = self.anonym.filter_intervals(self.tier)
        self.assertEqual([0, 3], [ann.get_lowest_localization().get_midpoint() for ann in selected])

    # -----------------------------------------------------------------------

    def test_convert_tier(self):
        """The intervals of another tier which overlap the selected ones are anonymized."""
        other = sppasTier("Phonemes")
        for i, content in enumerate(("h", "e", "p", "o", "a", "n", "m", "E")):
            other.create_annotation(sppasLocation(sppasInterval(sppasPoint(i / 2), sppasPoint((i + 1) / 2))),
                                    sppasLabel(sppasTag(content)))
        result = self.anonym.convert_tier(other, self.anonym.filter_intervals(self.tier))
        self.assertEqual("Phonemes-buzz", result.get_name())
        self.assertEqual(["h", "e", "buzz", "buzz", "a", "n", "buzz", "buzz"],
                         [ann.get_best_tag().get_content() for ann in result])
        self.assertEqual("p", other[2].get_best_tag().get_content())

    # -----------------------------------------------------------------------

    def test_not_a_string(self):
        """Only a tier with strings can be filtered."""
        tier = sppasTier("Numbers")
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(0), sppasPoint(1))),
                               sppasLabel(sppasTag(3, tag_type="int")))
        with self.assertRaises(BadInputError):
            self.anonym.filter_intervals(tier)

# ---------------------------------------------------------------------------


class TestAnonymRun(FolderTestCase):
    """Test the anonymization of an annotated file, an audio and a video."""

    def setUp(self):
        super(TestAnonymRun, self).setUp()
        self.framerate = 16000
        self.anonym = sppasAnonym()
        self.output = self.path_of("result")

    # -----------------------------------------------------------------------

    def write_tokens(self, tokens, radius=None):
        """Write a file with a tier of time-aligned tokens, and return its name.

        :param tokens: (list) Begin, end and text of each token
        :param radius: (float) Radius of all the points
        :return: (str)

        """
        trs = sppasTranscription("trs")
        tier = trs.create_tier("TokensAlign")
        for begin, end, text in tokens:
            tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(begin, radius), sppasPoint(end, radius))),
                sppasLabel(sppasTag(text)))
        filename = self.path_of("speaker-palign.xra")
        sppasTrsRW(filename).write(trs)
        return filename

    # -----------------------------------------------------------------------

    def write_audio(self, samples):
        """Write an audio file with the given samples, and return its name."""
        filename = self.path_of("speaker.wav")
        with open(filename, "wb") as fd:
            with wave.open(fd, "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(self.framerate)
                audio.writeframes(struct.pack("<{:d}h".format(len(samples)), *samples))
        return filename

    # -----------------------------------------------------------------------

    def create_samples(self, duration):
        """Return the samples of a signal without any zero (list of int)."""
        return [int(5000. * math.sin(i * 0.3)) + 1 for i in range(int(duration * self.framerate))]

    # -----------------------------------------------------------------------

    @staticmethod
    def read_samples(filename):
        """Return the samples of an audio file (list of int)."""
        with open(filename, "rb") as fd:
            with wave.open(fd, "rb") as audio:
                frames = audio.readframes(audio.getnframes())
        return list(struct.unpack("<{:d}h".format(len(frames) // 2), frames))

    # -----------------------------------------------------------------------

    def test_audio_with_zeros(self):
        """The part of an interval without any signal is not changed."""
        samples = self.create_samples(3)
        samples[17600:19200] = [0] * 1600
        tokens = self.write_tokens([(0., 1., "hello"), (1., 2., "$Paul"), (2., 3., "and")])
        result = self.anonym.run([tokens, self.write_audio(samples)], self.output)
        anonymized = self.read_samples(result[2])
        self.assertEqual(len(samples), len(anonymized))
        self.assertEqual([0] * 1600, anonymized[17600:19200])
        self.assertNotEqual(samples[16000:17600], anonymized[16000:17600])

    # -----------------------------------------------------------------------

    def test_audio_until_the_end_of_intervals(self):
        """An interval is anonymized until its end, whatever its duration."""
        samples = self.create_samples(3)
        audio = self.write_audio(samples)
        for duration in (0.005, 0.01, 0.015, 1., 1.005):
            end = 1. + duration
            tokens = self.write_tokens([(0., 1., "hello"), (1., end, "$Paul"), (end, 3., "and")])
            result = self.anonym.run([tokens, audio], self.output)
            anonymized = self.read_samples(result[2])
            last = int(end * self.framerate)
            with self.subTest(duration=duration):
                self.assertEqual(samples[:16000], anonymized[:16000])
                self.assertEqual(samples[last:], anonymized[last:])
                # By chance, the value of some samples can be the same one
                first = max(16000, last - 160)
                same = [i for i in range(first, last) if samples[i] == anonymized[i]]
                self.assertLess(len(same), (last - first) // 10)

    # -----------------------------------------------------------------------

    def test_audio_of_adjacent_intervals(self):
        """The duration of the audio is not changed by the radius."""
        samples = self.create_samples(4)
        tokens = self.write_tokens([(0., 1., "hello"), (1., 2., "$Paul"), (2., 3., "$Smith"), (3., 4., "and")], 0.005)
        result = self.anonym.run([tokens, self.write_audio(samples)], self.output)
        anonymized = self.read_samples(result[2])
        self.assertEqual(len(samples), len(anonymized))
        self.assertEqual(samples[:15920], anonymized[:15920])
        self.assertEqual(samples[48080:], anonymized[48080:])

    # -----------------------------------------------------------------------

    def run_video(self, tokens):
        """Return the index of all the images, and of the ones in which a face is searched.

        The video has 100 images, 25 in a second. A face is at the top of each one.

        :param tokens: (str) Name of the annotated file
        :return: (tuple) two lists of int

        """
        searched = list()

        class FaceDetection:
            """Detect a face at the same place in all the images."""

            def image_face_detect(self, image):
                searched.append(frame_index(image))
                return [sppasCoords(40, 0, 30, 30)]

        video = self.path_of("speaker.mp4")
        create_video(video, 100)
        self.anonym._fd = FaceDetection()
        result = self.anonym.run([tokens, video], self.output)

        written = list()
        reader = sppasVideoReader()
        reader.open(result[1])
        for i in range(reader.get_nframes()):
            written.append(frame_index(reader.read_frame()))
        reader.close()
        return written, searched

    # -----------------------------------------------------------------------

    def test_video_of_adjacent_intervals(self):
        """Each image of the video is written only once."""
        tokens = self.write_tokens([(0., 1., "hello"), (1., 2., "$Paul"), (2., 3., "$Smith"), (3., 4., "and")], 0.05)
        written, searched = self.run_video(tokens)
        self.assertEqual(list(range(100)), written)
        self.assertEqual(list(range(23, 76)), searched)

    # -----------------------------------------------------------------------

    def test_interval_after_the_end_of_the_video(self):
        """The part of an interval after the end of the video is ignored."""
        tokens = self.write_tokens([(0., 3., "hello"), (3., 6., "$Paul"), (6., 7., "and"), (7., 8., "$Smith")])
        written, searched = self.run_video(tokens)
        self.assertEqual(list(range(100)), written)
        self.assertEqual(list(range(75, 100)), searched)

    # -----------------------------------------------------------------------

    def test_without_video(self):
        """The video is not anonymized if the mode is none."""
        self.anonym.set_video_mode("none")
        written = self.path_of("result.mp4")
        video = self.path_of("speaker.mp4")
        create_video(video, 10)
        self.anonym._fd = object()
        result = self.anonym.run([self.write_tokens([(0., 1., "$Paul")]), video], self.output)
        self.assertIsNone(result[1])
        self.assertFalse(os.path.exists(written))

    # -----------------------------------------------------------------------

    def test_output_names(self):
        """Each output file has an extension of its own format."""
        inputs = [self.write_tokens([(0., 1., "$Paul")]), self.write_audio(self.create_samples(1))]
        for output, annot, audio in (("one", "one.xra", "one.wav"),
                                     ("two.xra", "two.xra", "two.wav"),
                                     ("three.TextGrid", "three.TextGrid", "three.wav"),
                                     ("four.aiff", "four.xra", "four.aiff"),
                                     ("five.v2.xra", "five.v2.xra", "five.v2.wav")):
            with self.subTest(output=output):
                result = self.anonym.run(inputs, self.path_of(output))
                self.assertEqual([self.path_of(annot), None, self.path_of(audio)], result)
                self.assertTrue(os.path.exists(self.path_of(audio)))
                self.assertEqual(1, len(sppasTrsRW(self.path_of(annot)).read()[0]))

    # -----------------------------------------------------------------------

    def test_name_of_the_tier(self):
        """The name of the tier is not case-sensitive."""
        self.anonym.set_tiername("tokensalign")
        trs = self.anonym.run([self.write_tokens([(0., 1., "$Paul")])])[0]
        self.assertEqual("buzz", trs[0][0].get_best_tag().get_content())

    # -----------------------------------------------------------------------

    def test_tiers_without_buzz(self):
        """Nothing remains in the intervals of a tier which can't contain "buzz"."""
        filename = self.write_tokens([(0., 1., "hello"), (1., 2., "$Paul"), (2., 3., "and")])
        trs = sppasTrsRW(filename).read()
        vocab = sppasCtrlVocab("gestures")
        vocab.add(sppasTag("nod"))
        vocab.add(sppasTag("smile"))
        trs.add_ctrl_vocab(vocab)

        intensity = trs.create_tier("Intensity")
        gesture = trs.create_tier("Gesture", ctrl_vocab=vocab)
        pitch = trs.create_tier("Pitch")
        for i, text in enumerate(("nod", "smile", "nod")):
            location = sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1))))
            intensity.create_annotation(location, sppasLabel(sppasTag(i + 4, "int")))
            gesture.create_annotation(location.copy(), sppasLabel(sppasTag(text)))
        for time in (0.5, 1.2, 1.8, 2.5):
            pitch.create_annotation(sppasLocation(sppasPoint(time)), sppasLabel(sppasTag(100. + time, "float")))
        sppasTrsRW(filename).write(trs)

        result = self.anonym.run([filename], self.output)
        anonymized = sppasTrsRW(result[0]).read()
        for name, expected in (("TokensAlign", ["hello", "buzz", "and"]),
                               ("Intensity", [4, None, 6]),
                               ("Gesture", ["nod", None, "nod"]),
                               ("Pitch", [100.5, None, None, 102.5])):
            contents = list()
            for ann in anonymized.find(name + "-buzz"):
                tag = ann.get_best_tag() if ann.is_labelled() is True else None
                contents.append(tag.get_typed_content() if tag is not None else None)
            with self.subTest(name=name):
                self.assertEqual(expected, contents)

    # -----------------------------------------------------------------------

    def test_empty_tier(self):
        """The error is the one of an empty tier."""
        with self.assertRaises(EmptyInputError):
            self.anonym.run([self.write_tokens([])])

    # -----------------------------------------------------------------------

    def test_without_interval(self):
        """No file is created if nothing has to be anonymized, and the user is informed."""
        inputs = [self.write_tokens([(0., 1., "hello"), (1., 2., "Paul")]),
                  self.write_audio(self.create_samples(2))]
        files = sorted(os.listdir(self.folder))
        with patch.object(self.anonym.logfile, "print_message") as printed:
            with self.assertRaises(EmptyOutputError):
                self.anonym.run(inputs, self.output)
        self.assertEqual(files, sorted(os.listdir(self.folder)))
        self.assertEqual(1, printed.call_count)
        self.assertEqual(annots.warning, printed.call_args[1]["status"])

        # The other files of a batch processing are anonymized
        self.assertEqual([], self.anonym.run_for_batch_processing(inputs))
        self.assertEqual(files, sorted(os.listdir(self.folder)))

    # -----------------------------------------------------------------------

    def test_program_with_any_filename(self):
        """The name of the given files has no expected pattern, but the one of a folder has."""
        tokens = self.write_tokens([(0., 1., "hello"), (1., 2., "$Paul")])
        annot = self.path_of("interview.xra")
        os.rename(tokens, annot)
        audio = self.write_audio(self.create_samples(2))

        arguments = ["anonymize.py", "-i", annot, "-w", audio, "-o", self.output]
        with patch.object(sys, "argv", arguments):
            anonymize()
        trs = sppasTrsRW(self.output + ".xra").read()
        self.assertEqual(["hello", "buzz"], [ann.get_best_tag().get_content() for ann in trs[0]])
        self.assertTrue(os.path.exists(self.output + ".wav"))

        # The expected pattern is still required to search for the files
        files = sorted(os.listdir(self.folder))
        with patch.object(sys, "argv", ["anonymize.py", "-I", annot]):
            anonymize()
        self.assertEqual(files, sorted(os.listdir(self.folder)))
        os.rename(annot, tokens)
        with patch.object(sys, "argv", ["anonymize.py", "-I", tokens]):
            anonymize()
        self.assertTrue(os.path.exists(self.path_of("speaker-anonym.xra")))

    # -----------------------------------------------------------------------

    def test_help_of_the_program(self):
        """The extension of the audio file is explained."""
        printed = io.StringIO()
        with patch.object(sys, "argv", ["anonymize.py", "--help"]):
            with contextlib.redirect_stdout(printed):
                with self.assertRaises(SystemExit):
                    anonymize()
        self.assertEqual(1, printed.getvalue().count("Output audio file extension"))
        self.assertEqual(1, printed.getvalue().count("Output video file extension"))
