# -*- coding: UTF-8 -*-
"""
:filename: tests.analysis.test_bin_stats.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Test of the script to estimate statistics from terminal.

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

import csv
import io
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

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(sppas.__file__)), "bin", "stats.py")
TIER = "Tokens Align"

# ---------------------------------------------------------------------------


class TestBinStats(FolderTestCase):
    """Launch the script, with annotated files in a temporary folder."""

    def setUp(self):
        super().setUp()
        self.first = self.write_tier("first.xra", (("a", 1, 2), ("b", 3, 5), ("a", 6, 9)))
        self.second = self.write_tier("second.xra", (("a", 1, 2), ("c", 3, 5)))

    # -----------------------------------------------------------------------

    def write_tier(self, name, content):
        """Write a file with a tier, and return its name with its path.

        :param name: (str) The name of the file
        :param content: (tuple) The text, the start and the end of the annotations

        """
        trs = sppasTranscription()
        tier = trs.create_tier(TIER)
        for text, start, end in content:
            interval = sppasInterval(sppasPoint(float(start), 0.1), sppasPoint(float(end), 0.1))
            tier.create_annotation(sppasLocation(interval), sppasLabel(sppasTag(text)))
        sppasTrsRW(self.path_of(name)).write(trs)

        return self.path_of(name)

    # -----------------------------------------------------------------------

    def launch(self, *args, expected_code=0):
        """Launch the script, and return the process once it is finished.

        :param args: (str) The arguments of the script
        :param expected_code: (int) The exit code of the script

        """
        env = dict(os.environ, SPPAS=self.path_of("sppas"), PYTHONIOENCODING="utf-8")
        done = subprocess.run([sys.executable, SCRIPT] + list(args), env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")
        self.assertEqual(expected_code, done.returncode, done.stderr)

        return done

    # -----------------------------------------------------------------------

    def rows(self, *args):
        """Return the rows the script writes in a file, without the one of the titles."""
        self.launch("-t", TIER, "-o", self.path_of("output.csv"), *args)
        return self.written_rows()[1:]

    # -----------------------------------------------------------------------

    def written_rows(self):
        """Return all the rows of the file the script wrote."""
        return list(csv.reader(io.StringIO(self.read("output.csv"))))

    # -----------------------------------------------------------------------

    def test_summary(self):
        """The annotations of all the files are together."""
        printed = self.launch("-i", self.first, "-i", self.second, "-t", TIER).stdout
        self.assertTrue(printed.endswith(
            "Tag,Occurrences,Total durations,Mean durations,Median durations,Std dev. durations\n"
            "a,3,5.0000,1.6667,1.0000,0.9428\n"
            "b,1,2.0000,2.0000,2.0000,0.0000\n"
            "c,1,2.0000,2.0000,2.0000,0.0000\n"), printed)

    # -----------------------------------------------------------------------

    def test_each_file(self):
        """Each statistic has one column for each file."""
        expected = {
            "1": [["a", "2", "1"], ["b", "1", "0"], ["c", "0", "1"]],
            "2": [["a", "4.0000", "1.0000"], ["b", "2.0000", "0.0000"], ["c", "0.0000", "2.0000"]],
            "3": [["a", "2.0000", "1.0000"], ["b", "2.0000", "0.0000"], ["c", "0.0000", "2.0000"]],
            "4": [["a", "2.0000", "1.0000"], ["b", "2.0000", "0.0000"], ["c", "0.0000", "2.0000"]],
            "5": [["a", "1.0000", "0.0000"], ["b", "0.0000", "0.0000"], ["c", "0.0000", "0.0000"]]
        }
        for stat in expected:
            with self.subTest(stat=stat):
                self.assertEqual(expected[stat], self.rows("-i", self.first, "-i", self.second, "-s", stat))
                self.assertEqual(["Tag", self.first, self.second], self.written_rows()[0])

    # -----------------------------------------------------------------------

    def test_identical_files(self):
        """Each file is counted, even if it is the copy of another one."""
        with open(self.first, "rb") as fd:
            copied = self.write(fd.read(), "copied.xra")

        self.assertEqual([["a", "2", "2"], ["b", "1", "1"]], self.rows("-i", self.first, "-i", copied, "-s", "1"))
        self.assertEqual(["4", "2"], [row[1] for row in self.rows("-i", self.first, "-i", copied)])

    # -----------------------------------------------------------------------

    def test_radius(self):
        """The radius of both the start and the end is added or deducted."""
        self.assertEqual(["4.4000", "2.2000"], [row[2] for row in self.rows("-i", self.first, "--addradius")])
        self.assertEqual(["3.6000", "1.8000"], [row[2] for row in self.rows("-i", self.first, "--deductradius")])
        self.launch("-i", self.first, "-t", TIER, "--addradius", "--deductradius", expected_code=1)

    # -----------------------------------------------------------------------

    def test_ngram(self):
        self.assertEqual([["a b", "1"], ["b a", "1"]], [row[:2] for row in self.rows("-i", self.first, "-n", "2")])

    # -----------------------------------------------------------------------

    def test_wrong_ngram(self):
        """A wrong value is said, and the default one is used."""
        for value in ("-1", "0", "6"):
            with self.subTest(value=value):
                done = self.launch("-i", self.first, "-t", TIER, "-n", value)
                self.assertIn("Invalid ngram value {:s}".format(value), done.stderr)
                self.assertIn("\na,2,4.0000", done.stdout)

    # -----------------------------------------------------------------------

    def test_alternative_tags(self):
        """The alternative tags are counted only if they are asked for."""
        trs = sppasTranscription()
        tier = trs.create_tier(TIER)
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(2.))),
                               sppasLabel([sppasTag("a"), sppasTag("b")], [0.8, 0.2]))
        filename = self.path_of("alternatives.xra")
        sppasTrsRW(filename).write(trs)

        self.assertEqual(["a"], [row[0] for row in self.rows("-i", filename)])
        self.assertEqual(["a", "b"], [row[0] for row in self.rows("-i", filename, "--withalt")])

    # -----------------------------------------------------------------------

    def test_separator_in_a_tag(self):
        """A tag with a comma or a quote is in one column only."""
        filename = self.write_tier("comma.xra", (("x,y", 1, 2), ('say "z"', 3, 5)))
        self.assertEqual([["x,y", "1"], ['say "z"', "1"]], [row[:2] for row in self.rows("-i", filename)])
        printed = self.launch("-i", filename, "-t", TIER).stdout
        self.assertTrue(printed.endswith(self.read("output.csv")), printed)

    # -----------------------------------------------------------------------

    def test_errors(self):
        done = self.launch("-i", self.first, "-t", TIER, "-s", "9", expected_code=1)
        self.assertIn("Unknown stats mode: 9", done.stderr)
        done = self.launch("-i", self.first, "-t", "Nothing")
        self.assertIn("Tier Nothing: Not found", done.stderr)
