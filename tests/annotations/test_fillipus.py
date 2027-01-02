# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_fillipus.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of FillIPUs automatic annotation.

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
from unittest import mock

import audioopy.aio
from audioopy.audioframes import AudioFrames
from audioopy.channel import Channel

from sppas.core.config import annots
from sppas.core.config import sg
from sppas.core.coreutils import info
from sppas.core.coreutils import sppasTrash
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.annotationsexc import NoTierInputError
from sppas.src.annotations.FillIPUs import FillIPUs
from sppas.src.annotations.FillIPUs import sppasFillIPUs
from sppas.src.utils.fileutils import sppasFileUtils
from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
TEMP = sppasFileUtils().set_random()

# ---------------------------------------------------------------------------


class TestFillIPUs(unittest.TestCase):
    """Test of the alignment of a transcription with the IPUs.

    """

    def setUp(self):
        os.mkdir(TEMP)
        # The files are not put into the trash of the user
        trash = os.path.join(TEMP, "trash")
        os.mkdir(trash)
        patcher = mock.patch("sppas.core.coreutils.trash.paths", mock.Mock(trash=trash))
        patcher.start()
        self.addCleanup(patcher.stop)

        self.audio = os.path.join(TEMP, "oriana1.wav")
        shutil.copy(os.path.join(DATA, "oriana1.wav"), self.audio)
        self.text = os.path.join(TEMP, "oriana1.txt")
        with open(self.text, "w", encoding=sg.__encoding__) as fp:
            fp.write("the flight\n")
        self.expected = os.path.join(TEMP, "oriana1.xra")

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def test_batch_processing(self):
        """The file with the IPUs is created if there is none."""
        ann = sppasFillIPUs()
        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio, self.text]))
        self.assertTrue(os.path.exists(self.expected))

    # -----------------------------------------------------------------------

    def test_batch_processing_existing_file(self):
        """An existing file is not annotated again: it can be manually checked."""
        ann = sppasFillIPUs()
        ann.run_for_batch_processing([self.audio, self.text])
        trs = sppasTrsRW(self.expected).read()
        trs[0].set_meta("checked", "yes")
        sppasTrsRW(self.expected).write(trs)

        self.assertEqual([], ann.run_for_batch_processing([self.audio, self.text]))
        self.assertEqual("yes", sppasTrsRW(self.expected).read()[0].get_meta("checked"))

    # -----------------------------------------------------------------------

    def test_batch_processing_existing_other_format(self):
        """An existing file in another format is converted."""
        ann = sppasFillIPUs()
        ann.run_for_batch_processing([self.audio, self.text])
        trs = sppasTrsRW(self.expected).read()
        trs[0].set_name("Checked")
        os.remove(self.expected)
        other = os.path.join(TEMP, "oriana1.TextGrid")
        sppasTrsRW(other).write(trs)

        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio, self.text]))
        self.assertTrue(os.path.exists(other))
        self.assertIsNotNone(sppasTrsRW(self.expected).read().find("Checked"))

    # -----------------------------------------------------------------------

    def test_batch_processing_existing_unreadable(self):
        """The annotation is performed, and the user is informed."""
        base_name = os.path.splitext(self.expected)[0]
        for ext in (".xra", ".TextGrid"):
            for content in ("", "This is not an annotated file"):
                with self.subTest(ext=ext, content=content):
                    existing = base_name + ext
                    with open(existing, "w", encoding=sg.__encoding__) as fp:
                        fp.write(content)

                    ann = sppasFillIPUs()
                    with mock.patch.object(ann.logfile, "print_message") as print_message:
                        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio, self.text]))
                    self.assertGreater(len(sppasTrsRW(self.expected).read()), 0)
                    print_message.assert_any_call(info(1314, "annotations").format(existing),
                                                  indent=2, status=annots.warning)

                    # The unreadable file of another format is not changed
                    if existing != self.expected:
                        with open(existing, "r", encoding=sg.__encoding__) as fp:
                            self.assertEqual(content, fp.read())
                        os.remove(existing)
                    os.remove(self.expected)

    # -----------------------------------------------------------------------

    def test_batch_processing_existing_readable_and_unreadable(self):
        """A readable file is never overridden, even if another one is unreadable."""
        base_name = os.path.splitext(self.expected)[0]
        for readable, unreadable in ((".xra", ".TextGrid"), (".TextGrid", ".xra")):
            with self.subTest(readable=readable):
                ann = sppasFillIPUs()
                ann.set_out_extension(readable, "ANNOT")
                checked = base_name + readable
                self.assertEqual([checked], ann.run_for_batch_processing([self.audio, self.text]))
                trs = sppasTrsRW(checked).read()
                trs[0].set_name("Checked")
                sppasTrsRW(checked).write(trs)
                with open(base_name + unreadable, "w", encoding=sg.__encoding__) as fp:
                    fp.write("This is not an annotated file")

                self.assertEqual([], ann.run_for_batch_processing([self.audio, self.text]))
                self.assertIsNotNone(sppasTrsRW(checked).read().find("Checked"))
                os.remove(checked)
                os.remove(base_name + unreadable)

    # -----------------------------------------------------------------------

    def test_batch_processing_two_readable(self):
        """The output file is not replaced by the conversion of another one."""
        base_name = os.path.splitext(self.expected)[0]
        ann = sppasFillIPUs()
        ann.set_out_extension(".TextGrid", "ANNOT")
        checked = base_name + ".TextGrid"
        ann.run_for_batch_processing([self.audio, self.text])
        trs = sppasTrsRW(checked).read()
        sppasTrsRW(self.expected).write(trs)
        trs[0].set_name("Checked")
        sppasTrsRW(checked).write(trs)

        self.assertEqual([], ann.run_for_batch_processing([self.audio, self.text]))
        self.assertIsNotNone(sppasTrsRW(checked).read().find("Checked"))
        self.assertTrue(sppasTrash().is_empty())

    # -----------------------------------------------------------------------

    def test_batch_processing_trash(self):
        """A replaced file is put into the trash."""
        ann = sppasFillIPUs()
        content = "This is not an annotated file"

        # The unreadable file is replaced by the result of the annotation
        with open(self.expected, "w", encoding=sg.__encoding__) as fp:
            fp.write(content)
        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio, self.text]))
        trash = sppasTrash().get_content()
        self.assertEqual([os.path.basename(self.expected)], [item["name"] for item in trash])
        self.assertEqual([len(content)], [item["size"] for item in trash])

        # The unreadable file is replaced by the conversion of a readable one
        trs = sppasTrsRW(self.expected).read()
        sppasTrsRW(os.path.splitext(self.expected)[0] + ".TextGrid").write(trs)
        with open(self.expected, "w", encoding=sg.__encoding__) as fp:
            fp.write(content)
        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio, self.text]))
        self.assertEqual([len(content)] * 2, [item["size"] for item in sppasTrash().get_content()])

    # -----------------------------------------------------------------------

    def test_run_not_matching(self):
        """There is no result if the IPUs can't match the transcription."""
        # Two sounding segments of 1 second, separated by a silence of 1 second
        audio = audioopy.aio.open(self.audio)
        channel = audio.get_channel(audio.extract_channel(0))
        audio.close()
        speech = channel.extract_fragment(2 * channel.get_framerate(), 3 * channel.get_framerate())
        speech = speech.get_frames(speech.get_nframes())
        silence = b"\x00" * len(speech)
        channel = Channel(channel.get_framerate(), channel.get_sampwidth(), silence.join([b"", speech, speech, b""]))

        ann = sppasFillIPUs()
        for content in ("#", "a", "a a a"):
            tier = sppasTier("RawTranscription")
            for i, unit in enumerate(content.split()):
                tier.create_annotation(sppasLocation(sppasPoint(i + 1)), sppasLabel(sppasTag(unit)))
            with self.subTest(content=content):
                self.assertIsNone(ann.convert(channel, tier))

        # Nothing is written
        with open(self.text, "w", encoding=sg.__encoding__) as fp:
            fp.write("#\n")
        self.assertEqual([], ann.run([self.audio, self.text], self.expected))
        self.assertFalse(os.path.exists(self.expected))

    # -----------------------------------------------------------------------

    def test_run_empty_transcription(self):
        """The error is the one of a missing transcription."""
        with open(self.text, "w", encoding=sg.__encoding__) as fp:
            fp.write("")
        with self.assertRaises(NoTierInputError):
            sppasFillIPUs().run([self.audio, self.text])

