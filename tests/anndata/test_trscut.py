"""
:filename: tests.anndata.test_trscut.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Test of the script to extract a part of an annotated file.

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
import subprocess
import sys

import sppas
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(sppas.__file__)), "scripts", "trscut.py")

# ---------------------------------------------------------------------------


class TestTrsCut(FolderTestCase):
    """Launch the script, with an annotated file in a temporary folder."""

    def setUp(self):
        super().setUp()
        trs = sppasTranscription()
        tier = trs.create_tier("Tokens")
        for i, text in enumerate(("a", "b", "c", "d")):
            interval = sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1)))
            tier.create_annotation(sppasLocation(interval), sppasLabel(sppasTag(text)))
        sppasTrsRW(self.path_of("input.xra")).write(trs)

    # -----------------------------------------------------------------------

    def launch(self, start, delay):
        """Launch the script and return the begin, the end and the text of the annotations.

        :param start: (float) The time of the beginning
        :param delay: (float) The duration to extract

        """
        env = dict(os.environ, SPPAS=self.path_of("sppas"), PYTHONIOENCODING="utf-8")
        done = subprocess.run([sys.executable, SCRIPT, "-i", self.path_of("input.xra"), "-o",
                               self.path_of("output.xra"), "-s", str(start), "-d", str(delay)], env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")
        self.assertEqual(0, done.returncode, done.stderr)

        content = list()
        for ann in sppasTrsRW(self.path_of("output.xra")).read()[0]:
            content.append((ann.get_lowest_localization().get_midpoint(),
                            ann.get_highest_localization().get_midpoint(),
                            ann.get_best_tag().get_content()))
        return content

    # -----------------------------------------------------------------------

    def test_cut_at_the_bounds(self):
        """The given times are the ones of the bounds of the annotations."""
        self.assertEqual([(1., 2., "b"), (2., 3., "c")], self.launch(1., 2.))

    # -----------------------------------------------------------------------

    def test_cut_inside(self):
        """The given times are inside annotations: these ones are shortened."""
        self.assertEqual([(1.5, 2., "b"), (2., 3., "c"), (3., 3.5, "d")], self.launch(1.5, 2.))
