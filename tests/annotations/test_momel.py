# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_momel.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Momel automatic annotation.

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

    Copyright (C) 2026-2027  Brigitte Bigi, CNRS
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

import gettext
import math
import os
import shutil
import tempfile
import unittest
from unittest import mock

import sppas.bin.momel
from sppas.core.config import paths
from sppas.core.coreutils import info
from sppas.core.coreutils import IOExtensionError
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations import sppasParam
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.annotationsexc import NoTierInputError
from sppas.src.annotations.Momel.anchor import Anchor
from sppas.src.annotations.Momel.momel import Momel
from sppas.src.annotations.Momel.sppasmomel import sppasMomel
from sppas.src.wkps import sppasWkpRW

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
SAMPLE_HZ = os.path.join(DATA, "sample.hz")
SAMPLE_PITCHTIER = os.path.join(DATA, "sample.PitchTier")

# ---------------------------------------------------------------------------


class LogRecorder(object):
    """Store the messages of an annotation."""

    def __init__(self):
        self.messages = list()

    def print_message(self, message, *args, **kwargs):
        self.messages.append(message)

# ---------------------------------------------------------------------------


def create_contour(nb_values):
    """Return a pitch contour with one maximum every 0.6 second."""
    return [150. + (40. * math.sin(2. * math.pi * i / 60.)) for i in range(nb_values)]


def get_anchors(tier):
    """Return the time and the value of the anchors of a tier."""
    anchors = list()
    for ann in tier:
        anchors.append((ann.get_lowest_localization().get_midpoint(), ann.get_best_tag().get_typed_content()))

    return anchors

# ---------------------------------------------------------------------------


class TestMomel(unittest.TestCase):
    """Test of the class Momel."""

    @staticmethod
    def remove_glitches(values):
        momel = Momel()
        momel.set_pitch_array(values)
        momel.elim_glitch()

        return momel.hzptr

    # -----------------------------------------------------------------------

    def test_elim_glitch(self):
        # Only the value which is greater than both its neighbors is removed
        values = [100., 100., 150., 140., 130., 120., 110., 100., 100.]
        self.assertEqual([100., 100., 0., 140., 130., 120., 110., 100., 100.], self.remove_glitches(values))
        # The given values are not modified
        self.assertEqual([100., 100., 150., 140., 130., 120., 110., 100., 100.], values)

        self.assertEqual([100., 104., 100.], self.remove_glitches([100., 104., 100.]))

    # -----------------------------------------------------------------------

    def test_reduc_window(self):
        # The right part of the window includes its last frame: the target of
        # the last frame of the signal is the only one at right.
        momel = Momel()
        momel.set_pitch_array([100.] * 11)
        for i in range(11):
            momel.cib.append(Anchor())
        momel.cib[0].set(0., 100.)
        momel.cib[10].set(10., 150.)
        momel.reduc()
        self.assertEqual(2, sum(anchor.p for anchor in momel.cibred))

    # -----------------------------------------------------------------------

    def test_ceiling_lower_than_threshold(self):
        momel = Momel()
        momel.set_pitch_array([100.] * 11)
        momel.hzinf = 600
        momel.hzsup = 50
        with self.assertRaises(ValueError) as context:
            momel.cible()
        self.assertEqual("F0 ceiling < F0 threshold", str(context.exception))

    # -----------------------------------------------------------------------

    def test_anchors_are_inside_the_signal(self):
        # These parts of the sample are starting or ending by a voiced value
        pitch = sppasMomel.fix_pitch(SAMPLE_HZ)
        for start, end in ((636, 786), (1042, 1192), (1491, 1641), (273, 424), (441, 592), (1663, 1814)):
            part = pitch[start:end]
            self.assertTrue(part[0] > 0. or part[-1] > 0.)
            anchors = Momel().annotate(part)
            self.assertGreater(len(anchors), 0)
            for anchor in anchors:
                self.assertGreaterEqual(anchor.x, 0.)
                self.assertLessEqual(anchor.x, len(part) - 1)

# ---------------------------------------------------------------------------


