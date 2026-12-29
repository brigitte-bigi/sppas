# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_searchipus.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of SearchIPUs automatic annotation.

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

import unittest
import os
import shutil
from unittest import mock

from sppas.core.config import annots
from sppas.core.config import sg
from sppas.core.coreutils import info
from sppas.core.coreutils import sppasTrash
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.SearchIPUs import sppasSearchIPUs
from sppas.src.utils.fileutils import sppasFileUtils

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
TEMP = sppasFileUtils().set_random()

# ---------------------------------------------------------------------------


class TestSearchIPUs(unittest.TestCase):
    """Test of the search for IPUs.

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
        self.expected = os.path.join(TEMP, "oriana1-ipus.xra")

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def test_batch_processing(self):
        """The file with the IPUs is created if there is none."""
        ann = sppasSearchIPUs()
        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio]))
        self.assertTrue(os.path.exists(self.expected))

    # -----------------------------------------------------------------------

    def test_batch_processing_existing_file(self):
        """An existing file is not annotated again: it can be manually checked."""
        ann = sppasSearchIPUs()
        ann.run_for_batch_processing([self.audio])
        trs = sppasTrsRW(self.expected).read()
        trs[0].set_meta("checked", "yes")
        sppasTrsRW(self.expected).write(trs)

        self.assertEqual([], ann.run_for_batch_processing([self.audio]))
        self.assertEqual("yes", sppasTrsRW(self.expected).read()[0].get_meta("checked"))

    # -----------------------------------------------------------------------

    def test_batch_processing_existing_other_format(self):
        """An existing file in another format is converted."""
        ann = sppasSearchIPUs()
        ann.run_for_batch_processing([self.audio])
        trs = sppasTrsRW(self.expected).read()
        trs[0].set_name("Checked")
        os.remove(self.expected)
        other = os.path.join(TEMP, "oriana1-ipus.TextGrid")
        sppasTrsRW(other).write(trs)

        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio]))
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

                    ann = sppasSearchIPUs()
                    with mock.patch.object(ann.logfile, "print_message") as print_message:
                        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio]))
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
                ann = sppasSearchIPUs()
                ann.set_out_extension(readable, "ANNOT")
                checked = base_name + readable
                self.assertEqual([checked], ann.run_for_batch_processing([self.audio]))
                trs = sppasTrsRW(checked).read()
                trs[0].set_name("Checked")
                sppasTrsRW(checked).write(trs)
                with open(base_name + unreadable, "w", encoding=sg.__encoding__) as fp:
                    fp.write("This is not an annotated file")

                self.assertEqual([], ann.run_for_batch_processing([self.audio]))
                self.assertIsNotNone(sppasTrsRW(checked).read().find("Checked"))
                os.remove(checked)
                os.remove(base_name + unreadable)

    # -----------------------------------------------------------------------

    def test_batch_processing_two_readable(self):
        """The output file is not replaced by the conversion of another one."""
        base_name = os.path.splitext(self.expected)[0]
        ann = sppasSearchIPUs()
        ann.set_out_extension(".TextGrid", "ANNOT")
        checked = base_name + ".TextGrid"
        ann.run_for_batch_processing([self.audio])
        trs = sppasTrsRW(checked).read()
        sppasTrsRW(self.expected).write(trs)
        trs[0].set_name("Checked")
        sppasTrsRW(checked).write(trs)

        self.assertEqual([], ann.run_for_batch_processing([self.audio]))
        self.assertIsNotNone(sppasTrsRW(checked).read().find("Checked"))
        self.assertTrue(sppasTrash().is_empty())

    # -----------------------------------------------------------------------

    def test_batch_processing_trash(self):
        """A replaced file is put into the trash."""
        ann = sppasSearchIPUs()
        content = "This is not an annotated file"

        # The unreadable file is replaced by the result of the annotation
        with open(self.expected, "w", encoding=sg.__encoding__) as fp:
            fp.write(content)
        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio]))
        trash = sppasTrash().get_content()
        self.assertEqual([os.path.basename(self.expected)], [item["name"] for item in trash])
        self.assertEqual([len(content)], [item["size"] for item in trash])

        # The unreadable file is replaced by the conversion of a readable one
        trs = sppasTrsRW(self.expected).read()
        sppasTrsRW(os.path.splitext(self.expected)[0] + ".TextGrid").write(trs)
        with open(self.expected, "w", encoding=sg.__encoding__) as fp:
            fp.write(content)
        self.assertEqual([self.expected], ann.run_for_batch_processing([self.audio]))
        self.assertEqual([len(content)] * 2, [item["size"] for item in sppasTrash().get_content()])
