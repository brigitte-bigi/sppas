"""
:filename: tests.annotations.test_overlaps.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the Overlaps automatic annotation.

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

from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations import sppasParam
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.Overlaps import sppasOverActivity
from sppas.src.annotations.Overlaps.overspeech import OverActivity


class TestOverActivity(unittest.TestCase):

    def test_init(self):
        o = OverActivity()
        self.assertTrue(isinstance(o, OverActivity))
        self.assertEqual(0, len(o))

        with self.assertRaises(TypeError):
            OverActivity([1, 2, 3])

        o = OverActivity((sppasTag("#"), sppasTag("+")))
        self.assertEqual(2, len(o))

    def test_overlap_errors(self):
        o = OverActivity((sppasTag("#"), sppasTag("+")))

        # Expect two sppasTier instances
        with self.assertRaises(TypeError):
            o.overlaps(1, 2)

        # Expect two non-empty tiers
        t1 = sppasTier("t1")
        t2 = sppasTier("t2")
        with self.assertRaises(IOError):
            o.overlaps(t1, t2)

        # Expect two interval tiers
        t1.create_annotation(sppasLocation(sppasPoint(1)))
        t2.create_annotation(sppasLocation(sppasPoint(1)))
        with self.assertRaises(TypeError):
            o.overlaps(t1, t2)

        # Expect a single label in annotations
        t1 = sppasTier("t1")
        t2 = sppasTier("t2")
        t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(2))),
                             [sppasLabel(sppasTag("a")), sppasLabel(sppasTag("b"))])
        t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))
        with self.assertRaises(ValueError):
            o.overlaps(t1, t2)

    def test_overlap(self):
        o = OverActivity((sppasTag("#"), sppasTag("+")))
        t1 = sppasTier("t1")
        t2 = sppasTier("t2")
        t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(2))))
        t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))

        # ignore the non-labelled intervals
        tier = o.overlaps(t1, t2)
        self.assertEqual(0, len(tier))

        # normal situation: contains
        t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(2), sppasPoint(5))),
                             sppasLabel(sppasTag("speech")))
        t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(3), sppasPoint(4))),
                             sppasLabel(sppasTag("speech")))
        tier = o.overlaps(t1, t2)
        self.assertEqual(1, len(tier))
        self.assertEqual(sppasPoint(3), tier[0].get_lowest_localization())
        self.assertEqual(sppasPoint(4), tier[0].get_highest_localization())

        # normal situation: during
        t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(6), sppasPoint(7))),
                             sppasLabel(sppasTag("speech")))
        t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(5), sppasPoint(8))),
                             sppasLabel(sppasTag("speech")))
        tier = o.overlaps(t1, t2)
        self.assertEqual(2, len(tier))
        self.assertEqual(sppasPoint(6), tier[1].get_lowest_localization())
        self.assertEqual(sppasPoint(7), tier[1].get_highest_localization())

        # normal situation: overlaps
        t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(8), sppasPoint(10))),
                             sppasLabel(sppasTag("speech")))
        t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(9), sppasPoint(11))),
                             sppasLabel(sppasTag("speech")))
        tier = o.overlaps(t1, t2)
        self.assertEqual(3, len(tier))
        self.assertEqual(sppasPoint(9), tier[2].get_lowest_localization())
        self.assertEqual(sppasPoint(10), tier[2].get_highest_localization())

        # normal situation: overlapped by
        t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(12), sppasPoint(14))),
                             sppasLabel(sppasTag("laughter")))
        t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(11), sppasPoint(13))),
                             sppasLabel(sppasTag("laughter")))
        tier = o.overlaps(t1, t2)
        self.assertEqual(4, len(tier))
        self.assertEqual(sppasPoint(12), tier[3].get_lowest_localization())
        self.assertEqual(sppasPoint(13), tier[3].get_highest_localization())

        # normal situation: empty label overlapped
        t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(14), sppasPoint(15))),
                             sppasLabel(sppasTag("speech")))
        t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(14), sppasPoint(15))))
        tier = o.overlaps(t1, t2)
        self.assertEqual(4, len(tier))

# ---------------------------------------------------------------------------


class TestSppasOverActivity(unittest.TestCase):
    """Test of the annotation."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def write(self, name, contents, tag_type="str"):
        """Write a file with an interval of 1 second for each content."""
        trs = sppasTranscription()
        tier = trs.create_tier("Activity")
        for i, content in enumerate(contents):
            interval = sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1)))
            tier.create_annotation(sppasLocation(interval), sppasLabel(sppasTag(content, tag_type)))
        filename = os.path.join(self.temp, name)
        sppasTrsRW(filename).write(trs)
        return filename

    # -----------------------------------------------------------------------

    def overlaps(self, contents1, contents2, tag_type="str", ignore=None):
        """Return the time and the content of the overlaps of two files."""
        ann = sppasOverActivity()
        if ignore is not None:
            ann.set_out_items(ignore)
        spk1 = self.write("spk1-activity.xra", contents1, tag_type)
        spk2 = self.write("spk2-activity.xra", contents2, tag_type)
        trs = ann.run(([spk1], [spk2]))
        return [(a.get_lowest_localization().get_midpoint(), a.get_best_tag().get_typed_content()) for a in trs[0]]

    # -----------------------------------------------------------------------

    def test_typed_tags(self):
        # The default tags to be ignored are strings
        self.assertEqual([(0., 1), (2., 3)], self.overlaps([1, 2, 3], [1, 1, 3], "int"))
        self.assertEqual([(1., 2.5)], self.overlaps([1.5, 2.5], [1., 2.5], "float"))
        self.assertEqual([(0., True), (1., False)], self.overlaps([True, False], [True, False], "bool"))

        # The tags to be ignored are of the type of the tiers
        self.assertEqual([(2., 3)], self.overlaps([1, 2, 3], [1, 1, 3], "int", ignore="dummy, 1"))
        self.assertEqual([], self.overlaps([1.5, 2.5], [1., 2.5], "float", ignore="2.5"))
        self.assertEqual([(1., False)], self.overlaps([True, False], [True, False], "bool", ignore="true"))
        self.assertEqual([(0., True)], self.overlaps([True, False], [True, False], "bool", ignore="False"))

    # -----------------------------------------------------------------------

    def test_ignore_option(self):
        ann = sppasOverActivity()
        self.assertEqual("dummy, pause, noise", ann.get_option("ignore"))

        parameters = sppasParam(["overlaps.json"])
        step = parameters.activate_annotation("overlaps")
        parameters.set_option_value(step, "ignore", "silence, laugh")
        ann.fix_options(parameters.get_options(step))
        self.assertEqual("silence, laugh", ann.get_option("ignore"))

        ann.set_default_out_items()
        self.assertEqual("dummy, pause, noise", ann.get_option("ignore"))

        contents = ["speech", "silence", "pause"]
        self.assertEqual([(0., "speech"), (1., "silence")], self.overlaps(contents, contents))
        self.assertEqual([(0., "speech"), (2., "pause")], self.overlaps(contents, contents, ignore="silence"))

    # -----------------------------------------------------------------------

    def test_empty_tag(self):
        self.assertEqual([(1., "speech")], self.overlaps(["", "speech"], ["", "speech"]))

    # -----------------------------------------------------------------------

    def test_no_overlap(self):
        spk1 = self.write("spk1-activity.xra", ["speech", "laugh"])
        spk2 = self.write("spk2-activity.xra", ["laugh", "speech"])
        self.assertEqual(0, len(sppasOverActivity().run(([spk1], [spk2]))[0]))

        for extension in (".xra", ".TextGrid"):
            output = os.path.join(self.temp, "spk1-overlaps" + extension)
            with self.assertRaises(EmptyOutputError):
                sppasOverActivity().run(([spk1], [spk2]), output)
            self.assertFalse(os.path.exists(output))

        output = os.path.join(self.temp, "spk1-overlaps.xra")
        self.assertEqual([output], sppasOverActivity().run(([spk1], [spk1]), output))
        self.assertEqual(2, len(sppasTrsRW(output).read()[0]))
