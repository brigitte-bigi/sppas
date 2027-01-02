# -*- coding: utf8 -*-
"""
:filename: tests.annotations.test_activity.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Activity automatic annotation.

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

import os

from sppas.core.config import symbols
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW

from sppas.src.annotations.Activity.activity import Activity
from sppas.src.annotations.Activity.sppasactivity import sppasActivity

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------


class TestActivity(FolderTestCase):

    def activities(self, labels, extension=".xra"):
        """Return the activities of a file with aligned tokens.

        :param labels: (list of sppasLabel) The label of each token, which lasts 1 second
        :param extension: (str) Extension of the file with the tokens
        :return: (list of tuple) Begin, end and name of each activity

        """
        trs = sppasTranscription()
        tier = trs.create_tier("TokensAlign")
        for i, label in enumerate(labels):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(i + 1.))), label)
        input_file = self.path_of("sample-palign" + extension)
        sppasTrsRW(input_file).write(trs)

        created = sppasActivity().batch_processing([input_file])
        self.assertEqual([self.path_of("sample-activity.xra")], created)
        result = sppasTrsRW(created[0]).read().find("Activity")
        os.remove(created[0])

        return [(ann.get_lowest_localization().get_midpoint(), ann.get_highest_localization().get_midpoint(),
                 ann.get_best_tag().get_content()) for ann in result]

    # -----------------------------------------------------------------------

    def test_create(self):

        # create an instance with the default symbols
        a = Activity()
        for s in symbols.all:
            self.assertTrue(s in a)
        self.assertTrue(symbols.unk in a)
        self.assertEqual(len(a), len(symbols.all))

        # try to add again the same symbols - they won't
        for s in symbols.all:
            a.append_activity(s, symbols.all[s])
        self.assertEqual(len(a), len(symbols.all))

    # -----------------------------------------------------------------------

    def test_extension_in_upper_case(self):
        for extension in (".XRA", ".TextGrid", ".textgrid"):
            with self.subTest(extension=extension):
                self.assertEqual([(0., 1., "speech")], self.activities([sppasLabel(sppasTag("a"))], extension))

    # -----------------------------------------------------------------------

    def test_get_tier(self):
        a = Activity()
        trs = sppasTranscription()

        # Test with an empty Tokens tier
        tier = trs.create_tier('TokensAlign')
        tmin = trs.get_min_loc()
        tmax = trs.get_max_loc()

        tier = a.get_tier(tier, tmin, tmax)
        self.assertEqual(len(tier), 0)

        # now, test with a real TokensTier
        # ...

    # -----------------------------------------------------------------------

    def test_empty_interval(self):
        """An empty interval has no activity, whatever the format of the file."""
        labels = [sppasLabel(sppasTag(text)) for text in ("#", "le", "", "chat", "#")]
        expected = [(0., 1., "silence"), (1., 2., "speech"), (3., 4., "speech"), (4., 5., "silence")]
        for extension in (".xra", ".TextGrid", ".eaf", ".csv", ".antx"):
            with self.subTest(extension=extension):
                self.assertEqual(expected, self.activities(labels, extension))

        # An interval without label is the same as an empty one
        labels[2] = None
        for extension in (".xra", ".eaf"):
            with self.subTest(extension=extension, label=None):
                self.assertEqual(expected, self.activities(labels, extension))

    # -----------------------------------------------------------------------

    def test_score(self):
        """The activity of a token does not depend on its score nor on its alternatives."""
        for token, activity in (("#", "silence"), ("+", "pause"), ("*", "noise"), ("@", "laugh")):
            for label in (sppasLabel(sppasTag(token), 0.8),
                          sppasLabel([sppasTag(token), sppasTag("le")], [0.8, 0.2])):
                with self.subTest(token=token, nb_tags=len(label)):
                    self.assertEqual([(0., 1., activity), (1., 2., "speech")],
                                     self.activities([label, sppasLabel(sppasTag("chat"), 0.8)]))

    # -----------------------------------------------------------------------

    def test_holes(self):
        """There is no activity in the holes, at the beginning, between the tokens nor at the end."""
        tier = sppasTier("TokensAlign")
        for begin, end, text in ((1., 2., "le"), (3., 4., "chat"), (4., 5., "#")):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                                   sppasLabel(sppasTag(text)))

        activity, duration = sppasActivity().convert(tier, sppasPoint(0.), sppasPoint(6.))
        for result in (activity, duration):
            self.assertEqual([(1., 2.), (3., 4.), (4., 5.)],
                             [(ann.get_lowest_localization().get_midpoint(),
                               ann.get_highest_localization().get_midpoint()) for ann in result])
        self.assertEqual(["speech", "speech", "silence"], [ann.get_best_tag().get_content() for ann in activity])

    # -----------------------------------------------------------------------

    def test_only_an_empty_interval(self):
        """There is no activity if the only interval is empty."""
        self.assertEqual([], self.activities([None]))
        self.assertEqual([], self.activities([sppasLabel(sppasTag(""))]))