# ---------------------------------------------------------------------------


class TestFillIPUsInputs(FolderTestCase):
    """Test of the search for the input files."""

    def test_extension_in_upper_case(self):
        for audio_ext, text_ext in ((".wav", ".txt"), (".WAV", ".TXT"), (".Wav", ".Txt")):
            with self.subTest(audio_ext=audio_ext, text_ext=text_ext):
                audio = self.path_of("sample" + audio_ext)
                shutil.copy(os.path.join(DATA, "oriana1.wav"), audio)
                text = self.write("the flight\n", "sample" + text_ext)
                channel, tier = sppasFillIPUs().get_inputs([audio, text])
                self.assertEqual(16000, channel.get_framerate())
                self.assertIn("the flight", [ann.serialize_labels() for ann in tier])

# ---------------------------------------------------------------------------


class TestFillIPUsSearch(unittest.TestCase):
    """Test of the search for the parameters matching the units.

    """

    # The searches of these tests need less than 200 iterations
    MAX_SEARCHES = 1000

    def setUp(self):
        audio = audioopy.aio.open(os.path.join(DATA, "oriana1.wav"))
        self.channel = audio.get_channel(audio.extract_channel(0))
        audio.close()

    # -----------------------------------------------------------------------

    def get_low_channel(self):
        """Return the same channel but with a volume 20 times lower."""
        frames = AudioFrames(self.channel.get_frames(self.channel.get_nframes()), self.channel.get_sampwidth(), 1)
        return Channel(self.channel.get_framerate(), self.channel.get_sampwidth(), frames.mul(0.05))

    # -----------------------------------------------------------------------

    def search(self, channel, units):
        """Return the number of tracks, or fail if the search is endless."""
        filler = FillIPUs(channel, units)
        with mock.patch.object(filler, "get_tracks", wraps=filler.get_tracks,
                               side_effect=self.limited_side_effect()):
            return filler.fix_threshold_durations()

    # -----------------------------------------------------------------------

    def limited_side_effect(self):
        """Return a function which fails if it is called too many times."""
        searches = list()

        def count_searches(*args, **kwargs):
            searches.append(1)
            if len(searches) > TestFillIPUsSearch.MAX_SEARCHES:
                self.fail("The search is endless.")
            return mock.DEFAULT

        return count_searches

    # -----------------------------------------------------------------------

    def test_search_boundaries(self):
        """The first result is accepted if its silences are the expected ones."""
        # The units are matching the audio: the automatic threshold is kept
        filler = FillIPUs(self.channel, ["#", "a", "#", "b", "#", "c", "#"])
        threshold = filler.fix_threshold_vol()
        self.assertEqual(3, filler.fix_threshold_durations())
        self.assertEqual(threshold, filler.get_vol_threshold())

        # The audio ends during the last IPU: the final silence is searched
        tracks = filler.get_tracks()
        end = (tracks[-1][0] + tracks[-1][1]) // 2
        channel = self.channel.extract_fragment(0, end)
        filler = FillIPUs(channel, ["#", "a", "#", "b", "#", "c", "#"])
        threshold = filler.fix_threshold_vol()
        self.assertEqual(3, filler.fix_threshold_durations())
        self.assertNotEqual(threshold, filler.get_vol_threshold())

        # The same audio, but the final silence is not expected
        filler = FillIPUs(channel, ["#", "a", "#", "b", "#", "c"])
        self.assertEqual(3, filler.fix_threshold_durations())
        self.assertEqual(threshold, filler.get_vol_threshold())

    # -----------------------------------------------------------------------

    def test_search_low_volume(self):
        """The search ends if the volume is very low."""
        channel = self.get_low_channel()
        for nb_units in (3, 5, 8):
            self.assertEqual(nb_units, self.search(channel, ["a"] * nb_units))
        # There are not so many IPUs in this audio
        self.assertLess(self.search(channel, ["a"] * 30), 30)

    # -----------------------------------------------------------------------

    def test_search_nothing_to_fill(self):
        """The search ends if there are only silences in the transcription."""
        self.assertGreater(self.search(self.channel, ["#"]), 0)
