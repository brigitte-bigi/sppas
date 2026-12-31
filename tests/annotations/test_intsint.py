# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_intsint.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of INTSINT automatic annotation.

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

    Copyright (C) 2011-2026  Brigitte Bigi, CNRS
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
import os
import shutil
import tempfile
import unittest

from sppas.core.coreutils import IOExtensionError
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.annotationsexc import EmptyInputError
from sppas.src.annotations.annotationsexc import NoTierInputError
from sppas.src.annotations.Intsint import Intsint
from sppas.src.annotations.Intsint import sppasIntsint
from sppas.src.annotations.Intsint.intsint import octave

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestIntsint(unittest.TestCase):
    """Test of the class Intsint."""

    def setUp(self):
        self.anchors = [(0.1, 240), (0.4, 340), (0.6, 240), (0.7, 286)]

    def test_intsint(self):
        result = Intsint().annotate(self.anchors)
        self.assertEqual(len(self.anchors), len(result))
        self.assertEqual(['M', 'T', 'L', 'H'], result)

        with self.assertRaises(IOError):
            Intsint().annotate([(0.1, 240)])

    # -----------------------------------------------------------------------

    def test_recode(self):
        # The limits of the key and of the range are both evaluated
        intsint = Intsint()
        evaluated = list()
        intsint.optimise = lambda mid, _range: evaluated.append((mid, _range))
        intsint.init(self.anchors)
        intsint.recode()

        keys = sorted(set([mid for mid, _ in evaluated]))
        self.assertEqual(101, len(keys))
        self.assertAlmostEqual(octave(224), keys[0])
        self.assertAlmostEqual(octave(324), keys[-1])

        ranges = sorted(set([_range for _, _range in evaluated]))
        self.assertEqual(21, len(ranges))
        self.assertAlmostEqual(0.5, ranges[0])
        self.assertAlmostEqual(2.5, ranges[-1])

# ---------------------------------------------------------------------------


class TestSppasIntsint(unittest.TestCase):
    """Test of the annotation."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.anchors = [(0.1, 240.), (0.4, 340.), (0.6, 240.), (0.7, 286.)]

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def write_anchors(self, anchors, name="Momel"):
        """Write the given (time, value) into a file."""
        trs = sppasTranscription()
        tier = trs.create_tier(name)
        for time, value in anchors:
            tier.create_annotation(sppasLocation(sppasPoint(time, 0.005)), sppasLabel(sppasTag(value, "float")))
        filename = os.path.join(self.temp, "test-momel.xra")
        sppasTrsRW(filename).write(trs)

        return filename

    # -----------------------------------------------------------------------

    def test_run(self):
        filename = self.write_anchors(self.anchors)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            trs = sppasIntsint().run([filename])
        # Nothing is printed
        self.assertEqual("", output.getvalue())

        tier = trs.find("INTSINT")
        self.assertEqual(["M", "T", "L", "H"], [ann.get_best_tag().get_content() for ann in tier])
        self.assertEqual([0.1, 0.4, 0.6, 0.7], [ann.get_lowest_localization().get_midpoint() for ann in tier])

    # -----------------------------------------------------------------------

    def test_invalid_input(self):
        with self.assertRaises(EmptyInputError):
            sppasIntsint().run([self.write_anchors(list())])
        with self.assertRaises(NoTierInputError):
            sppasIntsint().run([self.write_anchors(self.anchors, "Syllables")])

    # -----------------------------------------------------------------------

    def test_get_inputs(self):
        # The files with an unexpected extension are ignored
        audio = os.path.join(self.temp, "test.wav")
        filename = self.write_anchors(self.anchors)
        self.assertEqual(4, len(sppasIntsint().get_inputs([audio, filename])))
        with self.assertRaises(IOExtensionError) as error:
            sppasIntsint().run([audio])
        self.assertIn("test.wav", str(error.exception))

        # The case of the extension is ignored
        renamed = os.path.join(self.temp, "renamed.XRA")
        shutil.copy(filename, renamed)
        self.assertEqual(4, len(sppasIntsint().get_inputs([renamed])))

    # -----------------------------------------------------------------------

    def test_input_with_pitch_values(self):
        # The .hz files contain the pitch values, never the anchors
        self.assertNotIn(".hz", sppasIntsint.get_input_extensions()[0])
        self.assertIn(".PitchTier", sppasIntsint.get_input_extensions()[0])
        filename = os.path.join(DATA, "sample.hz")
        with self.assertRaises(NoTierInputError):
            sppasIntsint().run([filename])

        # Any tier with pitch values is accepted in another file format
        for name in ("Momel", "PitchTier", "PitchHz"):
            tier = sppasIntsint().run([self.write_anchors(self.anchors, name)]).find("INTSINT")
            self.assertEqual(["M", "T", "L", "H"], [ann.get_best_tag().get_content() for ann in tier])

    # -----------------------------------------------------------------------

    def test_pitch_tier(self):
        # There's no tier name in a PitchTier file
        trs = sppasTrsRW(self.write_anchors(self.anchors)).read()
        filename = os.path.join(self.temp, "test-momel.PitchTier")
        sppasTrsRW(filename).write(trs)
        tier = sppasIntsint().run([filename]).find("INTSINT")
        self.assertEqual(["M", "T", "L", "H"], [ann.get_best_tag().get_content() for ann in tier])

# ---------------------------------------------------------------------------


if __name__ == "__main__":
    unittest.main()