class TestSppasMomel(unittest.TestCase):
    """Test of the annotation."""

    def setUp(self):
        self.log = LogRecorder()
        self.momel = sppasMomel()
        self.momel.logfile = self.log
        self.temp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def write_pitch_tier(self, points):
        """Write the given (time, value) into a PitchTier file."""
        trs = sppasTranscription()
        tier = trs.create_tier("PitchTier")
        for time, value in points:
            tier.create_annotation(sppasLocation(sppasPoint(time)), sppasLabel(sppasTag(value, "float")))
        filename = os.path.join(self.temp, "test.PitchTier")
        sppasTrsRW(filename).write(trs)

        return filename

    # -----------------------------------------------------------------------

    def test_fix_options(self):
        self.momel.fix_options({"win1": 40, "outputpattern": "-anchors"})
        self.assertEqual(40, self.momel.get_option("win1"))
        self.assertEqual("-anchors", self.momel.get_output_pattern())

    # -----------------------------------------------------------------------

    def test_time_of_anchors(self):
        # The time of a frame is its middle, like the one of the pitch values
        pitch_tier = sppasTrsRW(SAMPLE_HZ).read()[0]
        anchor = Anchor()
        anchor.set(15, 100.)
        anchors = get_anchors(sppasMomel.anchors_to_tier([anchor]))
        self.assertAlmostEqual(pitch_tier[15].get_lowest_localization().get_midpoint(), anchors[0][0], places=6)

        # The highest value of the contour is the one of the frame 15, and the
        # middle of this frame is at 0.155 second.
        anchors = get_anchors(self.momel.convert(create_contour(120)))
        self.assertAlmostEqual(0.155, anchors[0][0], delta=0.01)
        self.assertAlmostEqual(190., anchors[0][1], delta=5.)

    # -----------------------------------------------------------------------

    def test_last_ipu(self):
        # The first anchors of an IPU don't depend on the pause after it
        for contour in (create_contour(300), sppasMomel.fix_pitch(SAMPLE_HZ)[125:365]):
            expected = get_anchors(self.momel.convert(contour + ([0.] * 25)))
            anchors = get_anchors(self.momel.convert(contour))
            self.assertGreater(len(expected), 3)
            self.assertEqual(expected[:3], anchors[:3])

    # -----------------------------------------------------------------------

    def test_end_without_pitch(self):
        contour = create_contour(120)
        for nb_values in (0, 25, 26, 300):
            tier = self.momel.convert(contour + ([0.] * nb_values))
            self.assertGreater(len(tier), 0)
        self.assertEqual(0, len(self.momel.convert([0.] * 300)))
        self.assertEqual(0, len(self.momel.convert([])))
        self.assertEqual([], self.log.messages)

        # The message is still relevant if there are pitch values
        self.assertEqual(0, len(self.momel.convert([100., 110.])))
        self.assertEqual(1, len(self.log.messages))

    # -----------------------------------------------------------------------

    def test_pitch_tier_time(self):
        # The anchors don't depend on the gap between the points of the file
        expected = get_anchors(self.momel.convert([0.] * 100 + create_contour(400)))
        for gap in (0.00625, 0.01, 0.015, 0.02):
            points = list()
            for i in range(int(4. / gap)):
                points.append((1. + (i * gap), 150. + (40. * math.sin(2. * math.pi * i * gap / 0.6))))
            pitch = sppasMomel.fix_pitch(self.write_pitch_tier(points))
            anchors = get_anchors(self.momel.convert(pitch))
            self.assertEqual(len(expected), len(anchors), gap)
            for expected_anchor, anchor in zip(expected, anchors):
                self.assertAlmostEqual(expected_anchor[0], anchor[0], delta=0.02)
                self.assertAlmostEqual(expected_anchor[1], anchor[1], delta=3.)

    # -----------------------------------------------------------------------

    def test_pitch_tier_pauses(self):
        # There's no pitch in a pause, and the shorter gaps are interpolated
        points = [(0.5 + (i * 0.01), 100.) for i in range(20)]
        points.extend([(0.9 + (i * 0.01), 200.) for i in range(20)])
        points.extend([(1.4 + (i * 0.01), 100.) for i in range(20)])
        pitch = sppasMomel.fix_pitch(self.write_pitch_tier(points))
        self.assertEqual(160, len(pitch))
        self.assertEqual([0.] * 50, pitch[:50])
        self.assertNotIn(0., pitch[50:110])
        self.assertEqual([0.] * 30, pitch[110:140])
        self.assertNotIn(0., pitch[140:])

        # There's no anchor in the 6 pauses of the sample
        anchors = get_anchors(self.momel.convert(sppasMomel.fix_pitch(SAMPLE_PITCHTIER)))
        self.assertGreater(len(anchors), 0)
        for time, _ in anchors:
            self.assertFalse(5.3 < time < 6.3, time)

    # -----------------------------------------------------------------------

    def test_run(self):
        for filename in (SAMPLE_HZ, SAMPLE_PITCHTIER):
            output = self.momel.run([filename], os.path.join(self.temp, "test.xra"))
            tier = sppasTrsRW(output[0]).read().find("Momel")
            expected = self.momel.convert(sppasMomel.fix_pitch(filename))
            self.assertGreater(len(tier), 30)
            self.assertEqual(len(expected), len(tier))

    # -----------------------------------------------------------------------

    def test_run_without_anchor(self):
        filename = os.path.join(self.temp, "test.hz")
        with open(filename, "w") as fp:
            fp.write("0\n" * 300)
        self.assertEqual(0, len(self.momel.run([filename])[0]))

        # No file is created
        output = os.path.join(self.temp, "test-momel.xra")
        with self.assertRaises(EmptyOutputError):
            self.momel.run([filename], output)
        self.assertFalse(os.path.exists(output))

    # -----------------------------------------------------------------------

    def test_get_inputs(self):
        # The files with an unexpected extension are ignored
        audio = os.path.join(self.temp, "test.wav")
        self.assertEqual(sppasMomel.fix_pitch(SAMPLE_HZ), self.momel.get_inputs([audio, SAMPLE_HZ]))
        with self.assertRaises(IOExtensionError) as error:
            self.momel.run([audio])
        self.assertIn("test.wav", str(error.exception))

        # The pitch values can be in an .xra file
        filename = os.path.join(self.temp, "test.xra")
        sppasTrsRW(filename).write(sppasTrsRW(SAMPLE_HZ).read())
        self.assertEqual(sppasMomel.fix_pitch(SAMPLE_HZ), self.momel.get_inputs([filename]))

        # The annotated files without pitch values are ignored
        trs = sppasTranscription()
        trs.create_tier("Tokens")
        tokens = os.path.join(self.temp, "test-token.xra")
        sppasTrsRW(tokens).write(trs)
        self.assertEqual(sppasMomel.fix_pitch(SAMPLE_HZ), self.momel.get_inputs([tokens, SAMPLE_HZ]))
        with self.assertRaises(NoTierInputError):
            self.momel.get_inputs([tokens])

        # The case of the extension is ignored
        renamed = os.path.join(self.temp, "renamed.HZ")
        shutil.copy(SAMPLE_HZ, renamed)
        self.assertEqual(sppasMomel.fix_pitch(SAMPLE_HZ), self.momel.get_inputs([renamed]))

    # -----------------------------------------------------------------------

    def test_get_input_extensions(self):
        # There's no pitch value in a file with the intensity
        self.assertEqual([".PitchTier", ".hz"], sorted(sppasMomel.get_input_extensions()[0]))

    # -----------------------------------------------------------------------

    def test_option_elim_glitch(self):
        # The option is in the configuration file, like the other ones
        parameters = sppasParam(["momel.json"])
        step = parameters.activate_annotation("momel")
        self.assertIn("elim_glitch", [opt.get_key() for opt in parameters.get_options(step)])
        self.assertTrue(self.momel.get_option("elim_glitch"))

        parameters.set_option_value(step, "elim_glitch", "False")
        self.momel.fix_options(parameters.get_options(step))
        self.assertFalse(self.momel.get_option("elim_glitch"))

    # -----------------------------------------------------------------------

    def test_messages(self):
        # The messages are in the translated ones
        self.momel.run([SAMPLE_HZ])
        self.assertEqual([info(1320, "annotations").format(69)], self.log.messages)
        self.momel.convert([100., 110.])
        self.assertTrue(self.log.messages[1].startswith(info(1322, "annotations").format(0., 0.01, "")))
        # The time values are rounded to the millisecond
        self.assertIn("0.010", self.log.messages[1])

        locale = os.path.join(paths.sppas, "core", "locale")
        for lang in ("en", "fr"):
            translation = gettext.translation("annotations", locale, [lang])
            for msg_id in (":INFO 1320: ", ":INFO 1322: "):
                self.assertNotEqual(msg_id, translation.gettext(msg_id))

        # The text of the option is translated in French
        parameters = sppasParam(["momel.json"])
        for opt in parameters.get_options(parameters.activate_annotation("momel")):
            if opt.get_key() == "elim_glitch":
                self.assertNotEqual(opt.get_text(), translation.gettext(opt.get_text()))

    # -----------------------------------------------------------------------

    def test_script_with_workspace(self):
        filename = os.path.join(self.temp, "test.hz")
        shutil.copy(SAMPLE_HZ, filename)
        parameters = sppasParam(["momel.json"])
        parameters.add_to_workspace(filename)
        workspace = os.path.join(self.temp, "test.wjson")
        sppasWkpRW(workspace).write(parameters.get_workspace())

        with mock.patch("sys.argv", ["momel.py", "-W", workspace, "-e", ".xra"]):
            sppas.bin.momel.momel()
        self.assertTrue(os.path.exists(os.path.join(self.temp, "test-momel.xra")))

# ---------------------------------------------------------------------------


if __name__ == "__main__":
    unittest.main()
