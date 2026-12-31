# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_vowelfilter.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Test of VowelFilter auto annotation.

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

import os
import shutil
import tempfile
import unittest

from sppas.src.anndata import sppasAnnotation
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.annotationsexc import NoInputError
from sppas.src.annotations.VowelFilter import sppasVowelFilter
from sppas.src.annotations.VowelFilter import VowelClassifier

# ---------------------------------------------------------------------------


def create_location(begin, end, radius):
    """Return the location of an interval."""
    return sppasLocation(sppasInterval(sppasPoint(begin, radius), sppasPoint(end, radius)))

# ---------------------------------------------------------------------------


class TestVowelClassifier(unittest.TestCase):
    """Test of the class of a vowel."""

    def get_class(self, vowel_end, syllable_end, radius):
        """Return the class of a vowel, from its end and the one of its syllable."""
        syllables = sppasTier("SyllAlign")
        syllables.create_annotation(create_location(0.1, syllable_end, radius), sppasLabel(sppasTag("s-a")))

        label = sppasLabel(sppasTag(700, "int"))
        label.set_key("a")
        vowel = sppasAnnotation(create_location(0.2, vowel_end, 0.0005), label)

        return VowelClassifier(syllables).get_class(vowel)

    # -----------------------------------------------------------------------

    def test_position(self):
        self.assertEqual("a#", self.get_class(0.3, 0.3, 0.0005))
        self.assertEqual("aC", self.get_class(0.3, 0.4, 0.0005))

    # -----------------------------------------------------------------------

    def test_radius(self):
        # The ends are the same if they differ by less than their radius
        self.assertEqual("a#", self.get_class(0.3, 0.3004, 0.0005))
        self.assertEqual("a#", self.get_class(0.3, 0.2996, 0.0005))
        self.assertEqual("a#", self.get_class(0.3, 0.31, 0.02))
        self.assertEqual("aC", self.get_class(0.3, 0.31, 0.0005))

# ---------------------------------------------------------------------------


class TestSppasVowelFilter(unittest.TestCase):
    """Test of the annotation with files."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def write(self, extension, speaker="spk1", f1=(700, 701, 702), f2=(1300, 1301, 1302)):
        """Write a file with the F1 and F2 values of 3 vowels."""
        trs = sppasTranscription()
        for tier_name, values in (("F1-burg", f1), ("F2-burg", f2)):
            tier = trs.create_tier(tier_name)
            for i, phoneme in enumerate(("a", "i", "a")):
                label = sppasLabel(sppasTag(values[i], "int"))
                label.set_key(phoneme)
                tier.create_annotation(create_location(i * 0.1, i * 0.1 + 0.08, 0.0005), label)
        filename = os.path.join(self.temp, speaker + "-formants" + extension)
        sppasTrsRW(filename).write(trs)
        return filename

    # -----------------------------------------------------------------------

    def write_empty_syllables(self):
        """Write a file with a tier of syllables without any annotation."""
        trs = sppasTranscription()
        trs.create_tier("SyllAlign")
        filename = os.path.join(self.temp, "spk1-syll.xra")
        sppasTrsRW(filename).write(trs)
        return filename

    # -----------------------------------------------------------------------

    def test_with_phonemes(self):
        result = sppasVowelFilter().batch_processing([[self.write(".xra")]])
        self.assertEqual(1, len(result))
        trs = sppasTrsRW(result[0]).read()
        self.assertEqual(["a", "i", "a"], [ann.get_labels()[0].get_key() for ann in trs.find("F1vf-burg")])

    # -----------------------------------------------------------------------

    def test_without_phonemes(self):
        for extension in (".TextGrid", ".eaf", ".antx", ".csv"):
            filename = self.write(extension)
            with self.assertLogs(level="ERROR") as logs:
                with self.assertRaises(NoInputError):
                    sppasVowelFilter().run([filename])
            self.assertIn("No phoneme for the formant values of " + filename, logs.output[0])

            self.assertEqual([], sppasVowelFilter().batch_processing([[filename]]))
            os.remove(filename)
        self.assertEqual([], os.listdir(self.temp))

    # -----------------------------------------------------------------------

    def test_empty_syllables(self):
        # The other files are annotated, and the vowels of this one have no position
        inputs = [[self.write(".xra"), self.write_empty_syllables()], [self.write(".xra", "spk2")]]
        annotation = sppasVowelFilter()
        annotation.set_coda(True)
        with self.assertLogs(level="WARNING") as logs:
            result = annotation.batch_processing(inputs)
        self.assertEqual(["spk1-vfilter.xra", "spk2-vfilter.xra"], sorted(os.path.basename(name) for name in result))
        self.assertIn("The tier with time-aligned syllables is empty in " + inputs[0][1], logs.output[0])

    # -----------------------------------------------------------------------

    def test_without_values(self):
        filename = self.write(".xra", f1=(0, 0, 0), f2=(0, 0, 0))
        with self.assertRaises(EmptyOutputError):
            sppasVowelFilter().run([filename], os.path.join(self.temp, "spk1-vfilter"))
        self.assertEqual([], sppasVowelFilter().batch_processing([[filename]]))
        self.assertEqual(["spk1-formants.xra"], os.listdir(self.temp))

    # -----------------------------------------------------------------------

    def test_with_one_value(self):
        filename = self.write(".xra", f1=(0, 701, 0), f2=(0, 1301, 0))
        result = sppasVowelFilter().batch_processing([[filename]])
        self.assertEqual(1, len(result))
        self.assertEqual(1, len(sppasTrsRW(result[0]).read().find("F1vf-burg")))
