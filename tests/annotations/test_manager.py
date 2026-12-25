# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_manager.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the manager of the automatic annotations.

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

from __future__ import annotations
import os
import shutil
import tempfile
import unittest

from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.manager import sppasAnnotationsManager
from sppas.src.annotations.param import sppasParam
from sppas.src.wkps import States
from sppas.src.wkps import sppasCatReference

# ---------------------------------------------------------------------------


class ManagerCase(unittest.TestCase):
    """A folder with annotated files, and the execution of the manager."""

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_manager_")

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def write_trs(self, name: str, tier_name: str, bounds: tuple | list) -> str:
        """Write a file with one tier of successive intervals, and return its name."""
        _trs = sppasTranscription("trs")
        _trs.set_meta("meta_" + tier_name, "value of " + tier_name)
        _tier = _trs.create_tier(tier_name)
        for i in range(1, len(bounds)):
            _tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(bounds[i-1]), sppasPoint(bounds[i]))),
                                    sppasLabel(sppasTag("speech")))
        _filename = os.path.join(self.folder, name)
        sppasTrsRW(_filename).write(_trs)
        return _filename

    # -----------------------------------------------------------------------

    def annotate(self, parameters: sppasParam, merge: bool = False) -> tuple:
        """Execute the annotations; return the names of the created files, and the report."""
        _report = os.path.join(self.folder, "report.txt")
        parameters.set_report_filename(_report)
        _manager = sppasAnnotationsManager(do_merge=merge)
        _manager.join()
        _manager.annotate(parameters)
        with open(_report, encoding="utf-8") as fp:
            _content = fp.read()
        return [os.path.basename(f) for f in _manager.get_out_files()], _content

# ---------------------------------------------------------------------------


class TestMerge(ManagerCase):
    """The files of a root are merged into a single one."""

    def merge(self, bounds1: tuple | list, bounds2: tuple | list) -> sppasTranscription:
        """Merge two files, and return the content of the created one."""
        _parameters = sppasParam(["textnorm.json"])
        _parameters.add_to_workspace([self.write_trs("audio.xra", "first", bounds1),
                                      self.write_trs("audio-token.xra", "second", bounds2)])
        _files, _content = self.annotate(_parameters, merge=True)
        self.assertEqual(["audio-merge.xra"], _files, _content)
        return sppasTrsRW(os.path.join(self.folder, "audio-merge.xra")).read()

    # -----------------------------------------------------------------------

    def assert_merged(self, bounds1: tuple | list, bounds2: tuple | list, begin: float, end: float) -> None:
        """Check the created file: its tiers, and the times of the meta information."""
        _trs = self.merge(bounds1, bounds2)
        self.assertEqual(["first", "second", "MetaInformation"], [t.get_name() for t in _trs])
        self.assertEqual(max(0, len(bounds1) - 1), len(_trs.find("first")))
        self.assertEqual(max(0, len(bounds2) - 1), len(_trs.find("second")))
        _tier = _trs.find("MetaInformation")
        _tags = [a.get_best_tag().get_content() for a in _tier]
        for _name in ("first", "second"):
            self.assertEqual("value of " + _name, _trs.get_meta("meta_" + _name))
            self.assertIn("meta_" + _name + "=value of " + _name, _tags)
        self.assertEqual(begin, _tier.get_first_point().get_midpoint())
        self.assertEqual(end, _tier.get_last_point().get_midpoint())

    # -----------------------------------------------------------------------

    def test_float(self):
        """The times are float values."""
        self.assert_merged((0.5, 1., 2.), (0., 1.5), 0., 2.)

    # -----------------------------------------------------------------------

    def test_integers(self):
        """The times are integers."""
        self.assert_merged((1, 2, 3), (2, 5), 1., 5.)
        _trs = sppasTrsRW(os.path.join(self.folder, "audio-merge.xra")).read()
        self.assertEqual(1, _trs.get_min_loc().get_midpoint())
        self.assertEqual(5, _trs.get_max_loc().get_midpoint())

    # -----------------------------------------------------------------------

    def test_empty_tiers(self):
        """One tier is empty, then all of them: there is no time for the information."""
        self.assert_merged((), (0., 1.5), 0., 1.5)
        _trs = self.merge((), ())
        self.assertEqual(["first", "second"], [t.get_name() for t in _trs])

        # the information are in the metadata of the document
        for _name in ("first", "second"):
            self.assertEqual("value of " + _name, _trs.get_meta("meta_" + _name))

# ---------------------------------------------------------------------------


class TestSpeakers(ManagerCase):
    """The files of two roots are annotated together."""

    def parameters(self, files: list, ref_type: str = "INTERACTION") -> sppasParam:
        """Return the parameters to annotate the overlaps of files of the same reference."""
        _parameters = sppasParam(["overlaps.json"])
        _parameters.activate_step(0)
        _parameters.add_to_workspace(files)
        _ref = sppasCatReference("dialogue")
        _ref.set_type(ref_type)
        _ref.set_state(States().CHECKED)
        _parameters.get_workspace().add(_ref)
        for _path in _parameters.get_workspace().get_paths():
            for _root in _path:
                _root.set_references([_ref])
        return _parameters

    # -----------------------------------------------------------------------

    def test_both(self):
        """Each speaker is annotated with the other one."""
        _parameters = self.parameters([self.write_trs("spk1-activity.xra", "Activity", (0., 1., 2.)),
                                       self.write_trs("spk2-activity.xra", "Activity", (0.5, 1.5))])
        _files, _content = self.annotate(_parameters)
        self.assertEqual(["spk1-overlaps.xra", "spk2-overlaps.xra"], sorted(_files), _content)

    # -----------------------------------------------------------------------

    def test_missing_file(self):
        """Nothing is annotated if the other speaker has not the expected file."""
        _parameters = self.parameters([self.write_trs("spk1-activity.xra", "Activity", (0., 1., 2.)),
                                       self.write_trs("spk2-token.xra", "Tokens", (0.5, 1.5))])
        _files, _content = self.annotate(_parameters)
        self.assertEqual([], _files)
        self.assertIn("No file to process.", _content)
        self.assertNotIn("ERROR", _content)

    # -----------------------------------------------------------------------

    def test_one_of_three(self):
        """The speakers who have the expected file are annotated, without the other one."""
        _parameters = self.parameters([self.write_trs("spk1-activity.xra", "Activity", (0., 1., 2.)),
                                       self.write_trs("spk2-token.xra", "Tokens", (0.5, 1.5)),
                                       self.write_trs("spk3-activity.xra", "Activity", (0.5, 1.5))])
        _files, _content = self.annotate(_parameters)
        self.assertEqual(["spk1-overlaps.xra", "spk3-overlaps.xra"], sorted(_files), _content)
        self.assertNotIn("ERROR", _content)


if __name__ == "__main__":
    unittest.main()
