# -*- coding: UTF-8 -*-
"""
:filename: tests.wkps.test_wio_wjson.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the reader/writer of the format wjson.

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
import logging
import os
import json

from sppas.core.config import sg
from sppas.src.wkps.wio.wjson import sppasWJSON
from sppas.src.wkps.workspace import sppasWorkspace
from sppas.src.wkps.fileref import sppasCatReference, sppasRefAttribute
from sppas.src.wkps.filestructure import FilePath, FileName
from sppas.src.wkps.filebase import States
from sppas.src.wkps.wkpexc import FileOSError, FilesMatchingValueError

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestsppasWJSON(unittest.TestCase):

    def setUp(self):
        self.data = sppasWorkspace()
        self.data.add_file(os.path.join(DATA, '0001.txt'))
        self.r1 = sppasCatReference('SpeakerAB')
        self.r1.set_type('SPEAKER')
        self.r1.append(sppasRefAttribute('initials', 'AB'))
        self.r1.append(sppasRefAttribute('sex', 'F'))
        self.att = sppasRefAttribute("att")
        self.data.add_ref(self.r1)

        self.wkpjson = sppasWJSON()
        self.file = os.path.join(DATA, 'file.wjson')

    # -----------------------------------------------------------------------

    def test_init(self):
        self.assertEqual(self.wkpjson.software, sg.__name__)
        self.assertEqual(self.wkpjson.default_extension, "wjson")

    # -----------------------------------------------------------------------

    def test_detect(self):
        self.assertFalse(self.wkpjson.detect(""))

    # -----------------------------------------------------------------------

    def test_set(self):
        data = sppasWorkspace()
        data.add_file(os.path.join(DATA, '0001.txt'))
        r1 = sppasCatReference('SpeakerAB')
        r1.set_type('SPEAKER')
        r1.append(sppasRefAttribute('initials', 'AB'))
        r1.append(sppasRefAttribute('sex', 'F'))
        data.add_ref(r1)

        wkpjson = sppasWJSON()
        wkpjson.set(data)

        self.assertEqual(data.get_id(), wkpjson.get_id())
        self.assertEqual(data.get_refs(), wkpjson.get_refs())
        self.assertEqual(data.get_paths(), wkpjson.get_paths())

    # -----------------------------------------------------------------------

    def test_serialize(self):
        data = sppasWJSON()
        data.add_file(os.path.join(DATA, '0001.txt'))
        r1 = sppasCatReference('SpeakerAB')
        r1.set_type('SPEAKER')
        r1.append(sppasRefAttribute('initials', 'AB'))
        r1.append(sppasRefAttribute('sex', 'F'))
        data.add_ref(r1)

        d = data._serialize()
        jsondata = json.dumps(d, indent=4, separators=(',', ': '))
        jsondict = json.loads(jsondata)
        self.assertEqual(d, jsondict)

    # -----------------------------------------------------------------------

    def test_serialize_parse_public(self):
        """The public serialize/parse pair round-trips a workspace."""
        data = sppasWJSON()
        data.add_file(os.path.join(DATA, '0001.txt'))
        r1 = sppasCatReference('SpeakerAB')
        r1.set_type('SPEAKER')
        r1.append(sppasRefAttribute('initials', 'AB'))
        r1.append(sppasRefAttribute('sex', 'F'))
        data.add_ref(r1)

        d = data.serialize()
        self.assertEqual(d, data._serialize())

        parsed_data = sppasWJSON()
        parsed_id = parsed_data.parse(d)
        self.assertEqual(data.id, parsed_id)
        self.assertEqual(data.get_paths(), parsed_data.get_paths())
        self.assertEqual(data.get_refs(), parsed_data.get_refs())

    # -----------------------------------------------------------------------

    def test_read_write(self):
        data = sppasWJSON()
        data.add_file(os.path.join(DATA, '0001.txt'))
        r1 = sppasCatReference('SpeakerAB')
        r1.set_type('SPEAKER')
        r1.append(sppasRefAttribute('initials', 'AB'))
        r1.append(sppasRefAttribute('sex', 'F'))
        data.add_ref(r1)

        if os.path.exists(self.file):
            os.remove(self.file)
        data.write(self.file)
        self.assertTrue(os.path.exists(self.file))
        self.assertTrue(data.detect(self.file))

        read_data = sppasWJSON()
        read_data.read(self.file)
        os.remove(self.file)

        self.assertEqual(data.id, read_data.id)
        self.assertEqual(data.get_paths(), read_data.get_paths())
        self.assertEqual(data.get_refs(), read_data.get_refs())

    # -----------------------------------------------------------------------

    def test__serialize_ref(self):
        d = self.wkpjson._serialize_ref(self.r1)
        self.assertEqual(self.wkpjson._parse_ref(d), self.r1)

    # -----------------------------------------------------------------------

    def test__serialize_attributes(self):
        d = self.wkpjson._serialize_attributes(self.att)
        self.assertEqual(self.wkpjson._parse_attribute(d), self.att)

    # -----------------------------------------------------------------------

    def test__serialize_path(self):
        anchor = os.path.dirname(os.path.abspath(__file__))
        fp = FilePath(os.path.dirname(__file__))
        d = self.wkpjson._serialize_path(fp, anchor)
        self.assertEqual(self.wkpjson._parse_path(d, 2, anchor), fp)

        # test the absolute path and the relative path
        self.assertEqual(d["id"], fp.get_id())
        self.assertEqual(d["rel"], os.path.relpath(fp.get_id(), anchor))

        # without the anchor folder, no relative path is written
        d = self.wkpjson._serialize_path(fp)
        self.assertFalse("rel" in d)

    # -----------------------------------------------------------------------

    def test__serialize_root(self):
        for fp in self.data.get_paths():
            for fr in fp:
                d = self.wkpjson._serialize_root(fr)
                self.assertEqual(self.wkpjson._parse_root(d, fp.get_id(), 2), fr)

    # -----------------------------------------------------------------------

    def test__serialize_file(self):
        for fp in self.data.get_paths():
            for fr in fp:
                for fn in fr:
                    d = self.wkpjson._serialize_files(fn)
                    self.assertEqual(self.wkpjson._parse_file(d, fp.get_id(), 2), fn)

    # -----------------------------------------------------------------------

    def test__parse(self):
        d = self.wkpjson._serialize()
        identifier = self.wkpjson._parse(d)
        self.assertEqual(identifier, self.wkpjson.get_id())

    # -----------------------------------------------------------------------

    def test__parse_path(self):
        anchor = os.path.dirname(os.path.abspath(__file__))
        p = DATA
        fp = FilePath(p)
        d = self.wkpjson._serialize_path(fp, anchor)
        new_path = self.wkpjson._parse_path(d, 2, anchor)
        fn = FileName(os.path.join(p, '0001.txt'))
        new_path.append(fn)
        self.assertEqual(new_path, fp)
        self.assertEqual(d["id"], new_path.get_id())
        self.assertEqual(d["rel"], os.path.relpath(new_path.get_id(), anchor))
        self.assertEqual(new_path.get_state(), States().UNUSED)

        # wrong absolute and right relative path
        fp = FilePath("/toto/samples-pol")
        d = self.wkpjson._serialize_path(fp, anchor)
        # setting the relative path to an existing one, from the anchor
        d["rel"] = "."

        new_path = self.wkpjson._parse_path(d, 2, anchor)
        self.assertEqual(new_path.get_id(), anchor)

        # path changed so we can't add with the old path name
        fn = FileName(os.path.join(DATA, '0001.txt'))
        with self.assertRaises(FilesMatchingValueError):
            new_path.append(fn)

        self.assertNotEqual(new_path.get_state(), States().MISSING)
        self.assertNotEqual(new_path.get_state(), States().CHECKED)
        self.assertEqual(new_path.get_state(), States().UNUSED)

        # wrong abspath, relpath
        fp = FilePath("/toto/samples-pol")
        d = self.wkpjson._serialize_path(fp)
        new_path = self.wkpjson._parse_path(d, 2)
        self.assertEqual(new_path.get_state(), States().MISSING)

        with self.assertRaises(FilesMatchingValueError):
            fn = FileName(os.path.join(DATA, '0001.txt'))
            new_path.append(fn)

        self.assertEqual(fp, new_path)
        self.assertEqual(new_path.get_id(), d["id"])
        self.assertEqual(new_path.get_state(), States().MISSING)

    # ---------------------------------------------------------------------

    def test__parse_root(self):
        for fp in self.data.get_paths():
            for fr in fp:
                d = self.wkpjson._serialize_root(fr)
                self.assertEqual(self.wkpjson._parse_root(d, fp.get_id(), 2), fr)

    # -----------------------------------------------------------------------

    def test__parse_file(self):
        for fp in self.data.get_paths():
            for fr in fp:
                for fn in fr:
                    d = self.wkpjson._serialize_files(fn)
                    self.assertEqual(self.wkpjson._parse_file(d, fp.get_id(), 2), fn)

    # -----------------------------------------------------------------------

    def test__parse_ref(self):
        d = self.wkpjson._serialize_ref(self.r1)
        dd = self.wkpjson._parse_ref(d)
        for att1, att2 in zip(self.r1, dd):
            self.assertEqual(att1, att2)
        self.assertEqual(dd, self.r1)

    # -----------------------------------------------------------------------

    def test__parse_attributes(self):
        d = self.wkpjson._serialize_attributes(self.att)
        dd = self.wkpjson._parse_attribute(d)
        self.assertEqual(self.att.get_id(), dd.get_id())
        self.assertEqual(self.att.get_typed_value(), dd.get_typed_value())
        self.assertEqual(self.att.get_description(), dd.get_description())
        self.assertEqual(dd, self.att)

# ---------------------------------------------------------------------------


class TestWJSONFiles(FolderTestCase):
    """The workspaces are written then read, in a temporary folder."""

    def setUp(self):
        super().setUp()
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)
        self.filename = self.path_of("corpus.wjson")
        self.wav = self.write("content", "a.wav")
        self.wkp = sppasWJSON("corpus")
        self.wkp.add_file(self.wav)
        ref = sppasCatReference("spk1")
        ref.add("age", "12", "int", "years")
        self.wkp.add_ref(ref)

    # -----------------------------------------------------------------------

    def read_wkp(self):
        """Return the workspace which is read in the file."""
        wkp = sppasWJSON()
        wkp.read(self.filename)
        return wkp

    # -----------------------------------------------------------------------

    def parse(self, **changes):
        """Return the workspace of the dictionary, once some of its items are changed."""
        d = self.wkp.serialize()
        d.update(changes)
        wkp = sppasWJSON()
        wkp.parse(d)
        return wkp

    # -----------------------------------------------------------------------

    def test_everything_is_read(self):
        fr = self.wkp.paths[0][0]
        fr.add_ref(self.wkp.refs[0])
        fr.subjoined = {"expand": True}
        fr[0].subjoined = {"size": 3}
        self.wkp.paths[0].subjoined = {"expand": False}
        self.wkp.set_object_state(States().CHECKED)
        self.wkp.write(self.filename)

        wkp = self.read_wkp()
        self.assertEqual("corpus", wkp.id)
        fp = wkp.paths[0]
        self.assertEqual(self.folder, fp.id)
        self.assertEqual({"expand": False}, fp.subjoined)
        self.assertEqual({"expand": True}, fp[0].subjoined)
        self.assertEqual({"size": 3}, fp[0][0].subjoined)
        self.assertIs(wkp.refs[0], fp[0].references[0])
        for one in (fp, fp[0], fp[0][0], wkp.refs[0]):
            self.assertEqual(States().CHECKED, one.state)

    # -----------------------------------------------------------------------

    def test_a_locked_file_is_read_as_a_checked_one(self):
        self.wkp.set_object_state(States().LOCKED)
        self.assertEqual(States().CHECKED, self.parse().paths[0][0][0].state)

    # -----------------------------------------------------------------------

    def test_the_folder_was_moved(self):
        os.mkdir(self.path_of("before"))
        self.write("content", os.path.join("before", "b.wav"))
        wkp = sppasWJSON("moved")
        wkp.add_file(self.path_of(os.path.join("before", "b.wav")))
        wkp.write(self.path_of(os.path.join("before", "corpus.wjson")))
        os.rename(self.path_of("before"), self.path_of("after"))

        self.filename = self.path_of(os.path.join("after", "corpus.wjson"))
        fp = self.read_wkp().paths[0]
        self.assertEqual(self.path_of("after"), fp.id)
        self.assertEqual(self.path_of(os.path.join("after", "b.wav")), fp[0][0].id)
        self.assertEqual(States().UNUSED, fp[0][0].state)

    # -----------------------------------------------------------------------

    def test_missing_file(self):
        os.remove(self.wav)
        fr = self.parse().paths[0][0]
        self.assertEqual(self.path_of("a"), fr.id)
        self.assertEqual(States().MISSING, fr[0].state)

    # -----------------------------------------------------------------------

    def test_nothing_is_lost_if_it_can_not_be_written(self):
        self.wkp.write(self.filename)
        self.wkp.paths[0].subjoined = {"panel": object()}
        with self.assertRaises(TypeError):
            self.wkp.write(self.filename)
        self.assertEqual(1, len(self.read_wkp().paths))

    # -----------------------------------------------------------------------

    def test_detect(self):
        self.wkp.write(self.filename)
        self.assertTrue(sppasWJSON.detect(self.filename))
        self.assertFalse(sppasWJSON.detect(self.write("one\ntwo\n", "name.txt")))
        self.assertFalse(sppasWJSON.detect(self.write(b"\xff\xfe\n\xff", "name.bin")))

    # -----------------------------------------------------------------------

    def test_missing_wjson(self):
        with self.assertRaises(FileOSError):
            sppasWJSON().read(self.path_of("missing.wjson"))

    # -----------------------------------------------------------------------

    def test_identifier(self):
        self.assertEqual("sppasWJSON", self.parse(id=None).id)
        self.assertEqual("sppasWJSON", self.parse(id="").id)

    # -----------------------------------------------------------------------

    def test_version(self):
        with self.assertRaises(KeyError):
            self.parse(wjson=None)
        old = [{"id": self.folder, "roots": [{"id": self.path_of("a"), "files": [{"id": self.wav}]}]}]
        self.assertEqual(self.wav, self.parse(wjson="1.0", paths=old).paths[0][0][0].id)

    # -----------------------------------------------------------------------

    def test_reference_with_the_identifier_of_the_workspace(self):
        self.assertEqual(["corpus"], [ref.id for ref in self.parse(catalogue=[{"id": "corpus"}]).refs])

    # -----------------------------------------------------------------------

    def test_optional_items(self):
        catalogue = [{"id": "spk1", "attributes": [{"id": "age"}]}]
        paths = [{"id": self.folder, "roots": [{"id": "a", "files": [{"id": "a.wav"}]}]}]
        wkp = self.parse(catalogue=catalogue, paths=paths)
        self.assertEqual("", wkp.refs[0].att("age").get_value())
        self.assertEqual("str", wkp.refs[0].att("age").get_value_type())
        self.assertEqual(self.wav, wkp.paths[0][0][0].id)
        self.assertEqual(list(), wkp.paths[0][0].references)

    # -----------------------------------------------------------------------

    def test_wrong_value_of_an_attribute(self):
        att = {"id": "age", "value": "twelve", "type": "int", "descr": "years"}
        att = self.parse(catalogue=[{"id": "spk1", "attributes": [att]}]).refs[0].att("age")
        self.assertEqual("twelve", att.get_value())
        self.assertEqual("str", att.get_value_type())
        self.assertEqual("years", att.get_description())

    # -----------------------------------------------------------------------

    def test_a_wrong_reference_does_not_prevent_from_reading_the_others(self):
        for wrong in ({}, {"id": ""}, {"id": "spk2"}, {"id": "spk1", "type": "unknown"}, {"id": "spk1", "type": 99}):
            wkp = self.parse(catalogue=[wrong, {"id": "spk2"}, {"id": "spk3"}])
            self.assertEqual(["spk2", "spk3"], [ref.id for ref in wkp.refs])
            self.assertEqual(1, len(wkp.paths))

    # -----------------------------------------------------------------------

    def test_a_wrong_path_does_not_prevent_from_reading_the_others(self):
        right = self.wkp.serialize()["paths"][0]
        wrong_root = {"id": os.path.dirname(self.folder), "roots": [{"files": list()}]}
        for wrong in ({}, {"id": self.wav}, wrong_root):
            self.assertEqual([self.folder], [fp.id for fp in self.parse(paths=[wrong, right]).paths])
        self.assertEqual(1, len(self.parse(paths=[right, right]).paths))

    # -----------------------------------------------------------------------

    def test_path_with_a_final_separator(self):
        path = {"id": self.folder + "/", "roots": [{"id": "a", "files": [{"id": "a.wav"}]}]}
        fp = self.parse(paths=[path]).paths[0]
        self.assertEqual(self.folder, fp.id)
        self.assertEqual(self.wav, fp[0][0].id)

    # -----------------------------------------------------------------------

    def test_unknown_reference_of_a_root(self):
        root = {"id": "a", "files": list(), "refids": ["spk9"]}
        wkp = self.parse(paths=[{"id": self.folder, "roots": [root]}])
        self.assertEqual(["spk9"], [ref.id for ref in wkp.paths[0][0].references])

    # -----------------------------------------------------------------------

    def test_items_which_are_written(self):
        ref = self.wkp.refs[0]
        ref.set_type("SPEAKER")
        ref.subjoined = {"expand": True}
        self.wkp.paths[0][0].add_ref(ref)
        d = self.wkp.serialize()
        self.assertEqual(["wjson", "software", "version", "id", "paths", "catalogue"], list(d.keys()))
        self.assertEqual(("2.0", sg.__name__, sg.__version__, "corpus"),
                         (d["wjson"], d["software"], d["version"], d["id"]))
        att = {"id": "age", "value": "12", "type": "int", "descr": "years"}
        self.assertEqual([{"id": "spk1", "state": 0, "type": "SPEAKER", "subjoin": {"expand": True},
                           "attributes": [att]}], d["catalogue"])
        root = {"id": "a", "files": [{"id": "a.wav", "state": 0}], "refids": ["spk1"]}
        self.assertEqual([{"id": self.folder, "roots": [root]}], d["paths"])

    # -----------------------------------------------------------------------

    def test_every_item_of_a_reference_is_read(self):
        ref = self.wkp.refs[0]
        ref.set_type("SPEAKER")
        ref.subjoined = {"expand": True}
        ref = self.parse().refs[0]
        self.assertEqual("SPEAKER", ref.get_type())
        self.assertEqual({"expand": True}, ref.subjoined)
        self.assertEqual(12, ref.att("age").get_typed_value())
        self.assertEqual("years", ref.att("age").get_description())
        self.assertEqual(States().UNUSED, ref.state)
