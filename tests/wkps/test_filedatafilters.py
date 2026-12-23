# -*- coding: UTF-8 -*-
"""
:filename: tests.wkps.test_filedatafilters.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the filters of the files of a workspace.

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

from sppas.core.config import paths
from sppas.core.coreutils import sppasKeyError, sppasValueError
from sppas.core.coreutils import u
from sppas.src.utils.fileutils import sppasFileUtils
from sppas.src.filters import sppasBaseValueSet
from sppas.src.wkps.workspace import sppasWorkspace
from sppas.src.wkps.filedatacompare import *
from sppas.src.wkps.filedatafilters import sppasFileDataFilters
from sppas.src.wkps.filestructure import FileRoot

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

TEMP = sppasFileUtils().set_random()
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestsFileDataFilter (unittest.TestCase):

    def setUp(self):
        f1 = os.path.join(paths.samples, 'samples-fra', 'AC track_0379.PitchTier')
        f2 = os.path.join(DATA, 'JPA_M16_JPA_T02.TextGrid')
        f3 = os.path.join(DATA, 'TB-FE1-H1_phrase1.TextGrid')

        self.files = sppasWorkspace()
        self.files.add_file(__file__)
        self.files.add_file(f1)
        self.files.add_file(f2)
        self.files.add_file(f3)

        ref1 = sppasCatReference('spk1')
        ref1.set_type('SPEAKER')
        ref1.append(sppasRefAttribute('age', '20', "int"))
        ref1.append(sppasRefAttribute('name', 'toto'))
        ref1.append(sppasRefAttribute('gender', 'male'))

        ref2 = sppasCatReference('record')
        ref2.append(sppasRefAttribute('age', '50', "int"))
        ref2.append(sppasRefAttribute('name', 'toto'))

        ref3 = sppasCatReference('whatever')
        ref3.append(sppasRefAttribute('gender', 'female'))

        fr1 = self.files.get_object(FileRoot.root(f1))
        fr1.add_ref(ref1)

        fr2 = self.files.get_object(FileRoot.root(f3))
        fr2.add_ref(ref2)
        fr2.add_ref(ref3)

        self.data_filter = sppasFileDataFilters(self.files)

    def test_path(self):
        self.assertEqual(1, len(self.data_filter.path(contains=u('samples-'))))

    def test_root(self):
        self.assertEqual(4, len(self.data_filter.root(contains=u('_'))))

    def test_filename(self):
        self.assertEqual(1, len(self.data_filter.name(iexact=u('jpa_m16_jpa_t02'))))

    def test_filename_extension(self):
        self.assertEqual(3, len(self.data_filter.extension(not_exact=u('.PY'))))

    def test_filename_state(self):
        self.assertEqual(4, len(self.data_filter.file(state=States().UNUSED)))

    def test_ref_id(self):
        self.assertEqual(1, len(self.data_filter.ref(startswith=u('rec'))))
        self.assertEqual(0, len(self.data_filter.ref(startswith=u('aa'))))
        self.assertEqual(2, len(self.data_filter.ref(not_startswith=u('aa'))))
        # test with "not_":
        self.assertEqual(2, len(self.data_filter.ref(not_startswith=u('rec'))))
        # it's 2 because:
        #  - fr1 has ref1 which does not starts with "rec" so it returns true to the filter;
        #  - fr2 has 2 references:
        #       * ref2 returns false to the filter (to not select this root) but
        #       * ref3 returns true to the filter because it does not starts with "rec".
        # so fr2 is also selected because at least one of its ref returned true.

    def test_att(self):
        self.assertEqual(1, len(self.data_filter.att(iequal=('age', '20'))))
        self.assertEqual(1, len(self.data_filter.att(gt=('age', '30'))))
        self.assertEqual(2, len(self.data_filter.att(le=('age', '60'))))
        self.assertEqual(2, len(self.data_filter.att(exact=('name', 'toto'))))
        self.assertEqual(2, len(self.data_filter.att(exact=('name', 'toto'), lt=('age', '60'), logic_bool="and")))
        self.assertEqual(1, len(self.data_filter.att(exact=('name', 'toto'), equal=('age', '20'), logic_bool="and")))
        self.assertEqual(2, len(self.data_filter.att(exact=('name', 'toto'), equal=('age', '20'), logic_bool="or")))

    def test_mixed_filter_sets_way(self):
        self.assertEqual(1, len(self.data_filter.extension(not_exact=u('.PY')) &
                                self.data_filter.name(iexact=u('jpa_m16_jpa_t02'))))

    def test_mixed_filter_argument_way(self):
        self.assertEqual(2, len(self.data_filter.extension(not_exact=u('.PY'), startswith=u('.TEXT'), logic_bool='and')))

    def test_extended(self):
        files = sppasWorkspace()
        files.add_file(os.path.join(paths.samples, 'samples-fra', 'F_F_B003_P8.wav'))
        files.add_file(os.path.join(paths.samples, 'samples-fra', 'F_F_B003_P8.TextGrid'))
        files.add_file(os.path.join(paths.samples, 'samples-fra', 'F_F_B003_P9.wav'))
        files.add_file(os.path.join(paths.samples, 'samples-fra', 'F_F_B003_P9.TextGrid'))
        files.add_file(os.path.join(DATA, 'F_F_C006_P6.wav'))
        files.add_file(os.path.join(DATA, 'F_F_C006_P6.TextGrid'))
        files.add_file(os.path.join(paths.samples, 'samples-eng', 'ENG_M15_ENG_T02.wav'))
        files.add_file(os.path.join(paths.samples, 'samples-eng', 'ENG_M15_ENG_T02.PitchTier'))
        files.add_file(os.path.join(paths.samples, 'samples-eng', 'ENG_M15_ENG_T33.wav'))
        files.add_file(os.path.join(paths.samples, 'samples-eng', 'ENG_M15_ENG_T33.PitchTier'))

        rf = sppasCatReference('corpus-fra')
        rf.set_type('STANDALONE')

        re = sppasCatReference('corpus-eng')
        re.set_type('STANDALONE')

        spk1 = sppasCatReference('SPK-B003')
        spk1.set_type('SPEAKER')
        spk1.append(sppasRefAttribute('gender', 'male', "str"))
        spk1.append(sppasRefAttribute('lang', 'fra', "str"))

        spk2 = sppasCatReference('SPK-C006')
        spk2.set_type('SPEAKER')
        spk2.append(sppasRefAttribute('gender', 'female', "str"))
        spk2.append(sppasRefAttribute('lang', 'fra', "str"))

        spk3 = sppasCatReference('SPK-M15')
        spk3.set_type('SPEAKER')
        spk3.append(sppasRefAttribute('gender', 'male', "str"))
        spk3.append(sppasRefAttribute('lang', 'eng', "str"))

        fr1 = files.get_object(FileRoot.root(os.path.join(paths.samples, 'samples-fra', 'F_F_B003_P8.wav')))
        fr1.add_ref(rf)
        fr1.add_ref(spk1)

        fr2 = files.get_object(FileRoot.root(os.path.join(paths.samples, 'samples-fra', 'F_F_B003_P9.wav')))
        fr2.add_ref(rf)
        fr2.add_ref(spk1)

        fr3 = files.get_object(FileRoot.root(os.path.join(DATA, 'F_F_C006_P6.wav')))
        fr3.add_ref(rf)
        fr3.add_ref(spk2)

        fr4 = files.get_object(FileRoot.root(os.path.join(paths.samples, 'samples-eng', 'ENG_M15_ENG_T02.wav')))
        fr4.add_ref(spk3)
        fr4.add_ref(re)

        fr5 = files.get_object(FileRoot.root(os.path.join(paths.samples, 'samples-eng', 'ENG_M15_ENG_T33.wav')))
        fr5.add_ref(spk3)
        fr5.add_ref(re)

        data_filter = sppasFileDataFilters(files)
        # Test references
        self.assertEqual(6, len(data_filter.ref(contains=u('fra'))))
        self.assertEqual(0, len(data_filter.ref(startswith=u('aa'))))
        self.assertEqual(10, len(data_filter.ref(not_startswith=u('aa'))))

        # because the roots have more than one ref:
        self.assertEqual(10, len(data_filter.ref(not_contains=u('fra'))))

        # Test attributes
        self.assertEqual(8, len(data_filter.att(exact=('gender', 'male'))))
        self.assertEqual(2, len(data_filter.att(exact=('gender', 'female'))))
        self.assertEqual(8, len(data_filter.att(not_exact=('gender', 'female'))))
        self.assertEqual(8, len(data_filter.att(iexact=('gender', 'MALE'))))
        self.assertEqual(2, len(data_filter.att(iexact=('gender', 'FEMALE'))))
        self.assertEqual(10, len(data_filter.att(contains=('gender', 'male'))))
        self.assertEqual(0, len(data_filter.att(not_contains=('gender', 'male'))))
        self.assertEqual(4, len(data_filter.att(exact=('gender', 'male'), iexact=("lang", "fra"), logic_bool="and")))
        self.assertEqual(4, len(data_filter.att(exact=('gender', 'male')) & data_filter.att(exact=("lang", "fra"))))

# ---------------------------------------------------------------------------


class TestFileDataFiltersResults(unittest.TestCase):
    """Test the files and the values given by the filters of a workspace."""

    FILES = (
        os.path.join("corpus-a", "AB_one.wav"),
        os.path.join("corpus-a", "AB_one-palign.TextGrid"),
        os.path.join("corpus-b", "CD_two.wav"),
        os.path.join("corpus-b", "ab_three.txt")
    )

    def setUp(self):
        self.workspace = sppasWorkspace()
        for name in self.FILES:
            filename = os.path.join(TEMP, name)
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            with open(filename, "w", encoding="utf-8") as fp:
                fp.write("content")
            self.workspace.add_file(filename)

        speaker = sppasCatReference("spk1")
        speaker.append(sppasRefAttribute("age", "20", "int"))
        speaker.append(sppasRefAttribute("name", "Toto"))
        record = sppasCatReference("record")
        record.append(sppasRefAttribute("age", "50", "int"))
        record.append(sppasRefAttribute("name", "Titi"))
        room = sppasCatReference("room")
        room.append(sppasRefAttribute("noise", "low"))
        self.__root(0).add_ref(speaker)
        self.__root(2).add_ref(record)
        self.__root(2).add_ref(room)

        self.filters = sppasFileDataFilters(self.workspace)

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def __root(self, index):
        """Return the root of a file in the workspace."""
        return self.workspace.get_object(FileRoot.root(os.path.join(TEMP, self.FILES[index])))

    # -----------------------------------------------------------------------

    def __indexes(self, data):
        """Return the indexes in FILES of the files of a set."""
        self.assertIsInstance(data, sppasBaseValueSet)
        names = [os.path.relpath(fn.id, TEMP) for fn in data]
        return sorted([self.FILES.index(name) for name in names])

    # -----------------------------------------------------------------------

    def test_path(self):
        """All the files of a path which is matching."""
        self.assertEqual([0, 1], self.__indexes(self.filters.path(endswith="corpus-a")))
        self.assertEqual([2, 3], self.__indexes(self.filters.path(not_endswith="corpus-a")))
        self.assertEqual([0, 1, 2, 3], self.__indexes(self.filters.path(contains="corpus-")))
        self.assertEqual([2, 3], self.__indexes(self.filters.path(contains="corpus-", iendswith="-B")))

    # -----------------------------------------------------------------------

    def test_root(self):
        """All the files of a root which is matching."""
        self.assertEqual([0, 1], self.__indexes(self.filters.root(endswith="AB_one")))
        self.assertEqual([0, 1, 3],
                         self.__indexes(self.filters.root(endswith="one", contains="three", logic_bool="or")))

    # -----------------------------------------------------------------------

    def test_name(self):
        self.assertEqual([0, 1], self.__indexes(self.filters.name(startswith="AB")))
        self.assertEqual([0, 1, 3], self.__indexes(self.filters.name(istartswith="AB")))
        self.assertEqual([0], self.__indexes(self.filters.name(exact="AB_one")))
        self.assertEqual([2], self.__indexes(self.filters.name(not_istartswith="AB")))

    # -----------------------------------------------------------------------

    def test_extension(self):
        self.assertEqual([0, 2], self.__indexes(self.filters.extension(iexact=".wav")))
        self.assertEqual([1, 3], self.__indexes(self.filters.extension(not_iexact=".wav")))
        self.assertEqual([1, 3], self.__indexes(self.filters.extension(istartswith=".t")))

    # -----------------------------------------------------------------------

    def test_file(self):
        """The state of each file."""
        self.assertEqual([0, 1, 2, 3], self.__indexes(self.filters.file(state=States().UNUSED)))
        filename = self.workspace.get_object(os.path.join(TEMP, self.FILES[1]))
        self.workspace.set_object_state(States().CHECKED, filename)
        self.assertEqual([1], self.__indexes(self.filters.file(state=States().CHECKED)))
        self.assertEqual([1], self.__indexes(self.filters.file(check=True)))
        self.assertEqual([0, 2, 3], self.__indexes(self.filters.file(not_check=True)))
        self.assertEqual([0, 1, 2, 3], self.__indexes(self.filters.file(lock=False)))

    # -----------------------------------------------------------------------

    def test_ref(self):
        """The files of a root with at least one reference which is matching."""
        self.assertEqual([0, 1], self.__indexes(self.filters.ref(exact="spk1")))
        self.assertEqual([2], self.__indexes(self.filters.ref(startswith="r")))
        self.assertEqual([0, 1, 2], self.__indexes(self.filters.ref(not_exact="record")))
        self.assertEqual([2], self.__indexes(self.filters.ref(startswith="r", endswith="m")))

        # the operator between two sets does not require the same reference
        self.assertEqual(list(), self.__indexes(self.filters.ref(startswith="rec", endswith="m")))
        self.assertEqual([2], self.__indexes(self.filters.ref(startswith="rec") & self.filters.ref(endswith="m")))

    # -----------------------------------------------------------------------

    def test_att(self):
        """The files of a root whose references have the attributes."""
        self.assertEqual([0, 1], self.__indexes(self.filters.att(equal=("age", "20"))))
        self.assertEqual([0, 1, 2], self.__indexes(self.filters.att(ge=("age", "20"))))
        self.assertEqual([2], self.__indexes(self.filters.att(not_equal=("age", "20"))))
        self.assertEqual([2], self.__indexes(self.filters.att(exact=("noise", "low"))))
        self.assertEqual(list(), self.__indexes(self.filters.att(exact=("unknown", "low"))))

        # an invalid regular expression is not ignored
        with self.assertRaises(sppasValueError):
            self.filters.att(regexp=("name", "("))

        # a float attribute, without any precision
        for ref in self.__root(2).get_references():
            if ref.get_id() == "room":
                ref.append(sppasRefAttribute("size", "1.8", "float"))
        self.assertEqual([2], self.__indexes(self.filters.att(fequal=("size", "1.8"))))
        self.assertEqual(list(), self.__indexes(self.filters.att(fequal=("size", "1.7"))))

        # each function can be satisfied by a different reference
        self.assertEqual([2], self.__indexes(self.filters.att(exact=("noise", "low"), gt=("age", "20"))))
        self.assertEqual(list(), self.__indexes(self.filters.att(exact=("name", "Toto"), gt=("age", "20"))))
        self.assertEqual([0, 1, 2],
                         self.__indexes(self.filters.att(exact=("name", "Toto"), gt=("age", "20"), logic_bool="or")))

        # a value which is not of the type of the attribute is not matching
        self.assertEqual(list(), self.__indexes(self.filters.att(equal=("age", "twenty"))))

    # -----------------------------------------------------------------------

    def test_att_text(self):
        """The functions on texts compare the text of the value, whatever its type."""
        self.assertEqual([0, 1], self.__indexes(self.filters.att(exact=("age", "20"))))
        self.assertEqual([2], self.__indexes(self.filters.att(not_exact=("age", "20"))))
        self.assertEqual([0, 1, 2], self.__indexes(self.filters.att(contains=("age", "0"))))
        self.assertEqual([2], self.__indexes(self.filters.att(startswith=("age", "5"))))
        self.assertEqual([0, 1], self.__indexes(self.filters.att(regexp=("age", "^2"))))
        self.assertEqual(list(), self.__indexes(self.filters.att(exact=("age", "twenty"))))
        self.assertEqual([0, 1, 2], self.__indexes(self.filters.att(not_exact=("age", "twenty"))))

    # -----------------------------------------------------------------------

    def test_att_several_types(self):
        """The functions on numbers ignore an attribute which is not a number."""
        speaker = sppasCatReference("spk2")
        speaker.append(sppasRefAttribute("age", "30", "str"))
        self.__root(3).add_ref(speaker)

        self.assertEqual([0, 1, 2], self.__indexes(self.filters.att(gt=("age", "10"))))
        self.assertEqual([0, 1, 2], self.__indexes(self.filters.att(le=("age", "60"))))
        self.assertEqual([0, 1], self.__indexes(self.filters.att(equal=("age", "20"))))
        self.assertEqual([0, 1], self.__indexes(self.filters.att(iequal=("age", "20"))))
        self.assertEqual([2], self.__indexes(self.filters.att(not_equal=("age", "20"))))
        self.assertEqual(list(), self.__indexes(self.filters.att(gt=("name", "10"))))

        # the function on float ignores the attributes which are not float
        self.assertEqual(list(), self.__indexes(self.filters.att(fequal=("age", "20"))))

        # the functions on texts compare all of them
        self.assertEqual([3], self.__indexes(self.filters.att(exact=("age", "30"))))
        self.assertEqual([0, 1, 2, 3], self.__indexes(self.filters.att(endswith=("age", "0"))))

    # -----------------------------------------------------------------------

    def test_values(self):
        """The values say which functions were applied."""
        res = self.filters.path(endswith="corpus-a") & self.filters.extension(iexact=".wav")
        self.assertEqual([0], self.__indexes(res))
        filename = list(res)[0]
        self.assertEqual({"endswith = corpus-a", "iexact = .wav"}, set(res.get_value(filename)))

        res = self.filters.name(exact="CD_two") | self.filters.extension(iexact=".txt")
        self.assertEqual([2, 3], self.__indexes(res))

        res = self.filters.att(equal=("age", "20"))
        for filename in res:
            self.assertEqual(["equal = ('age', '20')"], res.get_value(filename))

    # -----------------------------------------------------------------------

    def test_errors(self):
        with self.assertRaises(KeyError):
            self.filters.path(equal="corpus")
        with self.assertRaises(KeyError):
            self.filters.att(state=("age", "20"))
        with self.assertRaises(ValueError):
            self.filters.name(exact="AB_one", logic_bool="xor")
        with self.assertRaises(TypeError):
            self.filters.name(exact=1)

# ---------------------------------------------------------------------------


class TestFiltersArguments(FolderTestCase):
    """The arguments of any filter: the functions, and how to combine them."""

    def setUp(self):
        super().setUp()
        wkp = sppasWorkspace()
        wkp.add_file(self.write("content", "abc.wav"))
        ref = sppasCatReference("abc")
        wkp.paths[0][0].add_ref(ref)
        self.f = sppasFileDataFilters(wkp)

    # -----------------------------------------------------------------------

    def test_logic_bool(self):
        for name in ("path", "root", "file", "name", "ref"):
            with self.subTest(name=name):
                function = getattr(self.f, name)
                self.assertEqual(1, len(function(contains="", icontains="unknown", logic_bool="or")))
                self.assertEqual(0, len(function(contains="", icontains="unknown", logic_bool="and")))
                self.assertEqual(0, len(function(contains="", icontains="unknown")))

    # -----------------------------------------------------------------------

    def test_unknown_function(self):
        for name in ("path", "root", "file", "name", "extension", "ref", "att"):
            with self.subTest(name=name):
                with self.assertRaises(sppasKeyError):
                    getattr(self.f, name)(unknown="abc")

    # -----------------------------------------------------------------------

    def test_values(self):
        for name in ("path", "root", "file", "name", "ref"):
            with self.subTest(name=name):
                result = getattr(self.f, name)(contains="")
                self.assertEqual([["contains = "]], [result.get_value(fn) for fn in result])

    # -----------------------------------------------------------------------

    def test_result_after_a_change_of_state(self):
        result = self.f.name(exact="abc")
        for fn in result:
            fn.set_state(States().CHECKED)
        self.assertEqual(1, len(result & self.f.extension(exact=".WAV")))
