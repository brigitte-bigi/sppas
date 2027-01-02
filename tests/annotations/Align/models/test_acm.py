# -*- coding:utf-8 -*-
"""
:filename: sppas.src.annotations.Align.models.test.test_acm.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary: Tests of acoustic models.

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

import unittest
import os.path
import copy
import shutil

from sppas.core.config import symbols
from sppas.core.config import paths
from sppas.src.utils.compare import sppasCompare
from sppas.src.utils.fileutils import sppasFileUtils
from sppas.core.config import sppasLogSetup
from sppas.src.resources import sppasMapping
from sppas.src.resources import sppasVocabulary

from sppas.src.annotations.Align.models.acm.acmodel import sppasAcModel
from sppas.src.annotations.Align.models.acm.acmodelhtkio import sppasHtkIO
from sppas.src.annotations.Align.models.acm.hmm import sppasHMM
from sppas.src.annotations.Align.models.acm.htktrain import sppasHTKModelTrainer
from sppas.src.annotations.Align.models.acm.htktrain import sppasDataTrainer
from sppas.src.annotations.Align.models.acm.htktrain import sppasPhoneSet
from sppas.src.annotations.Align.models.acm.htktrain import sppasTrainingCorpus
from sppas.src.annotations.Align.models.acm.htktrain import sppasHTKModelInitializer
from sppas.src.annotations.Align.models.acm.tiedlist import sppasTiedList

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

TEMP = sppasFileUtils().set_random()
MODEL_PATH = os.path.join(paths.resources, "models")
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))), "data")

SIL_PHON = list(symbols.phone.keys())[list(symbols.phone.values()).index("silence")]
SIL_ORTHO = list(symbols.ortho.keys())[list(symbols.ortho.values()).index("silence")]

# ---------------------------------------------------------------------------


class TestTrainer(unittest.TestCase):

    def setUp(self):
        self._lgs = sppasLogSetup(0)
        self._lgs.stream_handler()
        if os.path.exists(TEMP) is True:
            shutil.rmtree(TEMP)
        os.mkdir(TEMP)
        shutil.copytree(os.path.join(DATA, "protos"),
                        os.path.join(TEMP, "protos"))

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def test_add_corpus(self):
        corpus = sppasTrainingCorpus()

        nb = corpus.add_corpus(os.path.join(paths.samples, "samples-eng"))
        self.assertEqual(1, nb)

        nb = corpus.add_corpus(os.path.join(paths.samples, "samples-ita"))
        self.assertEqual(4, nb)

        corpus.add_corpus(paths.samples)
        self.assertGreater(len(corpus.transfiles), 30)
        self.assertEqual(0, len(corpus.phonfiles))
        self.assertEqual(0, len(corpus.alignfiles))

    # -----------------------------------------------------------------------

    def test_datatrainer(self):
        datatrainer = sppasDataTrainer()
        datatrainer.create()
        self.assertEqual(datatrainer.check(), None)

        dire = datatrainer.workdir
        self.assertTrue(os.path.exists(dire))
        datatrainer.delete()
        self.assertFalse(os.path.exists(dire))

    # -----------------------------------------------------------------------

    def test_phoneset(self):
        pho = sppasPhoneSet()
        self.assertEqual(5, len(pho))
        pho.add_from_dict(os.path.join(paths.resources, "dict", "fra.dict"))
        self.assertEqual(38, len(pho))  # sp is missing
        pho.save(os.path.join(TEMP, "monophones"))

        pho2 = sppasPhoneSet(os.path.join(TEMP, "monophones"))
        for phone in pho.get_list():
            self.assertTrue(pho2.is_in(phone))
        for phone in pho2.get_list():
            self.assertTrue(pho.is_in(phone))

        os.remove(os.path.join(TEMP, "monophones"))

    # -----------------------------------------------------------------------

    def test_trainingcorpus(self):
        corpus = sppasTrainingCorpus()

        self.assertEqual(corpus.phonemap.map_entry('#'), "#")

        corpus.fix_resources(dict_file=os.path.join(paths.resources,
                                                    "dict",
                                                    "nan.dict"))
        self.assertEqual(len(corpus.monophones), 43)

        corpus.fix_resources(dict_file=os.path.join(paths.resources,
                                                    "dict",
                                                    "nan.dict"),
                             mapping_file=os.path.join(paths.resources,
                                                       "models",
                                                       "models-nan",
                                                       "monophones.repl"))
        self.assertEqual(corpus.phonemap.map_entry(SIL_ORTHO), SIL_PHON)

        self.assertTrue(corpus.add_file(os.path.join(DATA, "F_F_B003-P8-palign.TextGrid"),
                                        os.path.join(DATA, "F_F_B003_P8.wav")))
        self.assertFalse(corpus.add_file("toto", "toto"))

        corpus.datatrainer.delete()

    # -----------------------------------------------------------------------

    def test_initializer_without_corpus(self):
        corpus = sppasTrainingCorpus()
        workdir = os.path.join(TEMP, "working")
        os.mkdir(workdir)
        shutil.copy(os.path.join(DATA, "protos", "vFloors"), workdir)

        initial = sppasHTKModelInitializer(corpus, workdir)
        corpus.datatrainer.protodir = os.path.join(DATA, "protos")
        initial.create_model()

    # -----------------------------------------------------------------------

    def test_trainer_without_data(self):
        trainer = sppasHTKModelTrainer()
        model = trainer.training_recipe()
        self.assertEqual(len(model.get_hmms()), 0)

    # def test_trainer_with_data(self):
    #     setup_logging(1, None)
    #     corpus = sppasTrainingCorpus()
    #     corpus.fix_resources(dictfile=os.path.join(paths.resources, "dict", "fra.dict"),
    #                          mappingfile=os.path.join(paths.resources, "models", "models-fra", "monophones.repl"))
    #     corpus.lang = "fra"
    #     corpus.datatrainer.protodir = os.path.join(DATA, "protos")
    #     corpus.add_file(os.path.join(DATA, "F_F_B003-P8-palign.TextGrid"), os.path.join(DATA, "F_F_B003_P8.wav"))
    #     corpus.add_file(os.path.join(DATA, "track_0001-phon.xra"), os.path.join(DATA, "track_0001.wav"))
    #     corpus.add_corpus(os.path.join(paths.samples, "samples-fra"))
    #
    #     trainer = sppasHTKModelTrainer(corpus)
    #     acmodel = trainer.training_recipe(delete=True)
    #     self.assertEqual(len(acmodel), 41)

# ---------------------------------------------------------------------------


class TestTiedList(unittest.TestCase):

    def setUp(self):
        self.tiedlist = sppasTiedList()
        self.tiedlist.add_observed("a-b+c")
        self.tiedlist.add_observed("d-e+f")
        self.tiedlist.add_tied("x-b+c", "a-b+c")
        self.tiedlist.add_tied("y-b+c", "a-b+c")
        self.tiedlist.add_tied("x-e+f", "d-e+f")

    # -----------------------------------------------------------------------

    def test_remove(self):
        self.tiedlist.remove("a-b+c")
        self.assertEqual(["d-e+f"], self.tiedlist.observed)
        self.assertEqual({"x-b+c": "a-b+c", "y-b+c": "a-b+c", "x-e+f": "d-e+f"}, self.tiedlist.tied)

        self.tiedlist.remove("x-b+c")
        self.assertEqual({"y-b+c": "a-b+c", "x-e+f": "d-e+f"}, self.tiedlist.tied)

    # -----------------------------------------------------------------------

    def test_remove_and_propagate(self):
        """The entries which are tied with the removed one are removed too."""
        self.tiedlist.remove("a-b+c", propagate=True)
        self.assertEqual(["d-e+f"], self.tiedlist.observed)
        self.assertEqual({"x-e+f": "d-e+f"}, self.tiedlist.tied)

# ---------------------------------------------------------------------------


class TestsppasAcModel(unittest.TestCase):

    def setUp(self):
        self.hmmdefs = os.path.join(MODEL_PATH, "models-jpn")
        self.acmodel = sppasHtkIO()
        self.acmodel.read(self.hmmdefs)
        if os.path.exists(TEMP) is True:
            shutil.rmtree(TEMP)
        os.mkdir(TEMP)

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def test_get_hmm(self):
        with self.assertRaises(ValueError):
            self.acmodel.get_hmm('Q')
        Nhmm = self.acmodel.get_hmm('N')
        self.__test_states(Nhmm.definition['states'])
        self.__test_transition(Nhmm.definition['transition'])

    # -----------------------------------------------------------------------

    def test_append_hmm(self):
        with self.assertRaises(TypeError):
            self.acmodel.append_hmm({'toto': None})

        n_hmm = self.acmodel.get_hmm('N')
        with self.assertRaises(ValueError):
            self.acmodel.append_hmm(n_hmm)

        new_hmm = copy.deepcopy(n_hmm)
        new_hmm.name = "NewN"
        self.acmodel.append_hmm(new_hmm)

    # -----------------------------------------------------------------------

    def test_pop_hmm(self):
        self.acmodel.pop_hmm("N")
        with self.assertRaises(ValueError):
            self.acmodel.get_hmm("N")
    #
    # def test_load_hmm(self):
    #     hmm = sppasHMM()
    #     hmm.load(os.path.join(DATA, "N-hmm"))
    #     self.__test_states(hmm.definition['states'])
    #     self.__test_transition(hmm.definition['transition'])
    #
    # def test_save_hmm(self):
    #     sp = sppasCompare()
    #     hmm = sppasHMM()
    #     hmm.load(os.path.join(DATA, "N-hmm"))
    #     hmm.save(os.path.join(TEMP, "N-hmm-copy"))
    #     newhmm = sppasHMM()
    #     newhmm.load(os.path.join(TEMP, "N-hmm-copy"))
    #     self.assertEqual(hmm.name, newhmm.name)
    #     self.assertTrue(sp.equals(hmm.definition, newhmm.definition))

    # -----------------------------------------------------------------------

    def test_fill(self):
        sp = sppasCompare()
        acmodel1 = sppasHtkIO()
        acmodel1.read_macros_hmms([os.path.join(DATA, "1-hmmdefs")])
        ahmm1 = acmodel1.get_hmm('a')
        a1transition = [macro["transition"] for macro in acmodel1.get_macros() if macro.get('transition', None)][0]

        acmodel1.fill_hmms()
        self.assertTrue(sp.equals(ahmm1.definition['transition'], a1transition['definition']))

    # -----------------------------------------------------------------------

    def test_no_merge(self):
        nbhmms = len(self.acmodel.get_hmms())

        # Try to merge with the same model!
        acmodel2 = sppasHtkIO()
        acmodel2.read(self.hmmdefs)

        (appended, interpolated, keeped, changed) = acmodel2.merge_model(self.acmodel, gamma=1.)
        self.assertEqual(interpolated, 0)
        self.assertEqual(appended, 0)
        self.assertEqual(keeped, nbhmms)
        self.assertEqual(changed, 0)

        (appended, interpolated, keeped, changed) = acmodel2.merge_model(self.acmodel, gamma=0.5)
        self.assertEqual(interpolated, nbhmms)
        self.assertEqual(appended, 0)
        self.assertEqual(keeped, 0)
        self.assertEqual(changed, 0)

        (appended, interpolated, keeped, changed) = acmodel2.merge_model(self.acmodel, gamma=0.)
        self.assertEqual(interpolated, 0)
        self.assertEqual(appended, 0)
        self.assertEqual(keeped, 0)
        self.assertEqual(changed, nbhmms)

        # Try to merge with a different MFCC parameter kind model...
        acmodel2 = sppasHtkIO()
        acmodel2.read_macros_hmms([os.path.join(MODEL_PATH, "models-cat", "hmmdefs")])
        with self.assertRaises(TypeError):
            acmodel2.merge_model(self.acmodel, gamma=1.)

    # -----------------------------------------------------------------------

    def test_merge(self):
        acmodel1 = sppasHtkIO()
        acmodel1.read_macros_hmms([os.path.join(DATA, "1-hmmdefs")])
        acmodel2 = sppasHtkIO()
        acmodel2.read_macros_hmms([os.path.join(DATA, "2-hmmdefs")])

        (appended, interpolated, keeped, changed) = acmodel2.merge_model(acmodel1, gamma=0.5)
        self.assertEqual(interpolated, 2)  # acopy, a
        self.assertEqual(appended, 1)      # i
        self.assertEqual(keeped, 1)        # e
        self.assertEqual(changed, 0)

        self.__test_states(acmodel2.get_hmm('a').definition['states'])
        self.__test_transition(acmodel2.get_hmm('a').definition['transition'])

    # -----------------------------------------------------------------------

    def test_replace_phones(self):
        sp = sppasCompare()
        acmodel1 = sppasHtkIO()
        acmodel1.read(os.path.join(MODEL_PATH, "models-fra"))
        acmodel1.replace_phones(reverse=False)
        acmodel1.replace_phones(reverse=True)

        acmodel2 = sppasHtkIO()
        acmodel2.read(os.path.join(MODEL_PATH, "models-fra"))

        for h1 in acmodel1.get_hmms():
            h2 = acmodel2.get_hmm(h1.name)
            self.assertTrue(sp.equals(h1.definition['transition'], h2.definition['transition']))
            self.assertTrue(sp.equals(h1.definition['states'], h2.definition['states']))

    # -----------------------------------------------------------------------

    def test_monophones(self):
        acmodel1 = sppasHtkIO()
        acmodel1.read(os.path.join(MODEL_PATH, "models-fra"))
        acmodel2 = acmodel1.extract_monophones()
        parser = sppasHtkIO()
        parser.set(acmodel2)
        parser.write(os.path.join(TEMP, 'fra-mono'))
        self.assertTrue(os.path.isfile(os.path.join(TEMP, 'fra-mono', 'hmmdefs')))
        self.assertTrue(os.path.isfile(os.path.join(TEMP, 'fra-mono', 'monophones.repl')))
        self.assertFalse(os.path.isfile(os.path.join(TEMP, 'fra-mono', 'tiedlist')))

        self.assertEqual(len(acmodel2.get_hmms()), 38)
        self.assertEqual(len(acmodel2), 38)

    # -----------------------------------------------------------------------

    def __test_transition(self, transition):
        self.assertEqual(transition['dim'], 5)
        matrix = transition['matrix']
        for i in range(len(matrix)-1):
            # the last vector is always 0.!
            vector = matrix[i]
            self.assertEqual(1.0, round(sum(vector), 4))

    def __test_states(self, states):
        for item in states:  # a dict
            state = item['state']
            streams = state['streams']
            for s in streams:  # a list
                mixtures = s['mixtures']
                for mixture in mixtures:  # a list of dict
                    # self.assertEqual(type(mixture['weight']),float)
                    pdf = mixture['pdf']
                    self.assertEqual(pdf['mean']['dim'], 25)
                    self.assertEqual(len(pdf['mean']['vector']), 25)
                    self.assertEqual(pdf['covariance']['variance']['dim'], 25)
                    self.assertEqual(len(pdf['covariance']['variance']['vector']), 25)
                    self.assertEqual(type(pdf['gconst']), float)

# ---------------------------------------------------------------------------


class TestAcmResources(FolderTestCase):
    """The phonemes, the dictionary and the mapping table of an acoustic model."""

    def test_phoneset(self):
        """The case of a phoneme is kept, in the file too."""
        phones = sppasPhoneSet()
        self.assertEqual(["#", "dummy", "laugh", "noise", "sil"], phones.get_list())
        phones.add_from_dict(self.write("chat [] S a\nça [] s a\n", "fra.dict"))
        self.assertTrue(phones.is_in("S"))
        self.assertTrue(phones.is_in("s"))
        self.assertFalse(phones.is_in("A"))

        phones.save(self.path_of("monophones"))
        saved = sppasPhoneSet(self.path_of("monophones"))
        self.assertEqual(sorted(phones.get_list()), sorted(saved.get_list()))

    # -----------------------------------------------------------------------

    def test_check_as_htk_phone(self):
        """A phone is in ASCII, it does not start by a digit, "-" nor "+", and there is no whitespace around it."""
        for phone in ("a", "S", "a~", "A/", "{", "e2", "sil"):
            self.assertTrue(sppasPhoneSet.check_as_htk_phone(phone), phone)
        for phone in ("9", "2a", "-a", "+a", "", " ", " a", "a ", "é", "ə"):
            self.assertFalse(sppasPhoneSet.check_as_htk_phone(phone), phone)

    # -----------------------------------------------------------------------

    def test_fix_resources(self):
        """The vocabulary, the dictionary and the monophones are created from the given files."""
        corpus = sppasTrainingCorpus(lang="fra")
        self.addCleanup(corpus.datatrainer.delete)
        corpus.fix_resources(
            dict_file=self.write("neuf [] n 9 f\ndeux [] d 2\ndeux(2) [] d 9\nChat [] S a\n", "fra.dict"),
            mapping_file=self.write("oe 9\neu 2\n", "monophones.repl"))

        self.assertEqual("oe", corpus.phonemap.map_entry("9"))
        self.assertEqual(SIL_PHON, corpus.phonemap.map_entry(SIL_ORTHO))
        self.assertEqual(["chat", "deux", "neuf"], sorted(sppasVocabulary(corpus.vocabfile, nodump=True)))
        with open(corpus.dictfile, encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\ndeux [deux] d eu\ndeux(2) [deux] d oe\nneuf [neuf] n oe f\n",
                             fd.read())
        saved = sppasPhoneSet(corpus.phonesfile)
        for phone in ("S", "a", "d", "eu", "f", "n", "oe", SIL_PHON):
            self.assertTrue(saved.is_in(phone))
        for phone in ("2", "9", ""):
            self.assertFalse(saved.is_in(phone))

    # -----------------------------------------------------------------------

    def test_replace_phones(self):
        """The phonemes of the monophones, biphones and triphones are mapped, then they are mapped back."""
        table = sppasMapping()
        table.add("oe", "9")
        table.add("eu", "2")
        model = sppasAcModel()
        model.set_repllist(table)
        names = ["oe", "b-oe+t", "eu+t", "b-oe", "sil", "sp"]
        for name in names:
            hmm = sppasHMM(name)
            hmm.create_proto(25)
            hmm.set_name(name)
            model.append_hmm(hmm)
        model.get_tiedlist().add_observed("b-oe+t")
        model.get_tiedlist().add_tied("d-eu+t", "b-oe+t")

        for reverse, expected, observed, tied in (
                (False, ["9", "b-9+t", "2+t", "b-9", "sil", "sp"], ["b-9+t"], {"d-2+t": "b-9+t"}),
                (True, names, ["b-oe+t"], {"d-eu+t": "b-oe+t"})):
            model.replace_phones(reverse=reverse)
            self.assertEqual(expected, [hmm.get_name() for hmm in model.get_hmms()])
            self.assertEqual(observed, model.get_tiedlist().observed)
            self.assertEqual(tied, model.get_tiedlist().tied)
