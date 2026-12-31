# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_tailorphon.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the shell of the Tailorphon application.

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

    The app is one of the apps of swapp. Its help is tested with the help of
    every app. The classes of its model, of its view and of its controller
    are tested here, and so is its access to the provision of files.

"""

import csv
import html
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from whakerpy.htmlmaker import HTMLTree
from whakerpy.httpd.hpolicy import HTTPDPolicy
from whakerpy.webapp import WebSiteData

from sppas.core.config import cfg
from sppas.core.config import paths
from sppas.core.config import symbols
from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import sppasBaseProgress
from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis import sppasDictPronStats
from sppas.src.analysis.dictpronstats import FAR_MORE
from sppas.src.analysis.dictpronstats import FEWER
from sppas.src.analysis.dictpronstats import MORE
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.annotations.Syll import Syllabifier
from sppas.src.filters import sppasStringComparator
from sppas.src.resources import sppasDictPron
from sppas.ui.swapp.swapp_core.swapp_deposit_middleware import swappDepositMiddleware
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.swapp_core.swapps import WEB_APPLICATIONS
from sppas.ui.swapp.swapp_base.swapp_head import swappHeadNode
from sppas.ui.swapp.swapp_base.swapp_provision import swappBaseProvision
from sppas.ui.swapp.services.deposit import swappDepositSettings
from sppas.ui.swapp.services.deposit import swappDepositSpace
from sppas.ui.swapp.services.files import swappFilesManager
from sppas.ui.swapp.services.files.files_view import MSG_BROWSE
from sppas.ui.swapp.services.process import PROCESS_FIELD
from sppas.ui.swapp.services.process import swappProcess
from sppas.ui.swapp.services.process import swappProgressDialog
from sppas.ui.swapp.app_tailorphon import swappTailorphonWebData
from sppas.ui.swapp.app_tailorphon import swappTailorphonResponseRecipe
from sppas.ui.swapp.app_tailorphon.controllers.record_controller import swappTailorphonRecordController
from sppas.ui.swapp.app_tailorphon.models.action import swappAction
from sppas.ui.swapp.app_tailorphon.models.action_names import action_names
from sppas.ui.swapp.app_tailorphon.models.actions import tailorphon_actions
from sppas.ui.swapp.app_tailorphon.models.columns import tailorphon_columns
from sppas.ui.swapp.app_tailorphon.models.consultation_model import swappConsultationModel
from sppas.ui.swapp.app_tailorphon.models.corpus_model import swappCorpusModel
from sppas.ui.swapp.app_tailorphon.models.criteria import swappCriteria
from sppas.ui.swapp.app_tailorphon.models.csv_model import swappCSVModel
from sppas.ui.swapp.app_tailorphon.models.dictionary_state import swappDictionaryState
from sppas.ui.swapp.app_tailorphon.models.folder_model import swappFolderModel
from sppas.ui.swapp.app_tailorphon.models.history import swappHistory
from sppas.ui.swapp.app_tailorphon.models.ipa_model import swappIPAModel
from sppas.ui.swapp.app_tailorphon.models.loading_model import swappLoadingModel
from sppas.ui.swapp.app_tailorphon.models.modification_model import swappModificationModel
from sppas.ui.swapp.app_tailorphon.models.phonological_rule import swappPhonologicalRule
from sppas.ui.swapp.app_tailorphon.models.pronunciation_filters import swappPronunciationFilters
from sppas.ui.swapp.app_tailorphon.models.provision_model import swappProvisionModel
from sppas.ui.swapp.app_tailorphon.models.result import swappResult
from sppas.ui.swapp.app_tailorphon.models.rules_model import swappRulesModel
from sppas.ui.swapp.app_tailorphon.models.saving_model import swappSavingModel
from sppas.ui.swapp.app_tailorphon.models.search_model import swappSearchModel
from sppas.ui.swapp.app_tailorphon.models.suggestion_model import swappSuggestionModel
from sppas.ui.swapp.app_tailorphon.models.syllabification_model import swappSyllabificationModel
from sppas.ui.swapp.app_tailorphon.models.syllables import swappSyllables
from sppas.ui.swapp.app_tailorphon.models.verification_model import swappVerificationModel
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import swappTailorphonController
from sppas.ui.swapp.app_tailorphon.tailorphon_exc import swappRefusedAction
from sppas.ui.swapp.app_tailorphon.tailorphon_exc import swappRefusedFile
from sppas.ui.swapp.app_tailorphon.tailorphon_exc import swappTooLargeFile
from sppas.ui.swapp.app_tailorphon.tailorphon_extras import tailorphon_extras
from sppas.ui.swapp.app_tailorphon.tailorphon_model import swappTailorphonModel
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_ACTIONS
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_BUTTONS
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_COLUMNS
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_DOMAINS
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_ERRORS
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_FOUND
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_FUNCTIONS
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_KEPT_CHOICES
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_MENU_ACTIONS
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_NO_DICTIONARY
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_PROGRESS
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_QUESTIONS
from sppas.ui.swapp.app_tailorphon.tailorphon_msg import MSG_RESULT_COLUMNS
from sppas.ui.swapp.app_tailorphon.tailorphon_record import swappTailorphonRecord
from sppas.ui.swapp.app_tailorphon.tailorphon_view import swappTailorphonView
from sppas.ui.swapp.app_tailorphon.views.action_bar_view import swappActionBarView
from sppas.ui.swapp.app_tailorphon.views.base_part_view import swappBasePartView
from sppas.ui.swapp.app_tailorphon.views.criteria_view import swappCriteriaView
from sppas.ui.swapp.app_tailorphon.views.loading_view import swappLoadingView
from sppas.ui.swapp.app_tailorphon.views.menu_view import swappMenuView
from sppas.ui.swapp.app_tailorphon.views.message_view import swappMessageView
from sppas.ui.swapp.app_tailorphon.views.nodes.column_chooser_node import swappColumnChooserNode
from sppas.ui.swapp.app_tailorphon.views.nodes.pronunciation_node import swappPronunciationNode
from sppas.ui.swapp.app_tailorphon.views.nodes.table_node import swappTableNode
from sppas.ui.swapp.app_tailorphon.views.result_view import swappResultView

from tests.swapp.page_requests import main_of
from tests.swapp.page_requests import swappPageFields

# ---------------------------------------------------------------------------

# The actions on the dictionary which have a form.
WITH_FORM = [action.get_name() for action in tailorphon_actions.get_all() if action.has_form() is True]

# -----------------------------------------------------------------------


def syllables_of(language: str, entries: tuple) -> swappSyllables:
    """Return syllables.

    :param language: (str) The language whose rules gave them
    :param entries: (tuple) A token, one of its pronunciations and the limits of its syllables each

    """
    syllables = swappSyllables(language)
    for token, pronunciation, boundaries in entries:
        syllables.add(token, pronunciation, boundaries)

    return syllables

# -----------------------------------------------------------------------


def criteria_of(logic_bool: str, criteria: tuple) -> swappCriteria:
    """Return criteria.

    :param logic_bool: (str) The way they are combined
    :param criteria: (tuple) What each one bears on, its function, negated if it starts by "not_", and its value

    """
    created = swappCriteria(logic_bool)
    for column, predicate, value in criteria:
        created.append(column, predicate.removeprefix("not_"), value, predicate.startswith("not_"))

    return created

# ---------------------------------------------------------------------------


def resources_of(languages: list, fillers: bool = True, phonemes: bool = True, file_chooser: bool = True) -> dict:
    """Return what the resources of SPPAS allow, as the model says it.

    :param languages: (list) The languages which have a dictionary
    :param fillers: (bool) There is a dictionary of the fillers
    :param phonemes: (bool) There are the phonemes a dictionary in IPA requires
    :param file_chooser: (bool) A window can choose a file

    """
    return {"languages": languages, "fillers": fillers, "phonemes": phonemes, "file_chooser": file_chooser}

# ---------------------------------------------------------------------------


class TestTailorphonApp(unittest.TestCase):
    """The shell of the Tailorphon application."""

    def test_it_is_in_the_list_of_the_apps(self):
        """The app is declared, shown, and it answers its page."""
        declared = list()
        for app in WEB_APPLICATIONS:
            if app.name == "Tailorphon":
                declared.append(app)
        self.assertEqual(1, len(declared))
        self.assertIs(swappTailorphonWebData, declared[0].bakery)
        self.assertTrue(declared[0].show)

        with mock.patch.object(swapp_settings, "served_locally", True):
            data = swappTailorphonWebData()
            self.assertTrue(data.is_page("tailorphon.html"))
            self.assertIsInstance(data.bake_response("tailorphon.html"), swappTailorphonResponseRecipe)
            self.assertIsNone(data.bake_response("plugins.html"))

    # -----------------------------------------------------------------------

    @mock.patch.object(swappLoadingModel, "get_langlist", new=mock.Mock(return_value=["fra"]))
    def test_the_page_at_first(self):
        """The menu, the files, the actions to import, to open and to create, the criteria, each hidden; the text."""
        recipe = swappTailorphonResponseRecipe()
        self.assertIn(swapp_settings.css + "app_tailorphon.css", recipe.bake(dict()))
        menu_start = '<form id="{}" method="post" class="wrap-panel" aria-label="Menu of Tailorphon" novalidate>'
        menu_start = menu_start.format("tailorphon_form")
        for events, opening, creating in ((dict(), False, False),
                                          ({"event_bake": "open"}, True, False),
                                          ({"event_bake": "create"}, False, True)):
            main = main_of(recipe.bake(events))
            import_panel = main.find('<fieldset id="tailorphon_import_panel" hidden>')
            open_legend = main.find("Open a dictionary")
            create_legend = main.find("Create a dictionary")
            files = main.find('<section id="tailorphon_files_panel" hidden>')
            positions = (
                main.find(menu_start),
                files,
                main.find('<section id="files_deposit"'),
                import_panel,
                open_legend,
                create_legend,
                main.find('<section id="tailorphon_criteria" hidden>'),
                main.find('<section id="tailorphon_action_bar" aria-label="Actions on the dictionary" hidden>'),
                main.find("Tailorphon shows a pronunciation dictionary")
            )
            for position in positions:
                self.assertGreaterEqual(position, 0)
            self.assertEqual(sorted(positions), list(positions))

            # Each action is shown only when the user asked for it with the menu.
            open_fieldset = main.rfind("<fieldset", 0, open_legend)
            create_fieldset = main.rfind("<fieldset", 0, create_legend)
            hidden_open = '<fieldset id="tailorphon_open_panel" hidden>'
            hidden_create = '<fieldset id="tailorphon_create_panel" hidden>'
            self.assertEqual(opening is False, main.startswith(hidden_open, open_fieldset))
            self.assertEqual(creating is False, main.startswith(hidden_create, create_fieldset))

            # Only the button of the part shown says it is expanded.
            expanded = 0
            if len(events) > 0:
                expanded = 1
            self.assertEqual(expanded, main.count('aria-expanded="true"'))

# ---------------------------------------------------------------------------


class TestModelProvision(unittest.TestCase):
    """The access of Tailorphon to the provision of files."""

    def test_it_is_the_access_of_any_app(self):
        """It derives from the base class of swapp, which is tested on its own."""
        self.assertTrue(issubclass(swappProvisionModel, swappBaseProvision))

    # -----------------------------------------------------------------------

    def test_the_folder_of_the_session_is_given(self):
        """It is given to the provision of files; what is not a name is refused."""
        manager = swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier)
        provision = swappProvisionModel(manager)
        with self.assertRaises(sppasTypeError):
            provision.set_deposit_folder(None)
        with mock.patch.object(swappFilesManager, "set_deposit_folder") as given:
            provision.set_deposit_folder("deposit_folder")
            given.assert_called_once_with("deposit_folder")

# ---------------------------------------------------------------------------


class TestTailorphonModel(unittest.TestCase):
    """The classes of the model, among them the ones whose treatments are not written yet."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="test_tailorphon_")
        self.temporary = mock.patch.object(tempfile, "tempdir", self.root)
        self.temporary.start()

    def tearDown(self):
        self.temporary.stop()
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_a_file_of_the_session_which_is_damaged(self):
        """Whatever is wrong in it, the exception is the one of a file which can't be read."""
        folder = swappFolderModel("")
        name = folder.make()
        dictionary = sppasDictPron()
        dictionary.add_pron("bol", "b-O-l")
        folder.write_dictionary(dictionary, swappDictionaryState("/a/fra.dict", True, "fra", "", False))

        # It is not JSON, it has no entry, a value or the whole content is of a wrong type, it is not UTF-8.
        for content in (b"{", b"{}", b'{"filename": 1, "saved": 1, "language": 1, "code": 1, "imported": 1}',
                        b"[1]", b"\xff"):
            for filename, operation in (("dictionary.json", "read_state"), ("syllables.json", "read_syllables"),
                                        ("history.json", "read_history"), ("result.json", "read_result")):
                # An empty history and an empty object are the same thing.
                if (filename, content) == ("history.json", b"{}"):
                    continue
                with open(os.path.join(swappDepositSettings().space, name, filename), "wb") as fd:
                    fd.write(content)
                with self.subTest(filename=filename, content=content):
                    with self.assertRaises(sppasIOError):
                        getattr(swappFolderModel(name), operation)()

        for content in (b"\xff", b"<?xml version='1.0'?>"):
            with open(os.path.join(swappDepositSettings().space, name, "dictionary.dict"), "wb") as fd:
                fd.write(content)
            with self.subTest(content=content):
                with self.assertRaises(sppasIOError):
                    swappFolderModel(name).read_dictionary()

    # -----------------------------------------------------------------------

    def test_a_file_of_the_session_which_cannot_be_written(self):
        """The error of the system is the one of a file which can't be written, and what was is still there."""
        folder = swappFolderModel("")
        folder.make()
        dictionary = sppasDictPron()
        dictionary.add_pron("bol", "b-O-l")
        folder.write_dictionary(dictionary, swappDictionaryState("/a/fra.dict", True, "fra", "", False))
        other = sppasDictPron()
        other.add_pron("vol", "v-O-l")
        with mock.patch.object(swappDepositSpace, "put", side_effect=OSError):
            with self.assertRaises(sppasIOError):
                folder.write_dictionary(other, swappDictionaryState("/a/a.dict", True, "fra", "", False))
        self.assertEqual(["bol"], list(folder.read_dictionary()))
        with self.assertRaises(sppasIOError):
            folder.put_file(os.path.join(self.root, "missing.dict"))

    # -----------------------------------------------------------------------

    def test_a_dictionary_which_cannot_be_read(self):
        """A file which is not a dictionary is not loaded, in X-SAMPA or in IPA."""
        folder = swappFolderModel("")
        folder.make()
        model = swappLoadingModel(folder)
        phonemes = swappConsultationModel.get_phonemes()
        for content in (b"\xff", b"<?xml version='1.0'?>"):
            filename = os.path.join(self.root, "a.dict")
            with open(filename, "wb") as fd:
                fd.write(content)
            for given in (list(), phonemes):
                with self.subTest(content=content, ipa=len(given) > 0):
                    with self.assertRaises(sppasIOError):
                        model._swappLoadingModel__read(filename, given, mock.Mock())
            os.remove(filename)
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_the_folder_of_the_session(self):
        """It is a deposit folder; it holds the dictionary, and what is written with it."""
        with self.assertRaises(sppasTypeError):
            swappFolderModel(swappFolderModel(""))

        # Nothing stands in a folder which was not asked for, and none is made.
        folder = swappFolderModel("")
        self.assertFalse(folder.has_dictionary())
        for operation in (folder.read_state, folder.read_dictionary):
            with self.assertRaises(IOError):
                operation()
        with self.assertRaises(IOError):
            folder.write_dictionary(sppasDictPron(), swappDictionaryState("a.dict", True, "", "", False))
        self.assertEqual(list(), os.listdir(self.root))

        name = folder.make()
        self.assertEqual([name], os.listdir(swappDepositSettings().space))
        self.assertEqual(name, folder.make())
        self.assertEqual(name, swappFolderModel(name).make())
        self.assertFalse(folder.has_dictionary())

        # A name which is not the one of a deposit folder is answered by a new folder.
        self.assertNotIn(swappFolderModel("../resources").make(), ("", "../resources", name))

        dictionary = sppasDictPron()
        dictionary.add_pron("petit", "p-@-t-i")
        dictionary.add_pron("petit", "p-t-i")
        folder.write_dictionary(dictionary, swappDictionaryState("/a/fra.dict", True, "fra", "", False))
        folder = swappFolderModel(name)
        self.assertTrue(folder.has_dictionary())
        self.assertEqual("p-@-t-i|p-t-i", folder.read_dictionary().get("petit"))
        self.assertEqual(swappDictionaryState("/a/fra.dict", True, "fra", "", False).serialize(),
                         folder.read_state().serialize())

        # What cannot be written leaves what was.
        other = sppasDictPron()
        other.add_pron("small", "s-m-O:-l")
        with mock.patch.object(sppasDictPron, "save_as_ascii", return_value=False):
            with self.assertRaises(IOError):
                folder.write_dictionary(other, swappDictionaryState("/a/eng.dict", False, "eng", "", False))
        put = swappDepositSpace.put

        def refuses_the_state(space, where, what, content, overwrite=False):
            if what.endswith(".json"):
                return False, "refused"
            return put(space, where, what, content, overwrite)

        with mock.patch.object(swappDepositSpace, "put", refuses_the_state):
            with self.assertRaises(IOError):
                folder.write_dictionary(other, swappDictionaryState("/a/eng.dict", False, "eng", "", False))
        self.assertEqual(swappDictionaryState("/a/fra.dict", True, "fra", "", False).serialize(),
                         folder.read_state().serialize())
        self.assertEqual("p-@-t-i|p-t-i", folder.read_dictionary().get("petit"))
        self.assertEqual(1, len(folder.read_dictionary()))

    # -----------------------------------------------------------------------

    def test_the_syllables(self):
        """There are none at first; they are taken out alone, and the dictionary stays as it is."""
        folder = swappFolderModel("")
        folder.make()
        dictionary = sppasDictPron()
        dictionary.add_pron("bol", "b-O-l")
        dictionary.add_pron("été", "e-t-e")
        state = swappDictionaryState("/a/fra.dict", True, "fra")
        folder.write_dictionary(dictionary, state)
        self.assertEqual(swappSyllables().serialize(), folder.read_syllables().serialize())
        folder.clear()

        folder.write_syllables(syllables_of("fra", (("été", "e-t-e", [[0, 0], [1, 2]]),)))
        syllables = folder.read_syllables()
        self.assertEqual("fra", syllables.get_language())
        self.assertEqual([[0, 0], [1, 2]], syllables.get("été", "e-t-e"))
        self.assertTrue(syllables.has("été", "e-t-e"))
        self.assertFalse(syllables.has("été", "e-t"))
        self.assertEqual(list(), syllables.get("bol", "b-O-l"))

        # What cannot be taken out is said.
        with mock.patch.object(swappDepositSpace, "remove", return_value=False):
            with self.assertRaises(IOError):
                folder.clear()
        folder.clear()
        self.assertEqual(swappSyllables().serialize(), folder.read_syllables().serialize())
        self.assertEqual(2, len(folder.read_dictionary()))
        self.assertEqual(state.serialize(), folder.read_state().serialize())

    # -----------------------------------------------------------------------

    def test_the_result(self):
        """It is the last one, with the task which found it and what it was given; it goes with the dictionary."""
        folder = swappFolderModel("")
        name = folder.make()
        self.assertEqual("", folder.read_result().get_task())
        self.assertEqual(0, folder.read_result().get_nb_rows())

        counted = swappResult("minimal_pairs")
        counted.set_counted(2000, 45000)
        counted.filename = "/a/pairs.csv"
        for result in (swappResult("look_up", {"token": "r&b"}, [("r&b", "E-R")]),
                       swappResult("distribution", {"n": "2", "unit": "phonemes"}, [("a-b", "3")]),
                       counted, swappResult("suspicious_pronunciations", {"fewer": "0.5"})):
            folder.write_result(result)
            self.assertEqual(result.serialize(), swappFolderModel(name).read_result().serialize())

        # What cannot be written leaves what was.
        with mock.patch.object(swappDepositSpace, "put", return_value=(False, "refused")):
            with self.assertRaises(IOError):
                folder.write_result(swappResult("homophones"))
        self.assertEqual("suspicious_pronunciations", folder.read_result().get_task())

        folder.clear()
        self.assertEqual(swappResult().serialize(), folder.read_result().serialize())

    # -----------------------------------------------------------------------

    def test_the_history(self):
        """It is written with the dictionary, both or neither, and it goes with the dictionary it belongs to."""
        folder = swappFolderModel("")
        folder.make()
        dictionary = sppasDictPron()
        dictionary.add_pron("bol", "b-O-l")
        dictionary.add_pron("été", "e-t-e")
        folder.write_dictionary(dictionary, swappDictionaryState("/a/fra.dict", True, "fra", "", False))
        self.assertEqual(0, len(folder.read_history()))

        history = swappHistory()
        history.put("été", ["e-t-e", "E-t-e"])
        dictionary.remove("été")
        folder.write_removal(dictionary, history)
        self.assertEqual([["été", ["e-t-e", "E-t-e"]]], folder.read_history().serialize())
        self.assertEqual(["bol"], list(folder.read_dictionary()))
        self.assertEqual(swappDictionaryState("/a/fra.dict", False, "fra", "", False).serialize(),
                         folder.read_state().serialize())

        # One of the two cannot be written: the other one is the one which was.
        put = swappDepositSpace.put
        history.put("bol", ["b-O-l"])
        dictionary.remove("bol")
        for refused in ("history.json", "dictionary.dict", "dictionary.json"):
            def refuses(space, where, what, content, overwrite=False):
                if what == refused:
                    return False, "refused"
                return put(space, where, what, content, overwrite)

            with mock.patch.object(swappDepositSpace, "put", refuses):
                with self.assertRaises(IOError):
                    folder.write_removal(dictionary, history)
            self.assertEqual([["été", ["e-t-e", "E-t-e"]]], folder.read_history().serialize())
            self.assertEqual(["bol"], list(folder.read_dictionary()))

        # A dictionary can lose its last token.
        folder.write_removal(dictionary, history)
        self.assertEqual(0, len(folder.read_dictionary()))
        self.assertEqual(2, len(folder.read_history()))

        folder.clear()
        self.assertEqual(0, len(folder.read_history()))

    # -----------------------------------------------------------------------

    def test_a_search_writes_nothing(self):
        """The files of the folder are the same ones, and the next request reads the same dictionary."""
        folder = swappFolderModel("")
        name = folder.make()
        dictionary = sppasDictPron()
        dictionary.add_pron("bol", "b-O-l")
        dictionary.add_pron("petit", "p-@-t-i")
        folder.write_dictionary(dictionary, swappDictionaryState("/a/fra.dict", True, "fra", "", False))
        where = os.path.join(swappDepositSettings().space, name)
        before = sorted(os.listdir(where))
        consultation = swappConsultationModel(folder)
        self.assertEqual([("petit", "p-@-t-i")], consultation.look_up("petit"))
        self.assertEqual(list(), consultation.get_homophones())
        self.assertEqual(list(), consultation.get_minimal_pairs())
        self.assertEqual(list(), consultation.get_orthographic_neighbors("petit"))
        self.assertEqual(list(), consultation.get_pronunciation_neighbors("petit"))
        self.assertEqual(5, len(consultation.get_distribution(2, "phonemes")))
        self.assertEqual(list(), swappVerificationModel(folder).get_suspicious_pronunciations(
            swappVerificationModel.get_default_thresholds()))

        self.assertEqual(before, sorted(os.listdir(where)))
        self.assertEqual(2, len(swappFolderModel(name).read_dictionary()))

    # -----------------------------------------------------------------------

    def test_what_is_not_written_yet_in_the_folder_of_the_session(self):
        """The rules."""
        folder = swappFolderModel("")
        operations = (
            (folder.read_rules, ()),
            (folder.write_rules, (None,))
        )
        for operation, arguments in operations:
            with self.assertRaises(NotImplementedError):
                operation(*arguments)

    # -----------------------------------------------------------------------

    def test_the_domains(self):
        """The treatments of the functional domains which are not written yet."""
        consultation = swappConsultationModel(swappFolderModel(""))
        modification = swappModificationModel(swappFolderModel(""))
        verification = swappVerificationModel(swappFolderModel(""))
        suggestion = swappSuggestionModel()
        rules = swappRulesModel()
        corpus = swappCorpusModel()
        operations = (
            (consultation.rewrite, (None,)),
            (consultation.export_table, (None,)),
            (modification.remove_pronunciations, (None,)),
            (verification.get_words_without_pronunciation, ()),
            (suggestion.suggest, ("token",)),
            (suggestion.add_token, ("token", None)),
            (rules.write_rule, (None,)),
            (rules.apply_rules, ()),
            (corpus.get_missing_tokens, (None,)),
            (corpus.get_faked_spellings, (None,)),
            (corpus.add_faked_spellings, (None, None)),
            (corpus.get_chosen_variants, (None,)),
            (corpus.get_frequencies, (None,))
        )
        for operation, arguments in operations:
            with self.assertRaises(NotImplementedError):
                operation(*arguments)

    # -----------------------------------------------------------------------

    def test_the_result_in_a_csv_file(self):
        """Its columns and its rows, separated by a semicolon; the size of the one of the minimal pairs."""
        columns = ("First token", "Its pronunciation", "Second token", "Its pronunciation")
        folder = FolderInMemory(TestTailorphonConsultation.ENTRIES)
        consultation = swappConsultationModel(folder)
        pairs = swappCSVModel(columns)
        with tempfile.TemporaryDirectory() as path, mock.patch.object(swapp_settings, "served_locally", True):
            stands = pairs.write(consultation.iter_minimal_pairs(), folder, path, "pairs.csv")
            self.assertEqual(os.path.join(path, "pairs.csv"), stands)
            with open(stands, "r", encoding="utf-8", newline="") as fd:
                self.assertEqual(PAIRS_CSV, fd.read())
            self.assertEqual(os.path.getsize(stands), pairs.get_size(consultation.iter_minimal_pairs()))

            rows = [("a;b", 'say "a"'), ("été", "e-t-e|E-t-e")]
            tokens = swappCSVModel(("Token", "Pronunciation"))
            stands = tokens.write(rows, folder, path, "result.csv")
            with open(stands, "r", encoding="utf-8", newline="") as fd:
                self.assertEqual('Token;Pronunciation\n"a;b";"say ""a"""\nété;e-t-e|E-t-e\n', fd.read())

            # A file which stands there is never replaced, and what cannot be entirely written is not there.
            with self.assertRaises(swappRefusedFile) as raised:
                tokens.write(list(), folder, path, "result.csv")
            self.assertEqual("file_exists", raised.exception.get_reason())
            with self.assertRaises(csv.Error):
                tokens.write([("a", "a"), None], folder, path, "half.csv")
            with self.assertRaises(OSError):
                tokens.write(list(), folder, os.path.join(path, "nowhere"), "result.csv")
            self.assertEqual(["pairs.csv", "result.csv"], sorted(os.listdir(path)))

        # The size is in bytes, and not in characters.
        consultation = swappConsultationModel(FolderInMemory((("été", "e"), ("os", "o"))))
        written = PAIRS_CSV.split("\n")[0] + "\nos;o;été;e\n"
        self.assertEqual(len(written.encode("utf-8")), pairs.get_size(consultation.iter_minimal_pairs()))

    # -----------------------------------------------------------------------

    def test_the_languages(self):
        """The languages SPPAS provides a dictionary for: a list of codes, empty before the Setup app."""
        languages = swappLoadingModel.get_langlist()
        self.assertIsInstance(languages, list)
        for code in languages:
            self.assertIsInstance(code, str)

        model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        self.assertEqual(languages, model.get_loading().get_langlist())

    # -----------------------------------------------------------------------

    def test_the_classes_of_the_data(self):
        """The content of a rule is not designed; the history has its own tests."""
        self.assertEqual(dict(), vars(swappPhonologicalRule()))

    # -----------------------------------------------------------------------

    def test_the_classes_of_the_model(self):
        """It refuses what is not a manager; it gives the class of each domain."""
        with self.assertRaises(sppasTypeError):
            swappTailorphonModel("manager", "")
        with self.assertRaises(sppasTypeError):
            swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), None)

        model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        operations = (
            (model.get_consultation().rewrite, (None,)),
            (model.get_consultation().export_table, (None,)),
            (model.get_modification().remove_pronunciations, (None,)),
            (model.get_verification().get_words_without_pronunciation, ()),
            (model.get_suggestion().suggest, ("token",)),
            (model.get_suggestion().add_token, ("token", None)),
            (model.get_rules().write_rule, (None,)),
            (model.get_rules().apply_rules, ()),
            (model.get_corpus().get_missing_tokens, (None,)),
            (model.get_corpus().get_faked_spellings, (None,)),
            (model.get_corpus().add_faked_spellings, (None, None)),
            (model.get_corpus().get_chosen_variants, (None,)),
            (model.get_corpus().get_frequencies, (None,))
        )
        for operation, arguments in operations:
            with self.assertRaises(NotImplementedError):
                operation(*arguments)

# ---------------------------------------------------------------------------

# The configuration of the server of swapp: the addresses which are signed are declared there.
SWAPP_JSON = os.path.join(paths.basedir, "sppas", "ui", "swapp", "swapp.json")

# The CSV file of the minimal pairs of the dictionary of the mockup.
PAIRS_CSV = "First token;Its pronunciation;Second token;Its pronunciation\nbol;b-O-l;vol;v-O-l\nvil;v-i-l;vol;v-O-l\n"

# ---------------------------------------------------------------------------


class FolderInMemory(swappFolderModel):
    """A folder of the session which stands in the memory, and in no file.

    It holds one dictionary, its syllables and the last result, which are read
    again as a file gives them.

    """

    def __init__(self, entries: tuple):
        """Create the folder of a dictionary.

        :param entries: (tuple) A token and one of its pronunciations each

        """
        super(FolderInMemory, self).__init__("")

        self.__syllables = json.dumps(swappSyllables().serialize())
        self.__result = json.dumps(swappResult().serialize())
        self.__dictionary = sppasDictPron()
        for token, pronunciation in entries:
            self.__dictionary.add_pron(token, pronunciation)

    def read_dictionary(self) -> sppasDictPron:
        return self.__dictionary

    def read_syllables(self) -> swappSyllables:
        return swappSyllables.parse(json.loads(self.__syllables))

    def write_syllables(self, syllables: swappSyllables) -> None:
        self.__syllables = json.dumps(syllables.serialize())

    def read_result(self) -> swappResult:
        return swappResult.parse(json.loads(self.__result))

    def write_result(self, result: swappResult) -> None:
        self.__result = json.dumps(result.serialize())

    @staticmethod
    def accepts_size(size: int) -> bool:
        return True

    def entries(self) -> dict:
        """Return the entries of the dictionary, each with its pronunciations."""
        entries = dict()
        for token in self.__dictionary:
            entries[token] = self.__dictionary.get(token)
        return entries

# ---------------------------------------------------------------------------


class TestTailorphonConsultation(unittest.TestCase):
    """What is found in the dictionary, which stays as it is."""

    # The dictionary the mockup of the dossier draws.
    ENTRIES = (("bol", "b-O-l"), ("petit", "p-@-t-i"), ("petit", "p-t-i"), ("vil", "v-i-l"), ("vol", "v-O-l"))

    def setUp(self):
        self.folder = FolderInMemory(self.ENTRIES)
        self.consultation = swappConsultationModel(self.folder)

    # -----------------------------------------------------------------------

    def test_look_up(self):
        """The token with all its pronunciations, whatever its case, or nothing."""
        self.assertEqual(list(), self.consultation.look_up("petiit"))
        self.assertEqual([("petit", "p-@-t-i"), ("petit", "p-t-i")], self.consultation.look_up(" Petit "))
        self.assertEqual(4, len(self.folder.entries()))

    # -----------------------------------------------------------------------

    def test_distribution(self):
        """The bigrams of phonemes of the mockup, in its order; the dictionary does not change."""
        expected = [("O-l", 2), ("t-i", 2), ("b-O", 1), ("p-@", 1), ("@-t", 1), ("p-t", 1), ("v-i", 1), ("i-l", 1),
                    ("v-O", 1)]
        self.assertEqual(expected, self.consultation.get_distribution(2, "phonemes"))
        self.assertEqual(4, len(self.folder.entries()))

        # A pronunciation shorter than n has no n-gram.
        self.assertEqual([("p-@-t-i", 1)], self.consultation.get_distribution(4, "phonemes"))
        self.assertEqual(list(), self.consultation.get_distribution(5, "phonemes"))
        self.assertEqual(("l", 3), self.consultation.get_distribution(1, "phonemes")[0])

        # It is the one of the whole dictionary, whatever was looked up.
        self.consultation.look_up("vol")
        self.assertEqual(expected, self.consultation.get_distribution(2, "phonemes"))

        with self.assertRaises(sppasValueError):
            self.consultation.get_distribution(0, "phonemes")
        with self.assertRaises(sppasValueError):
            self.consultation.get_distribution(2, "letters")

    # -----------------------------------------------------------------------

    def extract(self, logic_bool: str, *criteria) -> list:
        """Return the tokens which are extracted, without their pronunciations."""
        return list(self.consultation.extract(criteria_of(logic_bool, criteria)))

    # -----------------------------------------------------------------------

    def test_extract(self):
        """Only the pronunciations which meet the criteria are kept, or all of them; the dictionary does not change."""
        without = ("pronunciation", "not_contains", "@")
        criteria = criteria_of("and", (("pronunciation", "startswith", "p"), without))
        filters = swappPronunciationFilters(self.folder.read_dictionary())
        selected = filters.match(criteria)
        self.assertIsInstance(selected, sppasDictPron)
        self.assertEqual([("petit", "p-t-i")], sppasDictPronStats(selected).get_tokens())
        extracted = self.consultation.extract(criteria)
        self.assertIsInstance(extracted, sppasDictPron)
        self.assertEqual(["petit"], list(extracted))
        self.assertEqual("p-t-i", extracted.get_pron("petit"))
        self.assertEqual("p-@-t-i|p-t-i", self.folder.read_dictionary().get_pron("petit"))

        # All the pronunciations of the same tokens are kept if it is asked for.
        for kept in (filters.match(criteria, True), self.consultation.extract(criteria, True)):
            self.assertIsInstance(kept, sppasDictPron)
            self.assertEqual([("petit", "p-@-t-i"), ("petit", "p-t-i")], sppasDictPronStats(kept).get_tokens())

        # All the pronunciations of a token can meet the criteria, or no token has any.
        selected = filters.match(criteria_of("and", (("token", "exact", "petit"),)))
        self.assertEqual("p-@-t-i|p-t-i", selected.get_pron("petit"))
        self.assertEqual(0, len(filters.match(criteria_of("and", (("token", "exact", "tapis"),)))))

        # All of them have to be met by the same pronunciation, or one of them is enough.
        with_it = ("pronunciation", "startswith", "p-@")
        self.assertEqual(list(), self.extract("and", without, with_it))
        self.assertEqual(["bol", "petit", "vil", "vol"], self.extract("or", without, with_it))
        either = filters.match(criteria_of("or", (without, with_it)))
        self.assertEqual("p-@-t-i|p-t-i", either.get_pron("petit"))
        self.assertEqual(["vil"], self.extract("and", ("token", "startswith", "v"),
                                               ("pronunciation", "contains", "i")))
        self.assertEqual(4, len(self.folder.entries()))

    # -----------------------------------------------------------------------

    def test_the_names_of_the_columns(self):
        """Each one has its text, a criterion can bear on it by its name, and none of them can be modified."""
        names = [name for column, name in vars(tailorphon_columns).items() if column != "_is_frozen"]
        self.assertEqual(names, list(MSG_COLUMNS))
        self.assertEqual(["token", "pronunciation", "syllables"], swappCriteria.get_columns(True))
        self.assertEqual(["token", "pronunciation"], swappCriteria.get_columns(False))
        with self.assertRaises(AttributeError):
            tailorphon_columns.token = "pronunciation"
        with self.assertRaises(AttributeError):
            del tailorphon_columns.token
        self.assertEqual("token", tailorphon_columns.token)

    # -----------------------------------------------------------------------

    def test_the_actions(self):
        """Each one is described once: it has its texts, its own tasks, and what does it."""
        actions = tailorphon_actions.get_all()
        # In the page, every action has its text, and every form has the one of its button.
        in_menu = [action.get_name() for action in tailorphon_actions.get_group("menu")]
        self.assertEqual(list(MSG_MENU_ACTIONS), in_menu)
        in_bar = list()
        for domain in MSG_DOMAINS:
            in_bar.extend(action.get_name() for action in tailorphon_actions.get_group(domain))
        # The export has a button in the menu, and the title of its form is among the ones of the other actions.
        self.assertEqual(["export"] + in_bar, list(MSG_ACTIONS))
        self.assertEqual(set(WITH_FORM), set(MSG_BUTTONS) | {"extract", "remove_tokens"})
        searches = [action.get_name() for action in actions if action.get_kind() == "search"]
        self.assertEqual(set(searches), set(MSG_FOUND))
        self.assertEqual(set(searches), set(MSG_RESULT_COLUMNS))

        # A task is the one of a single action.
        tasks = [action.get_name() for action in actions]
        tasks.extend(action.get_other_task() for action in actions if len(action.get_other_task()) > 0)
        self.assertEqual(len(tasks), len(set(tasks)))
        self.assertIs(tailorphon_actions.open, tailorphon_actions.get("tailor"))
        self.assertIs(tailorphon_actions.extract, tailorphon_actions.get("extract_any"))
        for task in ("", "anything", "look_up_form"):
            self.assertFalse(tailorphon_actions.has(task))
            with self.assertRaises(sppasKeyError):
                tailorphon_actions.get(task)

        # What describes them is one of the names.
        names = vars(action_names).values()
        for action in actions:
            for name in action.get_given() + action.get_requirements():
                self.assertIn(name, names)
        with self.assertRaises(AttributeError):
            tailorphon_actions.open = tailorphon_actions.create

    # -----------------------------------------------------------------------

    def test_the_names_of_what_is_to_be_shown(self):
        """The one of an attribute is the attribute, none of them can be modified, and there is no other one."""
        for name, value in vars(tailorphon_extras).items():
            if name != "_is_frozen":
                self.assertEqual(name, value)
        with self.assertRaises(AttributeError):
            tailorphon_extras.question = "result"
        with self.assertRaises(AttributeError):
            del tailorphon_extras.question
        with self.assertRaises(AttributeError):
            self.assertEqual("", tailorphon_extras.questions)

    # -----------------------------------------------------------------------

    def test_the_functions_of_a_criterion(self):
        """Each one is the one of the filters of sppas, negated or not."""
        for function, value, expected in (
                ("exact", "vol", ["vol"]), ("exact", "VOL", list()), ("iexact", "VOL", ["vol"]),
                ("startswith", "v", ["vil", "vol"]), ("istartswith", "V", ["vil", "vol"]),
                ("endswith", "ol", ["bol", "vol"]), ("iendswith", "OL", ["bol", "vol"]),
                ("contains", "et", ["petit"]), ("icontains", "ET", ["petit"]),
                ("regexp", "^[bv]ol$", ["bol", "vol"]), ("not_regexp", "o", ["petit", "vil"]),
                ("not_exact", "vol", ["bol", "petit", "vil"])):
            self.assertEqual(expected, self.extract("and", ("token", function, value)),
                             function)
        for function in swappCriteria.get_functions():
            self.assertIn(function, sppasStringComparator().get_function_names())
        for function in ("exact", "iexact", "startswith", "istartswith", "endswith", "iendswith", "contains",
                         "icontains", "regexp"):
            self.assertIn(function, swappCriteria.get_functions())
            self.assertIn(function, MSG_FUNCTIONS)

    # -----------------------------------------------------------------------

    def test_a_criterion_on_the_syllables(self):
        """At least one syllable matches; when the criterion is negated, no syllable matches."""
        syllables = {("bol", "b-O-l"): ["b-O-l"], ("petit", "p-@-t-i"): ["p-@", "t-i"],
                     ("petit", "p-t-i"): ["p-t-i"], ("vil", "v-i-l"): ["v-i-l"], ("vol", "v-O-l"): ["v-O-l"]}
        filters = swappPronunciationFilters(self.folder.read_dictionary(), syllables)
        others = [("bol", "b-O-l"), ("petit", "p-t-i"), ("vil", "v-i-l"), ("vol", "v-O-l")]
        for function, expected in (("exact", [("petit", "p-@-t-i")]), ("not_exact", others)):
            criteria = criteria_of("and", (("syllables", function, "t-i"),))
            self.assertEqual(expected, sppasDictPronStats(filters.match(criteria)).get_tokens())

        # A pronunciation without its syllables can't be compared.
        syllables.pop(("vil", "v-i-l"))
        with self.assertRaises(sppasKeyError):
            filters.match(criteria_of("and", (("syllables", "exact", "t-i"),)))

    # -----------------------------------------------------------------------

    def test_the_criteria_which_can_not_be_compared(self):
        """Nothing is searched."""
        for criterion in (["frequency", "exact", "1"], ["token", "aligned", "a"],
                          ["token", "", "a"]):
            with self.assertRaises(sppasKeyError):
                self.extract("and", criterion)
        with self.assertRaises(sppasKeyError):
            self.extract("and")
        with self.assertRaises(sppasValueError):
            self.extract("and", ["token", "regexp", "("])
        with self.assertRaises(sppasValueError):
            self.extract("xor", ["token", "exact", "a"])

        # The dictionary is not syllabified.
        with self.assertRaises(sppasKeyError):
            self.extract("and", ["syllables", "exact", "t-i"])

    # -----------------------------------------------------------------------

    def test_homophones(self):
        """They are grouped by pronunciation."""
        self.assertEqual(list(), self.consultation.get_homophones())
        self.assertEqual(4, len(self.folder.entries()))

        folder = FolderInMemory((("ver", "v-E-R"), ("vers", "v-E-R-s"), ("verre", "v-E-R"), ("vers", "v-E-R"),
                                 ("os", "O-s"), ("eau", "o"), ("os", "o")))
        homophones = swappConsultationModel(folder).get_homophones()
        self.assertEqual([("o", "eau"), ("o", "os"), ("v-E-R", "ver"), ("v-E-R", "verre"), ("v-E-R", "vers")],
                         homophones)

        # The dictionary does not change.
        self.assertEqual("v-E-R-s|v-E-R", folder.entries()["vers"])

    # -----------------------------------------------------------------------

    def test_minimal_pairs(self):
        """The pairs of the mockup; neither the variants of a token, nor a phoneme added or removed."""
        self.assertEqual([("bol", "b-O-l", "vol", "v-O-l"), ("vil", "v-i-l", "vol", "v-O-l")],
                         self.consultation.get_minimal_pairs())
        self.assertEqual(4, len(self.folder.entries()))

        folder = FolderInMemory((("les", "l-e"), ("les", "l-E"), ("l", "l"), ("lait", "l-E"), ("chat", "S-a"),
                                 ("achat", "a-S-a"), ("a", "a")))
        self.assertEqual([("a", "a", "l", "l"), ("lait", "l-E", "les", "l-e")],
                         swappConsultationModel(folder).get_minimal_pairs())

        # A phoneme of several characters is one phoneme.
        folder = FolderInMemory((("un", "9~"), ("on", "o~"), ("eau", "o")))
        self.assertEqual(3, len(swappConsultationModel(folder).get_minimal_pairs()))
        self.assertEqual(3, swappConsultationModel(folder).get_nb_minimal_pairs())

        # Two tokens are one pair, with all their pronunciations which differ by a single phoneme.
        folder = FolderInMemory((("les", "l-e"), ("les", "l-E"), ("des", "d-e"), ("des", "d-E")))
        self.assertEqual([("des", "d-e|d-E", "les", "l-e|l-E")], swappConsultationModel(folder).get_minimal_pairs())
        self.assertEqual(1, swappConsultationModel(folder).get_nb_minimal_pairs())

    # -----------------------------------------------------------------------

    def test_orthographic_neighbors(self):
        """Those of the mockup, with all their pronunciations; the dictionary may not contain the token."""
        self.assertEqual([("bol", "b-O-l"), ("vil", "v-i-l")], self.consultation.get_orthographic_neighbors("Vol"))
        self.assertEqual([("petit", "p-@-t-i"), ("petit", "p-t-i")],
                         self.consultation.get_orthographic_neighbors("petiz"))
        self.assertEqual(list(), self.consultation.get_orthographic_neighbors("vols"))
        self.assertEqual(4, len(self.folder.entries()))

    # -----------------------------------------------------------------------

    def test_pronunciation_neighbors(self):
        """Those of the mockup, with all their pronunciations; the dictionary has to contain the token."""
        with self.assertRaises(swappRefusedAction) as raised:
            self.consultation.get_pronunciation_neighbors("val")
        self.assertEqual("unknown_token", raised.exception.get_reason())
        self.assertEqual([("bol", "b-O-l"), ("vil", "v-i-l")], self.consultation.get_pronunciation_neighbors("Vol"))
        self.assertEqual(4, len(self.folder.entries()))

        folder = FolderInMemory((("les", "l-e"), ("les", "l-E"), ("des", "d-e"), ("des", "d-E"), ("des", "d-e-z")))
        self.assertEqual([("des", "d-e"), ("des", "d-E"), ("des", "d-e-z")],
                         swappConsultationModel(folder).get_pronunciation_neighbors("les"))

# ---------------------------------------------------------------------------


class ProgressInMemory(sppasBaseProgress):
    """A progress which keeps all it was given."""

    def __init__(self):
        super(ProgressInMemory, self).__init__()
        self.headers = list()
        self.percents = list()
        self.messages = list()

    def set_header(self, header):
        self.headers.append(header)

    def update(self, percent=None, message=None):
        if percent is not None:
            self.percents.append(percent)
        if message is not None:
            self.messages.append(message)

# ---------------------------------------------------------------------------


class TestTailorphonSyllables(unittest.TestCase):
    """The syllables of the dictionary, with the rules of two languages in resources of the tests."""

    # Neither t nor R is separated from the consonant which precedes it: it is an exception to the general rules.
    RULES = ("PHONCLASS i V", "PHONCLASS O V", "PHONCLASS @ V", "PHONCLASS a V", "PHONCLASS p P", "PHONCLASS t P",
             "PHONCLASS b P", "PHONCLASS v F", "PHONCLASS s F", "PHONCLASS l L", "PHONCLASS R L", "GENRULE VXV 0",
             "GENRULE VXXV 1", "EXCRULE VPLV 0")

    ENTRIES = (("bol", "b-O-l"), ("petit", "p-@-t-i"), ("petit", "p-t-i"), ("vil", "v-i-l"), ("vol", "v-O-l"))

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="test_tailorphon_")
        os.makedirs(os.path.join(self.root, "syll"))
        with open(os.path.join(self.root, "syll", "syllConfig-fra.txt"), "w", encoding="utf-8") as fd:
            fd.write("\n".join(self.RULES) + "\n")
        with open(os.path.join(self.root, "syll", "syllConfig-eng.txt"), "w", encoding="utf-8") as fd:
            fd.write("PHONCLASS O V\nPHONCLASS l N\nPHONCLASS b P\n")
        self.resources = mock.patch.object(type(paths), "resources", mock.PropertyMock(return_value=self.root))
        self.resources.start()
        self.folder = FolderInMemory((("pst", "p-s-t"),) + self.ENTRIES)
        self.consultation = swappConsultationModel(self.folder)

    def tearDown(self):
        self.resources.stop()
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    @staticmethod
    def syllabify(consultation: swappConsultationModel, folder: FolderInMemory, language: str) -> list:
        """Syllabify the dictionary of a folder, and return its pronunciations with their syllables."""
        consultation.syllabify(language, ProgressInMemory())
        return consultation.get_syllabified(list(folder.read_dictionary()))

    # -----------------------------------------------------------------------

    def test_the_progress(self):
        """It goes up, and the model writes no text in it; when it fails, the former syllables stay."""
        progress = ProgressInMemory()
        self.consultation.syllabify("fra", progress)
        self.assertEqual(sorted(set(progress.percents)), progress.percents)
        self.assertEqual(5, len(progress.percents))
        self.assertLess(progress.percents[-1], 100)
        self.assertEqual((list(), list()), (progress.headers, progress.messages))

        # It is not written for each token of a large dictionary.
        folder = FolderInMemory(tuple(("bol{:d}".format(i), "b-O-l") for i in range(1000)))
        progress = ProgressInMemory()
        swappConsultationModel(folder).syllabify("fra", progress)
        self.assertLess(len(progress.percents), 101)

        progress = ProgressInMemory()
        with mock.patch.object(self.folder, "write_syllables", side_effect=sppasIOError("a file")):
            with self.assertRaises(OSError):
                self.consultation.syllabify("eng", progress)
        self.assertEqual("fra", self.folder.read_syllables().get_language())

    # -----------------------------------------------------------------------

    def test_syllabify(self):
        """The table of the mockup; no vowel makes no syllable; the dictionary does not change."""
        self.assertTrue(self.consultation.can_syllabify())
        self.assertEqual(["eng", "fra"], sorted(self.consultation.get_syll_langlist()))
        expected = [
            ("bol", "b-O-l", "b-O-l", "P-V-L", "C-V-C"),
            ("petit", "p-@-t-i", "p-@.t-i", "P-V.P-V", "C-V.C-V"),
            ("petit", "p-t-i", "p-t-i", "P-P-V", "C-C-V"),
            ("pst", "p-s-t", "", "", ""),
            ("vil", "v-i-l", "v-i-l", "F-V-L", "C-V-C"),
            ("vol", "v-O-l", "v-O-l", "F-V-L", "C-V-C")
        ]
        self.assertEqual(expected, self.syllabify(self.consultation, self.folder, "fra"))
        syllables = self.folder.read_syllables()
        self.assertEqual([[0, 1], [2, 3]], syllables.get("petit", "p-@-t-i"))
        self.assertEqual("fra", syllables.get_language())
        self.assertEqual(5, len(self.folder.entries()))

    # -----------------------------------------------------------------------

    def test_the_rules_of_the_language_are_applied(self):
        """The ones of the file, and no vowel makes no syllable."""
        folder = FolderInMemory((("patrie", "p-a-t-R-i"), ("partie", "p-a-R-t-i"), ("pst", "p-s-t")))
        rows = self.syllabify(swappConsultationModel(folder), folder, "fra")
        self.assertEqual(["p-a-R.t-i", "p-a.t-R-i", ""], [row[2] for row in rows])

    # -----------------------------------------------------------------------

    def test_a_language_without_rules(self):
        """It is refused, and the syllables of the dictionary stay what they were."""
        with self.assertRaises(sppasValueError):
            self.consultation.syllabify("xxx", ProgressInMemory())
        self.assertEqual(swappSyllables().serialize(), self.folder.read_syllables().serialize())

        self.consultation.syllabify("fra", ProgressInMemory())
        with self.assertRaises(sppasValueError):
            self.consultation.syllabify("xxx", ProgressInMemory())
        self.assertEqual("fra", self.folder.read_syllables().get_language())

        # No rules at all, until the Setup app of SPPAS has been run.
        for name in ("syllConfig-fra.txt", "syllConfig-eng.txt"):
            os.remove(os.path.join(self.root, "syll", name))
        self.assertFalse(self.consultation.can_syllabify())
        with self.assertRaises(sppasValueError):
            self.consultation.get_distribution(1, "syllables")

    # -----------------------------------------------------------------------

    def test_another_language(self):
        """Its syllables take the place of the other ones, and its rules give the classes of the distribution."""
        folder = FolderInMemory((("bol", "b-O-l"),))
        consultation = swappConsultationModel(folder)
        consultation.syllabify("fra", ProgressInMemory())
        self.assertEqual([("P-V-L", 1)], consultation.get_distribution(1, "syllable classes"))
        self.assertEqual([("bol", "b-O-l", "b-O-l", "P-V-N", "C-V-C")],
                         self.syllabify(consultation, folder, "eng"))
        self.assertEqual([("P-V-N", 1)], consultation.get_distribution(1, "syllable classes"))

    # -----------------------------------------------------------------------

    def test_the_distributions(self):
        """The n-grams of syllables, of their classes and of their structures."""
        self.consultation.syllabify("fra", ProgressInMemory())
        self.assertEqual([("b-O-l", 1), ("p-@", 1), ("t-i", 1), ("p-t-i", 1), ("v-i-l", 1), ("v-O-l", 1)],
                         self.consultation.get_distribution(1, "syllables"))
        self.assertEqual([("P-V", 2), ("F-V-L", 2), ("P-V-L", 1), ("P-P-V", 1)],
                         self.consultation.get_distribution(1, "syllable classes"))
        self.assertEqual([("C-V-C", 3), ("C-V", 2), ("C-C-V", 1)],
                         self.consultation.get_distribution(1, "syllable structures"))

        self.assertEqual([("p-@.t-i", 1)], self.consultation.get_distribution(2, "syllables"))
        self.assertEqual([("P-V.P-V", 1)], self.consultation.get_distribution(2, "syllable classes"))
        self.assertEqual([("C-V.C-V", 1)], self.consultation.get_distribution(2, "syllable structures"))
        self.assertEqual(list(), self.consultation.get_distribution(3, "syllables"))

    # -----------------------------------------------------------------------

    def test_every_pronunciation_has_to_be_syllabified(self):
        """Neither before the syllabification, nor when a part only was: the number of occurrences would be wrong."""
        with self.assertRaises(sppasKeyError):
            self.consultation.get_distribution(1, "syllables")

        self.consultation.syllabify("fra", ProgressInMemory())
        self.assertEqual(6, len(self.consultation.get_distribution(1, "syllables")))
        self.folder.read_dictionary().add_pron("petit", "p-i")
        with self.assertRaises(sppasKeyError):
            self.consultation.get_distribution(1, "syllables")

    # -----------------------------------------------------------------------

    def test_the_syllables_of_some_tokens(self):
        """They are the ones which were written; a pronunciation which was added since then has none."""
        with self.assertRaises(sppasKeyError):
            self.consultation.get_syllabified(["petit"])

        rows = self.syllabify(self.consultation, self.folder, "fra")
        self.assertEqual(rows[1:3], self.consultation.get_syllabified(["petit"]))

        self.folder.read_dictionary().add_pron("petit", "p-i")
        self.folder.read_dictionary().add_pron("pot", "p-O")
        self.assertEqual(rows[1:3] + [("petit", "p-i", "", "", ""), ("pot", "p-O", "", "", "")],
                         self.consultation.get_syllabified(["petit", "pot"]))

        # The rules which were applied are no longer there.
        os.remove(os.path.join(self.root, "syll", "syllConfig-fra.txt"))
        with self.assertRaises(sppasValueError):
            self.consultation.get_syllabified(["petit"])

# ---------------------------------------------------------------------------


class TestTailorphonVerification(unittest.TestCase):
    """The suspicious pronunciations."""

    def test_the_default_thresholds(self):
        """They are the ones of sppas, given as a copy."""
        thresholds = swappVerificationModel.get_default_thresholds()
        self.assertEqual({FEWER: 0.5, MORE: 1.4, FAR_MORE: 1.8}, thresholds)
        thresholds[FEWER] = 0.1
        self.assertEqual(0.5, swappVerificationModel.get_default_thresholds()[FEWER])

    # -----------------------------------------------------------------------

    def test_suspicious(self):
        """Those of the mockup, and why; a pronunciation at a threshold is not suspicious."""
        folder = FolderInMemory((("eaux", "o"), ("eaux", "o-z"), ("ok", "o-k-e"), ("ok", "o-k"), ("y", "i-g-R-E-k"),
                                 ("abcde", "a-b-c-d-e-f-g"), ("fghij", "a-b-c-d-e-f-g-h-i")))
        expected = [
            ("eaux", "o", 1, 4, FEWER),
            ("fghij", "a-b-c-d-e-f-g-h-i", 9, 5, MORE),
            ("ok", "o-k-e", 3, 2, MORE),
            ("y", "i-g-R-E-k", 5, 1, FAR_MORE)
        ]
        verification = swappVerificationModel(folder)
        self.assertEqual(expected, verification.get_suspicious_pronunciations(verification.get_default_thresholds()))
        self.assertEqual(5, len(folder.entries()))

        # The user adjusts the thresholds.
        thresholds = {FEWER: 0.1, MORE: 2., FAR_MORE: 6.}
        self.assertEqual([("y", "i-g-R-E-k", 5, 1, MORE)], verification.get_suspicious_pronunciations(thresholds))

# ---------------------------------------------------------------------------


class TestTailorphonSearches(unittest.TestCase):
    """The searches, asked for as the controller does."""

    def test_a_long_process(self):
        """It writes what it found, or raises why it failed, and the model writes no text in its progress."""
        folder = FolderInMemory(TestTailorphonConsultation.ENTRIES)
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_model.swappFolderModel", return_value=folder):
            model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        search = model.get_search()

        thresholds = {"fewer": "0.5", "more": "1.4", "far_more": "1.8"}
        for task, given, found in (("distribution", {"n": "3", "unit": "phonemes"}, 6), ("homophones", dict(), 0),
                                   ("minimal_pairs", dict(), 2), ("orthographic_neighbors", {"token": "vol"}, 2),
                                   ("pronunciation_neighbors", {"token": "vol"}, 2),
                                   ("suspicious_pronunciations", thresholds, 0)):
            progress = ProgressInMemory()
            search.perform(task, given, swappResultView(task, given).get_columns(), progress)
            self.assertTrue(search.is_long(task))
            self.assertEqual(sorted(progress.percents), progress.percents)
            self.assertGreater(len(progress.percents), 1)
            self.assertEqual((list(), list()), (progress.headers, progress.messages))
            self.assertEqual(task, search.read_result(task, given).get_task())
            self.assertEqual(found, folder.read_result().get_nb_rows())
            self.assertFalse(folder.read_result().is_counted())

        # Above the limit, the minimal pairs are only counted: they are not asked for.
        progress = ProgressInMemory()
        columns = swappResultView("minimal_pairs", dict()).get_columns()
        with mock.patch.object(swappConsultationModel, "get_minimal_pairs", side_effect=AssertionError):
            with mock.patch.object(swappConsultationModel, "get_nb_minimal_pairs", return_value=1001):
                search.perform("minimal_pairs", dict(), columns, progress)
        result = folder.read_result()
        self.assertTrue(result.is_counted())
        self.assertEqual((1001, len(PAIRS_CSV), list()), (result.get_nb_rows(), result.get_size(), result.get_rows()))

        # A token which is looked up is a result too.
        self.assertEqual([("vol", "v-O-l")], search.find("look_up", {"token": "vol"}).get_rows())
        self.assertEqual([("vol", "v-O-l")], folder.read_result().get_rows())

        # The former result stays when nothing is found, and why is raised.
        for error, expected in ((swappRefusedAction("unknown_token", "xxx"), "unknown_token"),
                                (sppasValueError("a", "b"), "no_rules")):
            with mock.patch.object(swappConsultationModel, "get_pronunciation_neighbors", side_effect=error):
                with self.assertRaises(swappRefusedAction) as raised:
                    search.perform("pronunciation_neighbors", {"token": "xxx"}, tuple(), ProgressInMemory())
            self.assertEqual(expected, raised.exception.get_reason())
        with mock.patch.object(folder, "write_result", side_effect=sppasIOError("a file")):
            with self.assertRaises(swappRefusedFile) as raised:
                search.perform("homophones", dict(), tuple(), ProgressInMemory())
        self.assertEqual("not_performed", raised.exception.get_reason())
        self.assertEqual("look_up", folder.read_result().get_task())

    # -----------------------------------------------------------------------

    def test_a_search_and_its_result(self):
        """A result is the one of the search which was given the same things; an unknown search is refused."""
        folder = FolderInMemory(TestTailorphonConsultation.ENTRIES)
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_model.swappFolderModel", return_value=folder):
            model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        search = model.get_search()
        criteria = criteria_of("or", (("token", "not_exact", "a"), ("pronunciation", "contains", "b")))
        searches = {
            "look_up": ({"token": "vol"}, "Look up a token: vol"),
            "extract": ({"kept": "matching"} | criteria.serialize(),
                        'Extract the tokens that meet criteria: '
                        'not (Token is exactly "a") or Pronunciation contains "b"; '
                        'only the pronunciations that meet the criteria'),
            "remove_tokens": (criteria.serialize(),
                              'Remove the tokens that meet criteria: '
                              'not (Token is exactly "a") or Pronunciation contains "b"'),
            "distribution": ({"n": "3", "unit": "phonemes"}, "Compute a distribution: n = 3, phonemes"),
            "homophones": (dict(), "Find the homophones"),
            "minimal_pairs": (dict(), "Find the minimal pairs"),
            "orthographic_neighbors": ({"token": "vol"}, "Look up the orthographic neighbors of a token: vol"),
            "pronunciation_neighbors": ({"token": "vol"}, "Look up the pronunciation neighbors of a token: vol"),
            "suspicious_pronunciations": (
                {"fewer": "0.5", "more": "1.4", "far_more": "1.8"},
                "Find the suspicious pronunciations: Fewer phonemes than characters, times 0.5, More phonemes than "
                "characters, times 1.4, More phonemes than characters, second level, times 1.8")
        }
        self.assertEqual(sorted(searches), sorted(MSG_FOUND))
        for task in searches:
            given, text = searches[task]
            search.test(task, given)
            self.assertEqual(text, swappResultView(task, given).get_text())
            result = search.find(task, given)
            self.assertEqual((task, given), (result.get_task(), result.get_given()))

            # What the page sends besides is not what the search is given.
            sent = dict(given)
            sent["another"] = "a"
            self.assertEqual(result.serialize(), search.read_result(task, sent).serialize())

            # The last result is the one of another search, or of the same one which was given something else.
            for other in (swappResult(), swappResult(task, {"another": "a"})):
                folder.write_result(other)
                with self.assertRaises(sppasValueError):
                    search.read_result(task, given)
        with self.assertRaises(sppasKeyError):
            search.test("anything", dict())

    # -----------------------------------------------------------------------

    def test_whether_the_dictionary_is_syllabified(self):
        """Every pronunciation of every token has its syllables."""
        folder = FolderInMemory(TestTailorphonConsultation.ENTRIES)
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_model.swappFolderModel", return_value=folder):
            model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        consultation = model.get_consultation()
        self.assertFalse(consultation.is_syllabified())

        syllables = syllables_of("fra", (("bol", "b-O-l", [[0, 2]]), ("petit", "p-@-t-i", [[0, 1], [2, 3]]),
                                         ("vil", "v-i-l", [[0, 2]]), ("vol", "v-O-l", [[0, 2]])))
        folder.write_syllables(syllables)
        self.assertFalse(consultation.is_syllabified())
        syllables.add("petit", "p-t-i", [[0, 2]])
        folder.write_syllables(syllables)
        self.assertTrue(consultation.is_syllabified())

        # A pronunciation which was added since then has no syllable.
        folder.read_dictionary().add_pron("vil", "v-i")
        self.assertFalse(consultation.is_syllabified())

# ---------------------------------------------------------------------------


class TestTailorphonModification(unittest.TestCase):
    """What the user adds, changes, removes and restores, in the folder of the session."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="test_tailorphon_")
        self.temporary = mock.patch.object(tempfile, "tempdir", self.root)
        self.temporary.start()
        self.folder = swappFolderModel("")
        self.folder.make()
        dictionary = sppasDictPron()
        for token, pronunciation in TestTailorphonConsultation.ENTRIES:
            dictionary.add_pron(token, pronunciation)
        self.folder.write_dictionary(dictionary, swappDictionaryState("/a/fra.dict", True, "fra", "", False))
        self.modification = swappModificationModel(self.folder)

    def tearDown(self):
        self.temporary.stop()
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    def read(self) -> sppasDictPron:
        """Return the dictionary of the file, as another request reads it, which is the one of this request too."""
        dictionary = swappFolderModel(self.folder.make()).read_dictionary()
        kept = self.folder.read_dictionary()
        self.assertEqual([(token, dictionary.get(token)) for token in dictionary],
                         [(token, kept.get(token)) for token in kept])

        return dictionary

    # -----------------------------------------------------------------------

    def assert_unchanged(self, operation, given: tuple, error, reason: str = "") -> None:
        """Assert that an operation is refused, for the given reason if there is one, and that it writes nothing."""
        before = list(self.read())
        history = self.folder.read_history()
        state = self.folder.read_state()
        with self.assertRaises(error) as raised:
            operation(*given)
        if len(reason) > 0:
            self.assertEqual(reason, raised.exception.get_reason())
        self.assertEqual(before, list(self.read()))
        self.assertEqual(history.serialize(), self.folder.read_history().serialize())
        self.assertEqual(state.serialize(), self.folder.read_state().serialize())

    # -----------------------------------------------------------------------

    def test_add_token(self):
        """The token with its pronunciations, whatever separates the phonemes; what is empty or given again is not added."""
        change = self.modification.add_token(" Pot ", ["p-o", "", " p  O t ", "p o", " - "])
        self.assertEqual({"token": "pot", "pronunciation": ""}, change)
        self.assertEqual("p-o|p-O-t", self.read().get("pot"))
        self.assertEqual(swappDictionaryState("/a/fra.dict", False, "fra", "", False).serialize(),
                         self.folder.read_state().serialize())
        self.assertEqual(0, len(self.folder.read_history()))

        # A phoneme the dictionary does not have, and a token of several words.
        self.modification.add_token("pomme de terre", ["p-O-m-d-@-t-E-R"])
        self.assertEqual("p-O-m-d-@-t-E-R", self.read().get("pomme de terre"))

        for given in (("petit", ["p-t-i"]), ("PETIT", ["p-t-i"]), ("", ["p"]), ("sou", list()), ("sou", ["", " - "]),
                      ("sou", ["s-u|s"]), ("sou", ["s.u"]),
                      ("s(ou", ["s-u"]), ("s[ou", ["s-u"]), ("s]ou", ["s-u"])):
            self.assert_unchanged(self.modification.add_token, given, swappRefusedAction)

    # -----------------------------------------------------------------------

    def test_a_token_is_read_again_as_it_was_written(self):
        """What is not refused is held by the file of the dictionary as the user wrote it."""
        for token in ("a)b", "l'été", "a-b", "a|b", "2", "a{b", "œuf", "a:b", "@home"):
            self.modification.add_token(token, ["a-b", "b-{-@"])
            self.assertEqual("a-b|b-{-@", self.read().get(token))
        self.assertEqual(13, len(self.read()))

    # -----------------------------------------------------------------------

    def test_remove_token(self):
        """It goes into the history with its pronunciations."""
        self.modification.remove_token("Petit")
        self.assertNotIn("petit", self.read())
        self.assertEqual([["petit", ["p-@-t-i", "p-t-i"]]], self.folder.read_history().serialize())
        self.assertFalse(self.folder.read_state().is_saved())

        self.assert_unchanged(self.modification.remove_token, ("petit",), swappRefusedAction, "unknown_token")
        self.assert_unchanged(self.modification.remove_token, (" ",), swappRefusedAction)

    # -----------------------------------------------------------------------

    def test_add_pronunciation(self):
        """To a token the dictionary contains, and which does not have it."""
        self.modification.add_pronunciation("Vol", "v o l")
        self.assertEqual("v-O-l|v-o-l", self.read().get("vol"))
        self.assertFalse(self.folder.read_state().is_saved())

        self.assert_unchanged(self.modification.add_pronunciation, ("vol", "v-O-l"), swappRefusedAction)
        for refused in ("", "v-o.l", "v-o|l"):
            self.assert_unchanged(self.modification.add_pronunciation, ("vol", refused), swappRefusedAction)
        self.assert_unchanged(self.modification.add_pronunciation, ("pot", "p-o"), swappRefusedAction, "unknown_token")

    # -----------------------------------------------------------------------

    def test_change_pronunciation(self):
        """The new one stands at the place of the former one, and nothing goes into the history."""
        change = self.modification.change_pronunciation("Petit", "p-@-t-i", "p @ t i t")
        self.assertEqual(("petit", "p-@-t-i-t"), (change["token"], change["pronunciation"]))
        self.assertEqual("p-@-t-i-t|p-t-i", self.read().get("petit"))
        self.assertFalse(self.folder.read_state().is_saved())
        self.assertEqual(0, len(self.folder.read_history()))

        for given in (("petit", "p-@-t-i", "p"), ("petit", "p-t-i", "p-@-t-i-t"), ("petit", "p-t-i", "p-t-i"),
                      ("petit", "p-t-i", ""), ("petit", "p-t-i", "p-@.t-i"), ("petit", "p-t-i", "p-@|t-i"),
                      ("petit", "", "p")):
            self.assert_unchanged(self.modification.change_pronunciation, given, swappRefusedAction)
        self.assert_unchanged(self.modification.change_pronunciation, ("pot", "p-o", "p-O"),
                              swappRefusedAction, "unknown_token")

    # -----------------------------------------------------------------------

    def test_remove_pronunciation(self):
        """The history holds the token as it was; it is removed with its last pronunciation."""
        self.modification.remove_pronunciation("petit", "p-t-i")
        self.assertEqual("p-@-t-i", self.read().get("petit"))
        self.modification.remove_pronunciation("petit", "p-@-t-i")
        self.assertNotIn("petit", self.read())
        self.assertEqual([["petit", ["p-@-t-i", "p-t-i"]], ["petit", ["p-@-t-i"]]],
                         self.folder.read_history().serialize())

        self.assert_unchanged(self.modification.remove_pronunciation, ("vol", "v-o-l"), swappRefusedAction)
        self.assert_unchanged(self.modification.remove_pronunciation, ("vol", ""), swappRefusedAction)
        self.assert_unchanged(self.modification.remove_pronunciation, ("petit", "p-t-i"),
                              swappRefusedAction, "unknown_token")

    # -----------------------------------------------------------------------

    def test_restore(self):
        """The token as it was, and with no other pronunciation; it is no more in the history."""
        self.modification.remove_token("petit")
        self.modification.remove_token("vil")
        self.modification.add_token("petit", ["p-e-t-i"])
        for rank in (0, 3):
            self.assert_unchanged(self.modification.restore, (rank,), swappRefusedAction)

        self.assertEqual("petit", self.modification.restore(1)["token"])
        self.assertEqual("p-@-t-i|p-t-i", self.read().get("petit"))
        self.assertEqual([["vil", ["v-i-l"]]], self.folder.read_history().serialize())
        self.modification.restore(1)
        self.assertEqual("v-i-l", self.read().get("vil"))
        self.assertEqual(0, len(self.folder.read_history()))
        self.assertFalse(self.folder.read_state().is_saved())

    # -----------------------------------------------------------------------

    def test_the_phonemes_of_the_dictionary(self):
        """Each one once."""
        self.assertEqual(["@", "b", "i", "l", "O", "p", "t", "v"],
                         swappConsultationModel(self.folder).get_dictionary_phonemes())

# ---------------------------------------------------------------------------


class TestTailorphonHistory(unittest.TestCase):
    """The removed tokens, in their rank, within the size of the history."""

    def test_put_and_take(self):
        """The same token can be there twice; what is taken is no more there."""
        history = swappHistory()
        for rank in (0, 1):
            with self.assertRaises(IndexRangeException):
                history.take(rank)

        pronunciations = ["p-@-t-i", "p-t-i"]
        history.put("petit", pronunciations)
        pronunciations.pop()
        history.put("vil", ["v-i-l"])
        history.put("petit", pronunciations)
        written = [["petit", ["p-@-t-i", "p-t-i"]], ["vil", ["v-i-l"]], ["petit", ["p-@-t-i"]]]
        self.assertEqual(written, history.serialize())
        self.assertEqual(written, swappHistory.parse(written).serialize())
        for rank, expected in ((1, written[0]), (2, written[2]), (1, written[1])):
            self.assertEqual(expected, list(history.take(rank)))
        with self.assertRaises(IndexRangeException):
            history.take(1)
        self.assertEqual(list(), history.get_removed())

    # -----------------------------------------------------------------------

    def test_its_size(self):
        """The oldest token is forgotten when it is full."""
        history = swappHistory()
        for i in range(500 + 1):
            history.put("token{:d}".format(i), ["t"])
        with self.assertRaises(IndexRangeException):
            history.take(500 + 1)
        self.assertEqual("token{:d}".format(500), history.take(500)[0])
        self.assertEqual("token1", history.take(1)[0])

# ---------------------------------------------------------------------------


class TestTailorphonRecord(unittest.TestCase):
    """What one request holds."""

    def test_a_new_record_holds_nothing(self):
        """No dictionary, no task, no process."""
        record = swappTailorphonRecord()
        self.assertFalse(record.open)
        self.assertEqual("", record.task)
        self.assertEqual("", record.process)

    # -----------------------------------------------------------------------

    def test_the_task_is_read(self):
        """It is the value of event_bake, empty when there is none."""
        record = swappTailorphonRecord()
        with self.assertRaises(sppasTypeError):
            record.parse("event_bake")

        record.parse({"event_bake": "anything"})
        self.assertEqual("anything", record.task)
        record.parse({"event_bake": 1})
        self.assertEqual("", record.task)
        record.parse(dict())
        self.assertEqual("", record.task)

    # -----------------------------------------------------------------------

    def test_what_the_page_is_to_transmit(self):
        """Whether a dictionary is open; what it gives is read again, and so is the process."""
        record = swappTailorphonRecord()
        self.assertEqual(dict(), record.serialize_page())

        record.parse({"tailorphon_dictionary": 1, PROCESS_FIELD: None, "tailorphon_open_language": list()})
        self.assertEqual(dict(), record.serialize_page())
        self.assertEqual("", record.language)

        record.open = True
        self.assertEqual({"tailorphon_dictionary": "open"}, record.serialize_page())

        transmitted = record.serialize_page()
        transmitted[PROCESS_FIELD] = "process"
        transmitted["tailorphon_open_language"] = "fra"
        record = swappTailorphonRecord()
        record.parse(transmitted)
        self.assertTrue(record.open)
        self.assertEqual("process", record.process)
        self.assertEqual("fra", record.language)

    # -----------------------------------------------------------------------

    def test_what_the_record_refuses(self):
        """A value of another type, a task of no action, and a name which is not one of the extras."""
        record = swappTailorphonRecord()
        for name, wrong in (("open", ("yes", 1, None)), ("deposit_folder", (True, 0.1234, None)),
                            ("process", (True, 0.1234, None)), ("shown_task", (True, 0.1234, None))):
            before = getattr(record, name)
            for value in wrong:
                with self.assertRaises(sppasTypeError):
                    setattr(record, name, value)
            self.assertEqual(before, getattr(record, name))
        with self.assertRaises(sppasKeyError):
            record.shown_task = "anything"
        with self.assertRaises(sppasTypeError):
            record.set_extra(True, "")
        for name in ("anything", "_is_frozen"):
            with self.assertRaises(sppasKeyError):
                record.set_extra(name, "")
        for name in ("task", "source", "language", "code", "extras"):
            with self.assertRaises(AttributeError):
                setattr(record, name, "")

        # The page is not reliable either.
        record.parse({"tailorphon_shown_task": "anything", "tailorphon_deposit_folder": 12, PROCESS_FIELD: True})
        self.assertEqual(("", "", ""), (record.shown_task, record.deposit_folder, record.process))

    # -----------------------------------------------------------------------

    def test_what_the_data_refuse(self):
        """A value of another type is never held, by the result, the history or the syllables."""
        for given in ((True,), ("look_up", "vol"), ("look_up", dict(), "vol")):
            with self.assertRaises(sppasTypeError):
                swappResult(*given)
        result = swappResult("minimal_pairs")
        for given in (("2000",), (True,), (2000.5,), (2000, "45000")):
            with self.assertRaises(sppasTypeError):
                result.set_counted(*given)
        for given in ((0,), (-1,), (2000, -1)):
            with self.assertRaises(sppasValueError):
                result.set_counted(*given)
        with self.assertRaises(sppasTypeError):
            result.filename = 0.1234
        self.assertEqual((0, ""), (result.get_nb_rows(), result.filename))
        for given in ((True, list()), ("petit", "p-t-i")):
            with self.assertRaises(sppasTypeError):
                swappHistory().put(*given)
        with self.assertRaises(sppasTypeError):
            swappSyllables(None)
        for given in ((True, "p-t-i", list()), ("petit", 1, list()), ("petit", "p-t-i", "0")):
            with self.assertRaises(sppasTypeError):
                swappSyllables("fra").add(*given)

    # -----------------------------------------------------------------------

    def test_what_an_action_is_given(self):
        """The task is the value of event_name when there is no event_bake; what is not a number is refused."""
        threshold = "tailorphon_threshold"
        record = swappTailorphonRecord()
        record.parse({"event_name": "look_up", "tailorphon_token": "vol", "tailorphon_n": "3",
                      "tailorphon_unit": "syllables", threshold + "_" + FEWER: "0.5",
                      threshold + "_" + MORE: "2", threshold + "_" + FAR_MORE: "2.5"})
        self.assertEqual("look_up", record.task)
        self.assertEqual("vol", record.get_token())
        given = record.get_given()
        self.assertEqual(("3", "syllables"), (given["n"], given["unit"]))
        self.assertEqual(("0.5", "2", "2.5"), (given[FEWER], given[MORE], given[FAR_MORE]))

        record.parse({"event_name": "look_up", "tailorphon_n": "1.5", threshold + "_" + FEWER: "0.5",
                      threshold + "_" + MORE: ""})
        self.assertEqual("", record.get_token())
        given = record.get_given()
        self.assertEqual(("0", "0.5", ""), (given["n"], given[FEWER], given[MORE]))
        self.assertNotIn(FAR_MORE, given)

    # -----------------------------------------------------------------------

    def test_what_a_change_is_given(self):
        """A token and its pronunciations, whose number ends the name of their field, or a rank."""
        record = swappTailorphonRecord()
        record.parse({"event_bake": "add_token", "tailorphon_token": "pot",
                      "tailorphon_pronunciations_1": "p-o",
                      "tailorphon_pronunciations_2": "", "tailorphon_pronunciations_3": "p-O-t",
                      "tailorphon_pronunciations_5": "p"})
        self.assertEqual(["p-o", "", "p-O-t"], record.get_pronunciations())
        self.assertEqual("", record.get_pronunciation())
        self.assertEqual(0, record.get_rank())

        record.parse({"event_name": "change_pronunciation", "tailorphon_pronunciation": "p-o",
                      "tailorphon_new_pronunciation": "p-O", "tailorphon_rank": "2"})
        self.assertEqual(list(), record.get_pronunciations())
        self.assertEqual(("p-o", "p-O", 2),
                         (record.get_pronunciation(), record.get_new_pronunciation(), record.get_rank()))

    # -----------------------------------------------------------------------

    def test_the_language_is_the_one_of_the_task(self):
        """The page transmits the field of each action: the one of the task is read."""
        record = swappTailorphonRecord()
        transmitted = {"tailorphon_open_language": "eng", "tailorphon_import_language": "fra",
                       "event_bake": "tailor"}
        record.parse(transmitted)
        self.assertEqual("eng", record.language)
        transmitted["event_bake"] = "tailor_file"
        record = swappTailorphonRecord()
        record.parse(transmitted)
        self.assertEqual("fra", record.language)
        transmitted["tailorphon_rules_language"] = "ita"
        transmitted["event_bake"] = "syllabify"
        record = swappTailorphonRecord()
        record.parse(transmitted)
        self.assertEqual("ita", record.language)

    # -----------------------------------------------------------------------

    def test_what_the_table_shows(self):
        """The task which gave it is transmitted from a page to the next one, with the answer to a question too."""
        record = swappTailorphonRecord()
        self.assertEqual("", record.shown_task)
        self.assertNotIn("tailorphon_shown_task", record.serialize_page())
        record.shown_task = "syllabify"
        carried = record.serialize_page()
        self.assertEqual({"tailorphon_shown_task": "syllabify"}, carried)
        for answer in ("", "yes"):
            carried["tailorphon_answer"] = answer
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual("syllabify", record.shown_task)

    # -----------------------------------------------------------------------

    def test_a_new_language(self):
        """Its code is read when it is the choice, and the language of SPPAS otherwise."""
        record = swappTailorphonRecord()
        transmitted = {"tailorphon_import_choice": "new", "tailorphon_import_language": "fra",
                       "tailorphon_import_code": " gal ", "event_bake": "tailor_file"}
        record.parse(transmitted)
        self.assertEqual(("", "gal"),
                         (record.language, record.code))

        transmitted["tailorphon_import_choice"] = "sppas"
        record = swappTailorphonRecord()
        record.parse(transmitted)
        self.assertEqual(("fra", None),
                         (record.language, record.code))

        # It is the choice of the action to import a dictionary only.
        transmitted["tailorphon_import_choice"] = "new"
        transmitted["tailorphon_open_language"] = "eng"
        transmitted["event_bake"] = "tailor"
        record = swappTailorphonRecord()
        record.parse(transmitted)
        self.assertEqual(("eng", None),
                         (record.language, record.code))

    # -----------------------------------------------------------------------

    def test_what_a_dictionary_is_created_from(self):
        """It is read with the code of its new language, and a question carries both."""
        record = swappTailorphonRecord()
        record.parse({"tailorphon_create_choice": "empty", "tailorphon_create_code": " gal ",
                      "tailorphon_open_language": "fra",
                      "event_name": "create_dictionary"})
        self.assertEqual(("", "gal"),
                         (record.language, record.code))
        self.assertEqual("empty", record.source)

        carried = record.serialize_question()
        self.assertEqual({"tailorphon_asking_task": "create_dictionary", "tailorphon_carried_language": "",
                          "tailorphon_carried_code": "gal", "tailorphon_carried_source": "empty"},
                          carried)
        carried["tailorphon_answer"] = "yes"
        record = swappTailorphonRecord()
        record.parse(carried)
        self.assertEqual(("gal", "empty"), (record.code, record.source))

        # The language it is created from is read and carried only when the choice requires it.
        for source, expected in (("empty", ""), ("language", "fra")):
            record = swappTailorphonRecord()
            record.parse({"tailorphon_create_choice": source, "tailorphon_create_code": "gal",
                          "tailorphon_create_language": "fra",
                          "event_name": "create_dictionary"})
            self.assertEqual((expected, "gal"),
                             (record.language, record.code))
            carried = record.serialize_question()
            carried["tailorphon_answer"] = "yes"
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual((source, expected, "gal"),
                             (record.source, record.language, record.code))

        # Another task carries none.
        record = swappTailorphonRecord()
        record.parse({"tailorphon_create_choice": "empty", "tailorphon_open_language": "fra",
                      "event_name": "tailor"})
        self.assertEqual(("", None), (record.source, record.code))

    # -----------------------------------------------------------------------

    def test_what_is_imported(self):
        """It is read with the language of the dictionary, and a question carries both."""
        for source in ("dictionary", "ipa", "corpus"):
            record = swappTailorphonRecord()
            record.parse({"tailorphon_import_source": source, "tailorphon_import_language": "fra",
                          "event_name": "tailor_file"})
            self.assertEqual((source, "fra"), (record.source, record.language))
            carried = record.serialize_question()
            carried["tailorphon_answer"] = "yes"
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual((source, "fra"), (record.source, record.language))

    # -----------------------------------------------------------------------

    def test_the_file_of_the_dictionary(self):
        """Its path and its name are read when it is saved, and are not the ones of a result."""
        record = swappTailorphonRecord()
        transmitted = {"tailorphon_dictionary_path": " /a ", "tailorphon_dictionary_name": " b.dict ",
                       "tailorphon_path": "/c",
                       "tailorphon_name": "d.csv", "event_name": "save_as"}
        record.parse(transmitted)
        self.assertEqual(("/a", "b.dict"), (record.get_path(), record.get_name()))
        transmitted["event_name"] = "save_result"
        record.parse(transmitted)
        self.assertEqual(("/c", "d.csv"), (record.get_path(), record.get_name()))
        transmitted["event_name"] = "save"
        record.parse(transmitted)
        self.assertEqual(("", ""), (record.get_path(), record.get_name()))

    # -----------------------------------------------------------------------

    def test_the_criteria(self):
        """Their number ends the names of their fields; the button says whether one of them is enough."""
        self.assertEqual(list(), swappTailorphonRecord().get_criteria().get_all())
        column = "tailorphon_criterion_column"
        function = "tailorphon_criterion_function"
        value = "tailorphon_criterion_value"
        data = {column + "_1": "token", function + "_1": "exact",
                value + "_1": " a", column + "_2": "pronunciation",
                function + "_2": "contains", "tailorphon_criterion_negated_2": "True",
                value + "_2": "@", column + "_4": "token"}
        expected = (("token", "exact", " a"), ("pronunciation", "not_contains", "@"))
        any_of_them = "extract_any"
        for sent, logic_bool in (("extract", "and"), (any_of_them, "or")):
            data["event_name"] = sent
            record = swappTailorphonRecord()
            record.parse(data)
            self.assertEqual("extract", record.task)
            self.assertEqual(sent, record.get_sent_task())
            self.assertEqual(criteria_of(logic_bool, expected).serialize(), record.get_criteria().serialize())
            self.assertEqual("", record.get_kept())
        for sent, logic_bool in (("remove_tokens", "and"), ("remove_tokens_any", "or")):
            data["event_name"] = sent
            record = swappTailorphonRecord()
            record.parse(data)
            self.assertEqual("remove_tokens", record.task)
            self.assertEqual(sent, record.get_sent_task())
            self.assertEqual(criteria_of(logic_bool, expected).serialize(), record.get_criteria().serialize())
        for kept in ("matching", "all"):
            data["tailorphon_kept"] = kept
            record.parse(data)
            self.assertEqual(kept, record.get_kept())
            self.assertEqual(kept, record.get_given()["kept"])

    # -----------------------------------------------------------------------

    def test_a_question_carries_a_new_language(self):
        """Its code is given again with the answer, even if it is missing."""
        for code in ("gal", ""):
            record = swappTailorphonRecord()
            record.parse({"tailorphon_import_choice": "new", "tailorphon_import_code": code,
                          "event_bake": "tailor_file"})
            carried = record.serialize_question()
            self.assertEqual({"tailorphon_asking_task": "tailor_file", "tailorphon_carried_language": "",
                              "tailorphon_carried_code": code}, carried)
            carried["tailorphon_answer"] = "yes"
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual(("", code),
                             (record.language, record.code))

    # -----------------------------------------------------------------------

    def test_the_answer_to_a_question(self):
        """The task which asked it is asked again, with what it carried; without an answer, it is not."""
        record = swappTailorphonRecord()
        record.parse({"tailorphon_import_language": "fra", "event_bake": "tailor_file"})
        self.assertIsNone(record.get_answer())
        self.assertEqual(dict(), record.serialize_page())
        carried = record.serialize_question()
        self.assertEqual({"tailorphon_asking_task": "tailor_file", "tailorphon_carried_language": "fra"},
                         carried)

        carried["tailorphon_import_language"] = "eng"
        for answer, expected in (("yes", True), ("no", False)):
            carried["tailorphon_answer"] = answer
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertIs(expected, record.get_answer())
            self.assertEqual("tailor_file", record.task)
            self.assertEqual("fra", record.language)

        for answer in ("", "anything"):
            carried["tailorphon_answer"] = answer
            carried["event_bake"] = "open"
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertIsNone(record.get_answer())
            self.assertEqual("open", record.task)

# ---------------------------------------------------------------------------


class TestTailorphonMessages(unittest.TestCase):
    """The view writes everything the user reads: the model and the controllers only name it."""

    def setUp(self):
        """Read the modules of the model and of the controllers."""
        app = os.path.dirname(sys.modules[swappTailorphonModel.__module__].__file__)
        names = [os.path.join(app, "tailorphon_{}.py".format(name))
                 for name in ("model", "controller", "record", "exc")]
        for package in ("models", "controllers"):
            folder = os.path.join(app, package)
            names.extend(os.path.join(folder, name) for name in os.listdir(folder) if name.endswith(".py") is True)
        self.sources = dict()
        for name in names:
            with open(name, "r", encoding="utf-8") as fd:
                self.sources[name] = fd.read()

    # -----------------------------------------------------------------------

    def test_only_the_view_has_messages(self):
        """No module of the model nor of the controllers uses a message; only one controller has the view."""
        self.assertGreater(len(self.sources), 20)
        for name in self.sources:
            self.assertNotIn("MSG_", self.sources[name], name)
            if os.path.basename(name) != "tailorphon_controller.py":
                self.assertNotRegex(self.sources[name], r"import \w*View\b", name)

    # -----------------------------------------------------------------------

    def test_every_reason_is_said(self):
        """Each reason an action is refused or fails for has its message, and each message has its reason."""
        reasons = set()
        for name in self.sources:
            source = self.sources[name]
            reasons.update(re.findall(r'swappRefused(?:Action|File)\("(\w+)"', source))
            reasons.update(re.findall(r'self\)\.__init__\("(\w+)"', source))
            for operation in source.split("def _get_failure(self)")[1:]:
                reasons.update(re.findall(r'return "(\w+)"', operation.split("# ----")[0]))
        self.assertEqual(sorted(MSG_ERRORS), sorted(reasons))

    # -----------------------------------------------------------------------

    def test_a_refusal(self):
        """It names the reason, with the values it bears on, and the view says it in words."""
        refusal = swappRefusedAction("unknown_token", "petiit")
        self.assertEqual(("unknown_token", ("petiit",)), (refusal.get_reason(), refusal.get_values()))
        self.assertEqual('The dictionary does not contain "petiit".', swappMessageView().write_error(refusal))
        # What has no message.
        with self.assertRaises(sppasKeyError):
            swappMessageView().write_error(swappRefusedAction("anything"))
        with self.assertRaises(sppasKeyError):
            swappMessageView().write_question({"name": "anything", "filename": ""})
        with self.assertRaises(sppasKeyError):
            swappMessageView().write_progress("anything")
        self.assertIsInstance(swappTooLargeFile(), swappRefusedFile)
        self.assertIsInstance(swappTooLargeFile(), OSError)
        self.assertEqual("file_exists a.csv", str(swappRefusedFile("file_exists", "a.csv")))

    # -----------------------------------------------------------------------

    def test_the_rows_of_a_result(self):
        """The model gives why a pronunciation is suspicious as data, and the view says it in words."""
        given = {"fewer": "0.5", "more": "1.4", "far_more": "1.8"}
        rows = [("eau", "o", "1", "3", "fewer", "0.5"), ("x", "i-k-s", "3", "1", "more", "1.4")]
        self.assertEqual([("eau", "o", "1 phoneme for 3 characters: fewer than 0.5 times as many"),
                          ("x", "i-k-s", "3 phonemes for 1 character: more than 1.4 times as many")],
                         swappResultView("suspicious_pronunciations", given, rows).get_rows())
        self.assertEqual([("x", "i-k-s")], swappResultView("look_up", {"token": "x"}, [("x", "i-k-s")]).get_rows())

# ---------------------------------------------------------------------------


class TestTailorphonViewController(unittest.TestCase):
    """The view, its parts, and the controller."""

    def setUp(self):
        # The head is the one the response of swapp gives the tree it creates.
        self.tree = HTMLTree("test_tailorphon")
        self.tree.head = swappHeadNode(self.tree.identifier, title="Tailorphon")
        self.view = swappTailorphonView(self.tree)

    # -----------------------------------------------------------------------

    @staticmethod
    def record_of(sent: dict, **shown) -> swappTailorphonRecord:
        """Return the record of a request, with what is to be shown.

        :param sent: (dict) What the page sent
        :param shown: (dict) What is to be shown, by its name

        """
        record = swappTailorphonRecord()
        record.parse(sent)
        for name in shown:
            record.set_extra(name, shown[name])

        return record

    # -----------------------------------------------------------------------

    def form_of(self, task: str, proposed: dict) -> str:
        """Return the form of an action.

        :param task: (str) The task of the action
        :param proposed: (dict) What its form proposes

        """
        return self.view.get_form(self.record_of(dict(), form=task, proposed=proposed)).serialize()

    # -----------------------------------------------------------------------

    def loading_of(self, sent: dict, resources: dict, asked: str = "") -> swappLoadingView:
        """Return the view of the actions which load a dictionary.

        :param sent: (dict) What the page sent
        :param resources: (dict) What the resources of SPPAS allow
        :param asked: (str) The action of the menu the user asked for

        """
        return swappLoadingView(self.tree.body_main.identifier,
                                self.record_of(sent, resources=resources, asked=asked))

    # -----------------------------------------------------------------------

    def result_of(self, result: swappResult, accepted: bool = True, local: bool = True) -> str:
        """Return the dialog of a result.

        :param result: (swappResult) What a search found
        :param accepted: (bool) Its file is not too large
        :param local: (bool) The server is the local one

        """
        shown = {"task": result.get_task(), "given": result.get_given(), "rows": result.get_rows(),
                 "nb_rows": result.get_nb_rows(), "counted": result.is_counted(), "accepted": accepted, "local": local,
                 "has_pronunciations": swappSearchModel.has_pronunciations(result.get_task())}
        return self.view.get_dialog(self.record_of(dict(), result=shown)).serialize()

    # -----------------------------------------------------------------------

    def test_the_view_is_given_a_record(self):
        """Anything else is refused."""
        with self.assertRaises(sppasTypeError):
            self.view.populate_tree_content(dict())
        with self.assertRaises(sppasTypeError):
            swappTailorphonView(dict())
        self.view.populate_tree_content(self.record_of(dict(), resources=resources_of(list())))

    # -----------------------------------------------------------------------

    def test_the_parts_of_the_page_are_not_written_yet(self):
        """The parts of the actions which are not written yet are not built."""
        with self.assertRaises(NotImplementedError):
            swappColumnChooserNode(self.tree.body_main.identifier)
        for action in (tailorphon_actions.remove_pronunciations, tailorphon_actions.rewrite,
                       tailorphon_actions.suggest):
            self.assertFalse(action.has_form())

    # -----------------------------------------------------------------------

    def test_the_actions_on_the_dictionary(self):
        """One button per domain, which shows its actions; one which is not relevant is disabled."""
        parent = self.tree.body_main.identifier
        record = self.record_of(dict(), relevant=["look_up", "homophones"])
        bar = swappActionBarView(parent, record).create().serialize()
        self.assertTrue(bar.strip().startswith(
            '<section id="tailorphon_action_bar" aria-label="Actions on the dictionary" hidden>'))
        self.assertEqual(6, len(MSG_DOMAINS))
        # The export is in the menu.
        actions = len(MSG_ACTIONS) - 1
        for domain in MSG_DOMAINS:
            identifier = "tailorphon_action_bar_" + domain
            self.assertIn('<button type="button" aria-expanded="false" aria-controls="{}">'.format(identifier), bar)
            self.assertIn('<section id="{}" aria-label='.format(identifier), bar)
        self.assertEqual(7, bar.count(" hidden>"))
        self.assertEqual(actions + 6, bar.count("<button"))
        self.assertEqual(actions - 2, bar.count(" disabled>"))

        # An action which is given something asks for its form; another one is done. The page stays the same.
        button = '<button type="submit" form="{}" name="{}" value="{}">'
        for task in ("look_up_form", "homophones"):
            self.assertIn(button.format("tailorphon_form", "event_name", task), bar)

        # It is shown when a dictionary is open, and the actions of each domain are hidden until the user asks.
        record = self.record_of({"tailorphon_dictionary": "open"})
        bar = swappActionBarView(parent, record).create().serialize()
        self.assertEqual(6, bar.count(" hidden>"))
        self.assertEqual(0, bar.count('aria-expanded="true"'))

    # -----------------------------------------------------------------------

    def test_the_form_of_an_action(self):
        """What the action is given, and its button; every field belongs to the form."""
        for task in ("look_up", "orthographic_neighbors", "pronunciation_neighbors"):
            form = self.form_of(task, {"token": ""})
            self.assertTrue(form.strip().startswith('<fieldset id="tailorphon_action_form">'))
            self.assertIn('<label for="tailorphon_token">', form)
            self.assertEqual({"tailorphon_token": "", "event_name": task},
                             swappPageFields(form).submitted("event_name", task))

        form = self.form_of("distribution", {"units": ["phonemes"]})
        self.assertEqual({"tailorphon_n": "2", "tailorphon_unit": "phonemes",
                          "event_name": "distribution"},
                         swappPageFields(form).submitted("event_name", "distribution"))
        self.assertIn('<option value="phonemes">', form)
        self.assertIn('<option value="syllables" disabled>', form)

        form = self.form_of("suspicious_pronunciations",
                            {"thresholds": swappVerificationModel.get_default_thresholds()})
        threshold = "tailorphon_threshold"
        self.assertEqual({threshold + "_" + FEWER: "0.5", threshold + "_" + MORE: "1.4",
                          threshold + "_" + FAR_MORE: "1.8", "event_name": "suspicious_pronunciations"},
                         swappPageFields(form).submitted("event_name", "suspicious_pronunciations"))

    # -----------------------------------------------------------------------

    def test_the_form_to_save_an_imported_dictionary(self):
        """The path and the name of its file, both empty, and the button."""
        form = self.form_of("save_as", dict())
        self.assertEqual("Save the dictionary", form.split("<legend>")[1].split("</legend>")[0].strip())
        for field in ("tailorphon_dictionary_path", "tailorphon_dictionary_name"):
            self.assertIn('<label for="{}">'.format(field), form)
        self.assertEqual({"tailorphon_dictionary_path": "", "tailorphon_dictionary_name": "",
                          "event_name": "save_as"},
                         swappPageFields(form).submitted("event_name", "save_as"))

    # -----------------------------------------------------------------------

    def test_the_form_to_syllabify(self):
        """The languages, in the given order, the first one being the one which is sent, and the button."""
        form = self.form_of("syllabify", {"languages": ["fra", "eng"]})
        self.assertIn('<label for="tailorphon_rules_language">', form)
        self.assertEqual({"tailorphon_rules_language": "fra", "event_name": "syllabify"},
                         swappPageFields(form).submitted("event_name", "syllabify"))
        self.assertLess(form.index('value="fra"'), form.index('value="eng"'))
        self.assertNotIn("event_bake", form)

    # -----------------------------------------------------------------------

    def test_the_form_of_a_change(self):
        """What the user wrote, one key per phoneme, and the pronunciations of the token."""
        proposed = {"token": 'l"a', "pronunciation": "b-{", "new_pronunciation": "p", "pronunciations": ["a-b", ""],
                    "variants": [("chat", "a"), ("chat", "b-{")], "phonemes": ["a", '"', "{"]}
        second = "tailorphon_pronunciations_2"
        form = self.form_of("add_token", proposed)
        self.assertEqual({"tailorphon_token": 'l"a', "tailorphon_pronunciations_1": "a-b", second: "",
                          "event_name": "add_token"},
                         swappPageFields(form).submitted("event_name", "add_token"))
        self.assertEqual(2, form.count('class="wexa-key-piano"'))
        self.assertEqual(6, form.count('class="wexa-key-piano-key"'))
        self.assertIn('data-target="{}" data-key-sep="-"'.format(second), form)
        self.assertIn('class="wexa-key-piano-key" value="&quot;"', form)
        self.assertIn('type="button" data-asks="add_token_next_form"', form)

        form = self.form_of("add_pronunciation", proposed)
        self.assertEqual({"tailorphon_token": 'l"a', "tailorphon_pronunciation": "b-{",
                          "event_name": "add_pronunciation"},
                         swappPageFields(form).submitted("event_name", "add_pronunciation"))
        self.assertNotIn("data-asks", form)

        form = self.form_of("change_pronunciation", proposed)
        self.assertEqual({"tailorphon_token": 'l"a', "tailorphon_pronunciation": "b-{",
                          "tailorphon_new_pronunciation": "p", "event_name": "change_pronunciation"},
                         swappPageFields(form).submitted("event_name", "change_pronunciation"))
        self.assertIn('data-asks="change_pronunciation_next_form"', form)

        form = self.form_of("remove_pronunciation", proposed)
        self.assertEqual(2, form.count("<option"))
        self.assertNotIn("wexa-key-piano", form)

        history = swappHistory.parse([["vil", ["v-i-l"]], ["petit", ["p-@-t-i", "p-t-i"]]])
        form = self.form_of("restore", {"removed": history.get_removed()})
        self.assertEqual({"tailorphon_rank": "1", "event_name": "restore"},
                         swappPageFields(form).submitted("event_name", "restore"))
        self.assertIn('<tr><th scope="row">petit</th><td>p-t-i</td><td>2</td></tr>', form)
        self.assertIn("petit (rank 2)", form)
        self.assertNotIn(" disabled", form)

        # There is nothing to restore: the button is disabled.
        form = self.form_of("restore", {"removed": list()})
        button = form[form.index("<button"):]
        self.assertTrue(button[:button.index(">")].endswith(" disabled"))

        # There is no key while the dictionary has no phoneme.
        field = swappPronunciationNode(self.tree.body_main.identifier, "name", "Pronunciation", "", list()).serialize()
        self.assertNotIn("wexa-key-piano", field)

    # -----------------------------------------------------------------------

    def test_the_dialog_of_a_result(self):
        """The summary names it; then the table, or that nothing was found, or how many are too many."""
        dialog = self.result_of(swappResult("look_up", {"token": "<b>"}, [("<b>", "b-e")]))
        self.assertTrue(dialog.strip().startswith('<dialog id="tailorphon_result_dialog" class="hidden-alert"'))
        self.assertIn('aria-labelledby="tailorphon_result_dialog_h"', dialog)
        self.assertIn('<h2 id="tailorphon_result_dialog_h">', dialog)
        self.assertIn("Look up a token: &lt;b&gt;", dialog)
        self.assertIn('<tr><th scope="row">&lt;b&gt;</th><td>b-e</td></tr>', dialog)

        dialog = self.result_of(swappResult("look_up", {"token": "<b>"}))
        self.assertIn("The dictionary does not contain &quot;&lt;b&gt;&quot;.", dialog)
        self.assertNotIn("<table", dialog)

        dialog = self.result_of(swappResult("distribution", {"n": "3", "unit": "phonemes"}))
        self.assertIn("Compute a distribution: n = 3, phonemes", dialog)
        self.assertIn("Nothing was found.", dialog)

        result = swappResult("minimal_pairs")
        result.set_counted(301, 5000)
        dialog = self.result_of(result)
        self.assertIn("Find the minimal pairs", dialog)
        self.assertIn("301 minimal pairs were found.", dialog)
        self.assertNotIn("<table", dialog)
        self.assertNotIn(MSG_ERRORS["too_many_pairs"], dialog)

    # -----------------------------------------------------------------------

    def test_the_dialog_of_a_result_saves_it(self):
        """It transmits what found it, the path if the user gives one, and the name; too large, it says why not."""
        criteria = criteria_of("or", (("token", "not_exact", '"'),))
        for task, given, expected in (
                ("look_up", {"token": '"b'}, {"tailorphon_result_token": '"b'}),
                ("distribution", {"n": "3", "unit": "phonemes"},
                 {"tailorphon_result_n": "3", "tailorphon_result_unit": "phonemes"}),
                ("minimal_pairs", dict(), dict()),
                ("extract", {"kept": "all"} | criteria.serialize(),
                 {"tailorphon_result_kept": "all", "tailorphon_result_logic": "or",
                  "tailorphon_result_column_1": "token",
                  "tailorphon_result_function_1": "not_exact", "tailorphon_result_value_1": '"'}),
                ("suspicious_pronunciations", {"fewer": "0.5", "more": "1.4", "far_more": "1.8"},
                 {"tailorphon_result_fewer": "0.5", "tailorphon_result_more": "1.4",
                  "tailorphon_result_far_more": "1.8"})):
            result = swappResult(task, given)
            transmitted = swappPageFields(self.result_of(result)).submitted("event_name", "save_result")
            expected.update({"tailorphon_result_task": task, "tailorphon_path": "", "tailorphon_name": "",
                             "event_name": "save_result"})
            if swappSearchModel.has_pronunciations(task) is True:
                expected["tailorphon_new_code"] = ""
            self.assertEqual(expected, transmitted)
            record = self.record_of(transmitted)
            self.assertEqual(task, record.get_result_task())
            self.assertEqual({"task": task} | result.get_given(), record.get_result_given())

        result = swappResult("minimal_pairs")
        result.set_counted(2, 50)
        dialog = self.result_of(result, False, False)
        self.assertNotIn("tailorphon_path", dialog)
        self.assertIn(MSG_ERRORS["too_many_pairs"], dialog)
        self.assertIn('value="save_result" disabled', dialog)

    # -----------------------------------------------------------------------

    def test_the_table(self):
        """A caption, the names of the columns, and one row per pronunciation whose token is the header."""
        rows = [("petit", "p-@-t-i"), ("petit", "p-t-i"), ("<&>", "&")]
        table = swappTableNode(self.tree.body_main.identifier, "What it shows", ("Token", "Pronunciation"),
                                 rows).serialize()
        self.assertEqual(2, table.count('<th scope="col">'))
        self.assertIn("What it shows", table)
        self.assertEqual(3, table.count('<th scope="row">'))
        self.assertIn('<tr><th scope="row">petit</th><td>p-@-t-i</td></tr>', table)
        self.assertIn('<tr><th scope="row">petit</th><td>p-t-i</td></tr>', table)
        self.assertIn('<tr><th scope="row">&lt;&amp;&gt;</th><td>&amp;</td></tr>', table)

    # -----------------------------------------------------------------------

    def menu_of(self, relevant: list, asked: str) -> str:
        """Return the menu.

        :param relevant: (list) The tasks of the actions which are relevant
        :param asked: (str) The action the user asked for

        """
        record = self.record_of(dict(), relevant=relevant, asked=asked)
        return swappMenuView(self.tree.body_main.identifier, record).create().serialize()

    # -----------------------------------------------------------------------

    def test_the_menu(self):
        """Five buttons with their icon: import, open, create, save and export; one not relevant is disabled."""
        button = '<button class="action-button" type="submit" name="event_bake" value="{}" data-icon="{}"{}>'
        alone = '<button class="action-button" type="submit" name="event_name" value="{}" data-icon="{}"{}>'
        disclosure = ' aria-controls="{}" aria-expanded="{}"'
        relevant = ["import", "open", "create"]
        menu = self.menu_of(relevant, "")
        menu_start = '<form id="{}" method="post" class="wrap-panel" aria-label="Menu of Tailorphon" novalidate>'
        menu_start = menu_start.format("tailorphon_form")
        self.assertTrue(menu.strip().startswith(menu_start))
        self.assertEqual(5, menu.count("<button"))
        import_parts = "tailorphon_files_panel" + " " + "tailorphon_import_panel"
        positions = (
            menu.find(button.format("import", "import", disclosure.format(import_parts, "false"))),
            menu.find(alone.format("open", "open", disclosure.format("tailorphon_open_panel", "false"))),
            menu.find(alone.format("create", "add",
                                   disclosure.format("tailorphon_create_panel", "false"))),
            menu.find(alone.format("save", "save", " disabled")),
            menu.find(alone.format("export_form", "export",
                                   disclosure.format("tailorphon_action_form", "false") + " disabled"))
        )
        for position in positions:
            self.assertGreaterEqual(position, 0)
        self.assertEqual(sorted(positions), list(positions))

        # The button of the part the user asked for says that it is shown.
        menu = self.menu_of(relevant, "open")
        self.assertIn(alone.format("open", "open", disclosure.format("tailorphon_open_panel", "true")),
                      menu)
        self.assertEqual(1, menu.count('aria-expanded="true"'))

        menu = self.menu_of(relevant, "import")
        self.assertIn(button.format("import", "import", disclosure.format(import_parts, "true")), menu)
        self.assertEqual(1, menu.count('aria-expanded="true"'))

        menu = self.menu_of(["save", "export"], "")
        self.assertIn(alone.format("save", "save", ""), menu)
        self.assertIn(alone.format("export_form", "export", disclosure.format("tailorphon_action_form", "false")),
                      menu)

    # -----------------------------------------------------------------------

    def test_the_question_before_a_replacement(self):
        """The question names the dialog; its fields and its two buttons belong to the form."""
        carried = {"tailorphon_asking_task": "tailor", "tailorphon_carried_language": 'f"ra'}
        record = self.record_of({"event_name": "tailor", "tailorphon_open_language": 'f"ra'},
                                question={"name": "replace_reference", "filename": "/dict/<it>.dict"})
        self.assertEqual(carried, record.serialize_question())
        dialog = self.view.get_dialog(record).serialize()
        self.assertTrue(dialog.strip().startswith('<dialog id="tailorphon_confirmation_dialog"'))
        self.assertIn('aria-labelledby="tailorphon_confirmation_dialog_p"', dialog)
        self.assertIn('<p id="tailorphon_confirmation_dialog_p">', dialog)
        self.assertIn("&lt;it&gt;.dict is a dictionary of SPPAS. Do you want to replace it?", dialog)
        self.assertEqual(2, dialog.count("<button"))
        for answer in ("yes", "no"):
            self.assertEqual({"tailorphon_asking_task": "tailor", "tailorphon_carried_language": 'f"ra',
                              "tailorphon_answer": answer},
                             swappPageFields(dialog).submitted("tailorphon_answer", answer))

    # -----------------------------------------------------------------------

    def test_the_action_to_import_a_dictionary(self):
        """The choice, the languages, none being chosen, the code and the button; all belong to the form."""
        parent = self.tree.body_main.identifier
        panel = self.loading_of(dict(), resources_of(["eng", "fra"]), "import").create_import().serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="tailorphon_import_panel">'))
        self.assertIn("Import a dictionary", panel)
        self.assertIn('class="toggle-group" role="radiogroup" aria-label=', panel)
        self.assertEqual(2, panel.count('type="radio"'))
        for identifier in ("tailorphon_import_source", "tailorphon_import_language", "tailorphon_import_code"):
            self.assertIn('<label for="{}">'.format(identifier), panel)
        self.assertEqual(1, panel.count('type="text"'))
        self.assertIn('<select id="tailorphon_import_language" name="tailorphon_import_language" '
                      'form="tailorphon_form">', panel)
        self.assertIn('<option value="">', panel)
        self.assertIn('<option value="eng">', panel)
        self.assertIn('<option value="fra">', panel)
        self.assertNotIn("selected", panel)

        # What is imported comes first: a dictionary, unless the user says something else.
        choice = panel.split('<select id="tailorphon_import_source" name="tailorphon_import_source" '
                             'form="tailorphon_form">')[1]
        choice = choice.split("</select>")[0]
        self.assertEqual(["dictionary", "ipa", "corpus"],
                         [option.split('"')[0] for option in choice.split('<option value="')[1:]])
        self.assertLess(panel.index('id="tailorphon_import_source"'), panel.index('type="radio"'))

        # The button, disabled until a language is given, and why.
        self.assertIn('<p id="{}"> {} </p>'.format("tailorphon_import_state", MSG_ERRORS["no_language"]),
                      " ".join(panel.split()))
        button = '<button id="{}" type="submit" form="{}" name="event_name" value="{}"'.format(
            "tailorphon_import_button", "tailorphon_form", "tailor_file")
        disabled = button + ' disabled aria-describedby="tailorphon_import_state">'
        disabled_in_window = disabled.replace(
            '"tailor_file"', '"tailor_file" data-window="{}" data-section="{}"'.format(MSG_BROWSE,
                                                                                       MSG_MENU_ACTIONS["import"]))
        self.assertEqual(MSG_BROWSE, panel.split(disabled_in_window)[1].split("</button>")[0].strip())

        # Without a window to choose the file, it is given in the section of the files.
        resources = resources_of(["eng", "fra"], True, True, False)
        panel = self.loading_of(dict(), resources, "import").create_import().serialize()
        self.assertEqual(MSG_MENU_ACTIONS["import"],
                         panel.split(disabled)[1].split("</button>")[0].strip())

        # What does not belong to the choice is disabled, and is not sent.
        self.assertEqual({"tailorphon_import_source": "dictionary",
                          "tailorphon_import_choice": "sppas",
                          "tailorphon_import_language": ""},
                         swappPageFields(panel).fields_of("tailorphon_form"))

        # Hidden until the user asks for it with the menu.
        panel = self.loading_of(dict(), resources_of(list()), "").create_import().serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="tailorphon_import_panel" hidden>'))

    # -----------------------------------------------------------------------

    def test_a_dictionary_in_ipa_without_the_phonemes(self):
        """It can't be chosen, and it is said why."""
        parent = self.tree.body_main.identifier
        panel = self.loading_of(dict(), resources_of(["fra"]), "import").create_import().serialize()
        self.assertNotIn(MSG_ERRORS["no_phonemes"], panel)
        self.assertNotIn(" disabled>", panel.split('type="radio"')[0])

        panel = self.loading_of(dict(), resources_of(["fra"], True, False, True), "import").create_import().serialize()
        self.assertIn('<option value="ipa" disabled>', panel)
        self.assertEqual(1, panel.split('type="radio"')[0].count(" disabled>"))
        self.assertIn(MSG_ERRORS["no_phonemes"], panel)
        self.assertIn('aria-describedby="tailorphon_import_source_state"', panel)

    # -----------------------------------------------------------------------

    def test_the_action_to_import_a_dictionary_with_what_was_given(self):
        """What is imported and the language of SPPAS are chosen, or the code of the new one is written."""
        parent = self.tree.body_main.identifier
        sent = {"event_name": "tailor_file", "tailorphon_import_source": "dictionary",
                "tailorphon_import_language": "fra"}
        panel = self.loading_of(sent, resources_of(["eng", "fra"]), "import").create_import().serialize()
        self.assertIn('<option value="fra" selected>', panel)
        self.assertEqual(2, panel.count("selected"))
        self.assertNotIn(" disabled", panel.split('value="tailor_file"')[1].split(">")[0])
        self.assertIn('<p id="tailorphon_import_state" hidden>', panel)

        sent = {"event_name": "tailor_file", "tailorphon_import_source": "dictionary",
                "tailorphon_import_choice": "new",
                "tailorphon_import_code": 'G"<al'}
        panel = self.loading_of(sent, resources_of(["eng", "fra"]), "import").create_import().serialize()
        self.assertEqual(1, panel.count("selected"))
        self.assertEqual({"tailorphon_import_source": "dictionary",
                          "tailorphon_import_choice": "new",
                          "tailorphon_import_code": 'G"<al'},
                         swappPageFields(panel).fields_of("tailorphon_form"))
        self.assertNotIn(" disabled", panel.split('value="tailor_file"')[1].split(">")[0])

        sent["tailorphon_import_source"] = "ipa"
        panel = self.loading_of(sent, resources_of(["eng", "fra"]), "import").create_import().serialize()
        self.assertIn('<option value="ipa" selected>', panel)
        self.assertEqual(1, panel.count("selected"))

        # A new language has a code.
        sent["tailorphon_import_code"] = ""
        panel = self.loading_of(sent, resources_of(["eng", "fra"]), "import").create_import().serialize()
        self.assertIn(" disabled", panel.split('value="tailor_file"')[1].split(">")[0])

    # -----------------------------------------------------------------------

    def test_the_action_to_open_a_dictionary(self):
        """The languages given, and the button; every field belongs to the form."""
        panel = self.loading_of(dict(), resources_of(["eng", "fra"]), "open").create_open().serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="tailorphon_open_panel">'))
        self.assertIn('<label for="tailorphon_open_language">', panel)
        self.assertIn('<select id="tailorphon_open_language" name="tailorphon_open_language" '
                      'form="tailorphon_form">', panel)
        self.assertIn('<option value="eng">', panel)
        self.assertIn('<option value="fra">', panel)
        self.assertIn('<button type="submit" form="tailorphon_form" name="event_name" value="tailor">',
                      panel)

        # No language at all, until the Setup app of SPPAS has been run.
        panel = self.loading_of(dict(), resources_of(list()), "open").create_open().serialize()
        self.assertNotIn("<option value=", panel)

        # Hidden until the user asks for it with the menu.
        panel = self.loading_of(dict(), resources_of(list()), "").create_open().serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="tailorphon_open_panel" hidden>'))

    # -----------------------------------------------------------------------

    def test_the_action_to_create_a_dictionary(self):
        """What it is created from, its code, and the button: each field has a label which says what it is for."""
        panel = self.loading_of(dict(), resources_of(["eng", "fra"]), "create").create_creation().serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="tailorphon_create_panel">'))
        self.assertEqual("Create a dictionary", panel.split("<legend>")[1].split("</legend>")[0].strip())
        labels = [part.split("</label>")[0].split(">", 1) for part in panel.split("<label ")[1:]]
        self.assertEqual([('for="tailorphon_create_choice"', "Initial content of the dictionary"),
                          ('for="tailorphon_create_language"',
                           "Copy the entries of the dictionary of this language"),
                          ('for="tailorphon_create_second_language"',
                           "Add the entries of the dictionary of this language"),
                          ('for="tailorphon_create_code"', "Code of the new dictionary")],
                         [(attribute, text.strip()) for attribute, text in labels])
        self.assertIn('<select id="tailorphon_create_choice" name="tailorphon_create_choice" '
                      'form="tailorphon_form">', panel)
        self.assertEqual(8, panel.count("<option value="))
        self.assertIn('<option value="empty">', panel)

        # The two languages which are merged are different ones at first.
        self.assertEqual(1, panel.count(" selected"))
        second = panel.split('<div id="tailorphon_create_second_language_field" hidden>')[1]
        self.assertIn('<option value="fra" selected>', second.split("</div>")[0])
        for source in ("ipa", "corpus"):
            self.assertNotIn('value="{}"'.format(source), panel)

        # What the code is for, and what it can be, is said with its field.
        self.assertIn('<input id="{0}" type="text" name="{0}" form="{1}" value="" aria-describedby="{2}" />'.format(
            "tailorphon_create_code", "tailorphon_form", "tailorphon_create_code_help"), panel)
        text = panel.split('<p id="tailorphon_create_code_help">')[1].split("</p>")[0]
        self.assertIn("abc.dict", text)
        self.assertIn("At most 8 characters", text)

        # The fields are in the order of what the user is asked, then the button.
        button = '<button type="submit" form="{}" name="event_name" value="{}">'.format(
            "tailorphon_form", "create_dictionary")
        positions = [panel.index(part) for part in ('<select id="tailorphon_create_choice"',
                                                    '<select id="tailorphon_create_language"',
                                                    '<input id="tailorphon_create_code" type="text"',
                                                    '<p id="tailorphon_create_code_help"',
                                                    button)]
        self.assertEqual(sorted(positions), positions)

        # The language it is created from is hidden with its label, until the choice requires it.
        field = panel.split('<div id="tailorphon_create_language_field" hidden>')[1]
        field = field.split("</div>")[0]
        self.assertIn('<label for="tailorphon_create_language">', field)
        self.assertIn('<select id="tailorphon_create_language" name="tailorphon_create_language" '
                      'form="tailorphon_form">', field)
        self.assertNotIn("tailorphon_create_code", field)
        sent = {"event_name": "create_dictionary", "tailorphon_create_choice": "language",
                "tailorphon_create_language": "fra", "tailorphon_create_code": "gal"}
        panel = self.loading_of(sent, resources_of(["eng", "fra"]), "create").create_creation().serialize()
        self.assertIn('<div id="tailorphon_create_language_field">', panel)
        self.assertIn('<option value="language" selected>', panel)
        self.assertIn('<option value="fra" selected>', panel)
        self.assertEqual(3, panel.count(" selected"))
        self.assertIn('<div id="tailorphon_create_second_language_field" hidden>', panel)

        # Both languages are shown when they are merged.
        sent = {"event_name": "create_dictionary", "tailorphon_create_choice": "two_languages",
                "tailorphon_create_language": "fra", "tailorphon_create_second_language": "eng",
                "tailorphon_create_code": "gal"}
        panel = self.loading_of(sent, resources_of(["eng", "fra"]), "create").create_creation().serialize()
        self.assertIn('<div id="tailorphon_create_language_field">', panel)
        self.assertIn('<div id="tailorphon_create_second_language_field">', panel)
        fields = swappPageFields(panel).fields_of("tailorphon_form")
        self.assertEqual(("fra", "eng"),
                         (fields["tailorphon_create_language"], fields["tailorphon_create_second_language"]))

        # With what the user gave, when the dictionary could not be created.
        sent = {"event_name": "create_dictionary", "tailorphon_create_choice": "fillers",
                "tailorphon_create_code": '"g'}
        panel = self.loading_of(sent, resources_of(list()), "create").create_creation().serialize()
        self.assertIn(' value="&quot;g"', panel)
        self.assertIn('<option value="fillers" selected>', panel)
        self.assertEqual(1, panel.count(" selected"))

        # Hidden until the user asks for it with the menu.
        panel = self.loading_of(dict(), resources_of(list()), "").create_creation().serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="tailorphon_create_panel" hidden>'))

    # -----------------------------------------------------------------------

    def test_what_a_dictionary_can_be_created_from(self):
        """What requires more dictionaries than SPPAS provides, or its fillers when they are missing, is disabled."""
        fillers = "the fillers of SPPAS"
        language = "the entries of the dictionary of a language"
        two = "by merging two languages"
        for languages, provided, expected in ((list(), True, [language, two]), (["fra"], True, [two]),
                                              (["eng", "fra"], True, list()), (["eng", "fra"], False, [fillers])):
            resources = resources_of(languages, provided)
            panel = self.loading_of(dict(), resources, "create").create_creation().serialize()
            disabled = [option.split("</option>")[0].strip() for option in panel.split(" disabled>")[1:]]
            self.assertEqual(expected, disabled)
            self.assertEqual(4 + 2 * len(languages), panel.count("</option>"))

    # -----------------------------------------------------------------------

    def test_the_criteria_and_the_footer(self):
        """The section of the criteria is hidden and empty; the footer says the file, and whether it is saved."""
        section = swappCriteriaView(self.tree.body_main.identifier, swappTailorphonRecord()).create()
        self.assertEqual(0, section.children_size())
        self.assertIn('<section id="tailorphon_criteria" hidden>', section.serialize())

        empty = '<pid="tailorphon_dictionary_footer"></p>'
        for state, expected in (({"filename": "/a/<fra>.dict", "saved": True},
                                 "/a/&lt;fra&gt;.dict — what you see is saved"),
                                ({"filename": "/a/fra.dict", "saved": False},
                                 "/a/fra.dict — what you see is not saved")):
            footer = self.view.get_footer(swappTailorphonRecord()).serialize()
            self.assertEqual(empty, "".join(footer.split()))
            footer = self.view.get_footer(self.record_of(dict(), state=state)).serialize()
            self.assertIn(expected, footer)

    # -----------------------------------------------------------------------

    def test_the_section_of_the_criteria(self):
        """The action it serves, one line per criterion, and its buttons; what is not relevant is disabled."""
        columns = ["token", "pronunciation"]
        given = (("pronunciation", "startswith", "p"), ("token", "not_contains", '"<'))
        proposed = {"criteria": criteria_of("and", given).get_all(), "columns": columns,
                    "functions": swappCriteria.get_functions(), "kept": "matching"}
        section = self.form_of("extract", proposed)
        self.assertIn('<section id="tailorphon_criteria">', section)
        self.assertIn("Extract the tokens that meet criteria", section.split("<legend>")[1].split("</legend>")[0])
        column = "tailorphon_criterion_column"
        function = "tailorphon_criterion_function"
        value = "tailorphon_criterion_value"
        self.assertEqual({column + "_1": "pronunciation",
                          function + "_1": "startswith", value + "_1": "p",
                          column + "_2": "token", function + "_2": "contains",
                          "tailorphon_criterion_negated_2": "True", value + "_2": '"<',
                          "tailorphon_kept": "matching", "event_name": "extract"},
                         swappPageFields(section).submitted("event_name", "extract"))
        for name in MSG_COLUMNS:
            expected = 2
            if name in columns:
                expected = 0
            self.assertEqual(expected, section.count('<option value="{}" disabled>'.format(name)), name)
        for name in ("equal", "gt", "lt"):
            self.assertEqual(2, section.count('<option value="{}" disabled>'.format(name)))
        for sent in ("extract", "extract_any"):
            self.assertIn(' name="event_name" value="{}">'.format(sent), section)
        self.assertIn(' data-asks="extract_next_form"', section)

        # A removed token is removed with all its pronunciations: none is kept.
        removal = self.form_of("remove_tokens", proposed)
        self.assertIn("Remove the tokens that meet criteria", removal.split("<legend>")[1].split("</legend>")[0])
        self.assertNotIn("tailorphon_kept", removal)
        self.assertIn(' data-asks="remove_tokens_next_form"', removal)
        for sent in ("remove_tokens", "remove_tokens_any"):
            self.assertIn(' name="event_name" value="{}">'.format(sent), removal)

        # The two choices are there, and only the one which is proposed is checked.
        for kept in ("matching", "all"):
            proposed["kept"] = kept
            section = self.form_of("extract", proposed)
            self.assertEqual(2, section.count('type="radio"'))
            self.assertEqual(kept, swappPageFields(section).submitted("event_name", "extract")["tailorphon_kept"])
            self.assertIn(MSG_KEPT_CHOICES[kept], section)

        for logic, kept, said in (("and", "matching", "only the pronunciations that meet the criteria"),
                                  ("or", "all", "all the pronunciations of the tokens")):
            searched = {"kept": kept} | criteria_of(logic, given).serialize()
            self.assertEqual('Extract the tokens that meet criteria: Pronunciation starts with "p" ' + logic +
                             ' not (Token contains ""<"); ' + said,
                             swappResultView("extract", searched).get_text())

    # -----------------------------------------------------------------------

    @mock.patch.object(swappLoadingModel, "get_langlist", new=mock.Mock(return_value=["fra"]))
    def test_the_controller(self):
        """It refuses a wrong manager or view; it says which actions are relevant."""
        manager = swappFilesManager(self.tree.body_main.identifier)
        with self.assertRaises(sppasTypeError):
            swappTailorphonController("manager", self.view)
        with self.assertRaises(sppasTypeError):
            swappTailorphonController(manager, "view")

        controller = swappTailorphonController(manager, self.view)
        controller.handle({"event_bake": "anything"})
        controller.populate_view()
        self.assertFalse(controller.is_loading())

        # No folder of the session, so no dictionary: only the actions to import one, to open one and to create one;
        # the action to import one only when the server is the local one.
        with mock.patch.object(swapp_settings, "served_locally", True):
            self.assertEqual(["import", "open", "create"],
                             controller.get_relevant_actions())
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.assertEqual(["open", "create"], controller.get_relevant_actions())

# ---------------------------------------------------------------------------


class TestTailorphonConstructors(unittest.TestCase):
    """Whatever is created, it verifies the type of what it is given, and its value."""

    def test_the_views(self):
        """A part of the page has the identifier of a node, and a record."""
        record = swappTailorphonRecord()
        for parent in (None, 3, record):
            with self.assertRaises(sppasTypeError):
                swappBasePartView(parent, record)

        for parent in ("", " ", "two words", " body_main"):
            with self.assertRaises(sppasValueError):
                swappBasePartView(parent, record)

        for wrong in (None, "record", dict()):
            with self.assertRaises(sppasTypeError):
                swappBasePartView("body_main", wrong)

        # The views of the parts of the page are created the same way.
        for view in (swappActionBarView, swappCriteriaView, swappLoadingView, swappMenuView):
            with self.assertRaises(sppasValueError):
                view("two words", record)
            with self.assertRaises(sppasTypeError):
                view("body_main", "record")

    # -----------------------------------------------------------------------

    def test_the_view_of_a_result(self):
        """A result has the task of an action, what was given, and rows."""
        for task, given, rows in ((None, dict(), list()), ("look_up", "petit", list()), ("look_up", dict(), "rows")):
            with self.assertRaises(sppasTypeError):
                swappResultView(task, given, rows)

        with self.assertRaises(sppasValueError):
            swappResultView("anything", dict())

    # -----------------------------------------------------------------------

    def test_the_nodes(self):
        """The table and the field of a pronunciation."""
        for given in ((3, "Title", ("Token",), list()), ("parent", None, ("Token",), list()),
                      ("parent", "Title", "Token", list()), ("parent", "Title", ("Token",), 3)):
            with self.assertRaises(sppasTypeError):
                swappTableNode(*given)

        with self.assertRaises(sppasValueError):
            swappTableNode("two words", "Title", ("Token",), list())

        for given in ((3, "name", "Label", "", list()), ("parent", 3, "Label", "", list()),
                      ("parent", "name", 3, "", list()), ("parent", "name", "Label", None, list()),
                      ("parent", "name", "Label", "", "p t i")):
            with self.assertRaises(sppasTypeError):
                swappPronunciationNode(*given)

        for parent, name in (("two words", "name"), ("parent", "two words"), ("parent", "")):
            with self.assertRaises(sppasValueError):
                swappPronunciationNode(parent, name, "Label", "", list())

    # -----------------------------------------------------------------------

    def test_the_domains(self):
        """They are given the access to the folder of the session."""
        folder = swappFolderModel("")
        for domain in (swappConsultationModel, swappLoadingModel, swappModificationModel, swappSavingModel,
                       swappVerificationModel):
            for wrong in (None, "folder"):
                with self.assertRaises(sppasTypeError):
                    domain(wrong)

        consultation = swappConsultationModel(folder)
        verification = swappVerificationModel(folder)
        for given in (("folder", consultation, verification), (folder, verification, verification),
                      (folder, consultation, consultation)):
            with self.assertRaises(sppasTypeError):
                swappSearchModel(*given)

    # -----------------------------------------------------------------------

    def test_the_controller_of_the_record(self):
        """It is given a record and the model."""
        record = swappTailorphonRecord()
        model = swappTailorphonModel(swappFilesManager("body_main"), "")
        with self.assertRaises(sppasTypeError):
            swappTailorphonRecordController("record", model)

        with self.assertRaises(sppasTypeError):
            swappTailorphonRecordController(record, "model")

    # -----------------------------------------------------------------------

    def test_an_action(self):
        """It is described with the names of action_names, and with no other."""
        for given in ((None,), ("name", None), ("name", "", 3), ("name", "", "", "token"),
                      ("name", "", "", tuple(), ["dictionary"]), ("name", "", "", tuple(), tuple(), "yes"),
                      ("name", "", "", tuple(), tuple(), False, None)):
            with self.assertRaises(sppasTypeError):
                swappAction(*given)

        for given in (("",), ("name", "anything"), ("name", "", "anything"), ("name", "", "", ("anything",)),
                      ("name", "", "", tuple(), ("anything",))):
            with self.assertRaises(sppasValueError):
                swappAction(*given)

    # -----------------------------------------------------------------------

    def test_the_data(self):
        """The criteria, the columns, the phonemes, the filters, the syllabification and the reasons."""
        with self.assertRaises(sppasTypeError):
            swappCriteria(None)

        for logic_bool in ("", "xor"):
            with self.assertRaises(sppasValueError):
                swappCriteria(logic_bool)

        for columns in ("Token", ["Token"], ("Token", 3)):
            with self.assertRaises(sppasTypeError):
                swappCSVModel(columns)

        for phonemes in ("p", ("p",), ["p"]):
            with self.assertRaises(sppasTypeError):
                swappIPAModel(phonemes)

        with self.assertRaises(sppasTypeError):
            swappPronunciationFilters(dict())

        with self.assertRaises(sppasTypeError):
            swappPronunciationFilters(sppasDictPron(), list())

        with self.assertRaises(sppasTypeError):
            swappSyllabificationModel(swappFolderModel(""))

        with self.assertRaises(sppasTypeError):
            swappRefusedAction(3)

# ---------------------------------------------------------------------------


class TestTailorphonRequests(unittest.TestCase):
    """Open and Import, sent as the page sends them.

    SPPAS provides here two dictionaries, in resources of the tests, and the
    folders of the sessions stand in a temporary folder of the tests. The
    window which chooses a file is replaced by one which answers at once.

    """

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="test_tailorphon_")
        self.dict = os.path.join(self.root, "resources", "dict")
        os.makedirs(self.dict)
        for name, content in (("fra.dict", "petit [petit] p @ t i\npetit(2) [petit] p t i\nr&b [r&b] E R\n"),
                              ("eng.dict", "small [small] s m O: l\n")):
            with open(os.path.join(self.dict, name), "w", encoding="utf-8") as fd:
                fd.write(content)
        self.fillers = os.path.join(self.root, "resources", "fillers.dict")
        with open(self.fillers, "w", encoding="utf-8") as fd:
            fd.write("# [] sil\n* [] noise\n+ [] sp\n@ [] laugh\ndummy [] dummy\nfp [] fp\n")
        self.syll = os.path.join(self.root, "resources", "syll")
        os.makedirs(self.syll)
        for language in ("eng", "fra"):
            with open(os.path.join(self.syll, "syllConfig-{}.txt".format(language)), "w", encoding="utf-8") as fd:
                fd.write("\n".join(TestTailorphonSyllables.RULES) + "\n")
        self.imported = os.path.join(self.root, "mine.dict")
        with open(self.imported, "w", encoding="utf-8") as fd:
            fd.write("chat [chat] S a\n")

        self.asked = 0
        self.chosen = ""
        resources = mock.PropertyMock(return_value=os.path.join(self.root, "resources"))
        self.patchers = [
            mock.patch.object(type(paths), "resources", resources),
            mock.patch.object(tempfile, "tempdir", self.root),
            mock.patch("sppas.ui.swapp.services.files.files_chooser.FileChooserMixin", self.window()),
            mock.patch.object(swapp_settings, "served_locally", True)
        ]
        for patcher in self.patchers:
            patcher.start()
        self.recipe = swappTailorphonResponseRecipe()
        self.space = swappDepositSettings().space

    def tearDown(self):
        for patcher in self.patchers:
            patcher.stop()
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    def get_reason(self, operation, *given) -> str:
        """Return the reason an operation refuses what it is given, empty if it accepts it."""
        try:
            operation(*given)
        except (swappRefusedAction, swappRefusedFile) as e:
            return e.get_reason()

        return ""

    # -----------------------------------------------------------------------

    def test_what_can_be_loaded(self):
        """The model says whether a language, a source or a file is accepted, and why it is not."""
        model = swappLoadingModel(swappFolderModel(""))

        for language, code, reason in (("fra", None, ""), ("", None, "no_language"), ("xyz", None, "no_language"),
                                       ("", "", "no_code"), ("", "a b", "wrong_code"), ("", "abcdefghi", "wrong_code"),
                                       ("", "FRA", "language_exists"), ("", "new", "")):
            self.assertEqual(reason, self.get_reason(model.test_language, language, code), (language, code))

        for source, language, reason in (("empty", "", ""), ("fillers", "", ""), ("language", "fra", ""),
                                         ("language", "xyz", "no_reference"), ("anything", "", "not_performed"),
                                         ("two_languages", "eng", ""), ("two_languages", "", "no_reference")):
            self.assertEqual(reason, self.get_reason(model.test_source, source, language), (source, language))

        # The phonemes are only required for a dictionary in IPA, and the resources of the tests have none.
        self.assertEqual(list(), model.get_required_phonemes("dictionary"))
        self.assertEqual(list(), model.get_required_phonemes("corpus"))
        self.assertEqual("no_phonemes", self.get_reason(model.get_required_phonemes, "ipa"))
        self.assertEqual("not_performed", self.get_reason(model.get_required_phonemes, "anything"))

        # A file is recognized even if its path is written in another way.
        self.assertTrue(model.is_reference(os.path.join(self.dict, "fra.dict")))
        self.assertTrue(model.is_reference(os.path.join(self.dict, os.pardir, "dict", "fra.dict")))
        self.assertFalse(model.is_reference(self.imported))
        self.assertFalse(model.is_reference(os.path.join(self.dict, "missing.dict")))

    # -----------------------------------------------------------------------

    def test_what_can_be_replaced(self):
        """A dictionary with unsaved changes can't be, and there is nothing to lose without a dictionary."""
        self.assertTrue(swappLoadingModel(swappFolderModel("")).can_be_replaced())

        folder = swappFolderModel(swappFolderModel("").make())
        dictionary = sppasDictPron()
        dictionary.add_pron("petit", "p-t-i")
        for saved in (True, False):
            folder.write_dictionary(dictionary, swappDictionaryState("fra.dict", saved, "fra"))
            self.assertEqual(saved, swappLoadingModel(folder).can_be_replaced())

    # -----------------------------------------------------------------------

    def test_the_file_the_user_gives(self):
        """Locally, its folder exists and it does not; online, only its name is verified."""
        model = swappSavingModel(swappFolderModel(""))
        for path, name, reason in ((self.root, "new.dict", ""), (self.root, "", "wrong_file_name"),
                                   (self.root, "..", "wrong_file_name"), (self.root, "a/b.dict", "wrong_file_name"),
                                   ("missing", "new.dict", "no_path"), (self.root, "mine.dict", "file_exists")):
            self.assertEqual(reason, self.get_reason(model.test_file, path, name), (path, name))

        with mock.patch.object(swapp_settings, "served_locally", False):
            self.assertEqual("", self.get_reason(model.test_file, "missing", "mine.dict"))
            self.assertEqual("wrong_file_name", self.get_reason(model.test_file, "", ""))

    # -----------------------------------------------------------------------

    def test_the_folder_of_the_session(self):
        """It is made, or it is said why it is not."""
        model = swappTailorphonModel(swappFilesManager("body_main"), "")
        with mock.patch.object(swappFolderModel, "make", mock.Mock(side_effect=OSError)):
            self.assertEqual("no_folder", self.get_reason(model.make_folder))

        with mock.patch.object(swappFolderModel, "make", mock.Mock(return_value="")):
            self.assertEqual("every_folder_taken", self.get_reason(model.make_folder))

        self.assertGreater(len(model.make_folder()), 0)

    # -----------------------------------------------------------------------

    def test_the_available_actions(self):
        """The ones of the dictionary require it to be open; the ones which are not written are never available."""
        model = swappTailorphonModel(swappFilesManager("body_main"), "")
        self.assertEqual(["import", "open", "create"], model.get_relevant_tasks(False))
        self.assertFalse(model.is_available(tailorphon_actions.look_up, False))
        self.assertTrue(model.is_available(tailorphon_actions.look_up, True))
        self.assertFalse(model.is_available(tailorphon_actions.suggest, True))

        # Nothing was removed.
        self.assertFalse(model.is_available(tailorphon_actions.restore, True))

    # -----------------------------------------------------------------------

    def window(self):
        """Return the class of a window which answers what the test chose."""
        test = self

        class _Window(object):
            def ask_file(self, **kwargs):
                test.asked += 1
                return test.chosen

        return _Window

    # -----------------------------------------------------------------------

    def press(self, page: str, task: str) -> str:
        """Press the button of a task, and return the page which is shown then.

        What is answered alone is put in the page as TailorphonManager does.

        """
        if task in ("open", "create"):
            return self.show_form(page, task)
        if task in ("tailor", "tailor_file"):
            return self.show(page, swappPageFields(page).submitted("event_name", task))

        return self.recipe.bake(swappPageFields(page).submitted("event_bake", task))

    # -----------------------------------------------------------------------

    def send(self, events: dict) -> dict:
        """Send the events of an action which leaves the page the same, and return what the server answers."""
        self.recipe.bake(events, {"Accept": "application/json"})
        self.assertEqual(200, self.recipe.status.code)

        return json.loads(self.recipe.get_data())

    # -----------------------------------------------------------------------

    def show_form(self, page: str, task: str) -> str:
        """Press the button which asks for a form, and return the page with this form at its place.

        :param page: (str) The page the button is in
        :param task: (str) The task which asks for the form

        """
        answered = self.send(swappPageFields(page).submitted("event_name", task))
        self.assertEqual(["form"], list(answered))
        form = answered["form"].strip()
        for identifier in ("tailorphon_open_panel", "tailorphon_create_panel"):
            if form.startswith('<fieldset id="{}">'.format(identifier)):
                start = page.index('<fieldset id="{}"'.format(identifier))
                end = page.index("</fieldset>", start) + len("</fieldset>")
                return page[:start] + form + page[end:]

        if form.startswith('<section id="tailorphon_criteria">'):
            return TestTailorphonRequests.place_criteria(page, form)

        self.assertTrue(form.startswith('<fieldset id="tailorphon_action_form">'))
        start = page.index('<section id="tailorphon_action_bar"')
        return page[:start] + form + page[start:]

    # -----------------------------------------------------------------------

    @staticmethod
    def place_criteria(page: str, section: str) -> str:
        """Return a page with a section of the criteria in place of the former one, as TailorphonManager does.

        :param page: (str) The page
        :param section: (str) The section, in HTML

        """
        start = page.index('<section id="tailorphon_criteria"')

        return page[:start] + section + page[page.index("</section>", start) + len("</section>"):]

    # -----------------------------------------------------------------------

    @staticmethod
    def without(page: str, dialog: str) -> str:
        """Return a page without one of its dialogs.

        :param page: (str) The page
        :param dialog: (str) The identifier of the dialog

        """
        if ('<dialog id="{}"'.format(dialog) in page) is False:
            return page
        start = page.index('<dialog id="{}"'.format(dialog))

        return page[:start] + page[page.index("</dialog>", start) + len("</dialog>"):]

    # -----------------------------------------------------------------------

    @staticmethod
    def place(page: str, answered: dict) -> str:
        """Return a page with what the server answered at its place, as TailorphonManager does.

        :param page: (str) The page
        :param answered: (dict) The dialogs, the table, and what the page transmits from then on

        """
        for name in ("progress", "dialog"):
            if name in answered:
                end = page.rindex("</main>")
                page = page[:end] + answered[name] + page[end:]
        if "table" in answered:
            start = page.index("<table")
            page = page[:start] + answered["table"].strip() + page[page.index("</table>", start) + len("</table>"):]
        for name, value in answered.get("record", dict()).items():
            end = page.rindex("</main>")
            page = page[:end] + '<input type="hidden" form="{}" name="{}" value="{}">'.format(
                "tailorphon_form", name, html.escape(value, quote=True)) + page[end:]
        if "error" in answered:
            start = page.index(">", page.index('<dialog id="error_dialog"')) + 1
            page = page[:start] + html.escape(answered["error"]) + page[page.index("</dialog>", start):]

        return page

    # -----------------------------------------------------------------------

    def show(self, page: str, events: dict) -> str:
        """Send the events of an action which leaves the page the same, and return the page as it is then.

        :param page: (str) The page the action is in
        :param events: (dict) What the page sends

        """
        return TestTailorphonRequests.place(page, self.send(events))

    # -----------------------------------------------------------------------

    def ended(self, page: str) -> dict:
        """Wait for the end of the process a page follows, and return what the page sends then.

        :param page: (str) The page which holds the dialog of the progress

        """
        fields = swappPageFields(page).fields_of("tailorphon_form")
        waited = 0
        while swappProcess(fields[PROCESS_FIELD]).is_running() is True:
            self.assertLess(waited, 200)
            waited += 1
            time.sleep(0.05)

        return fields

    # -----------------------------------------------------------------------

    def loaded(self, page: str) -> str:
        """Wait for the end of a process, then return the page with what it gave, as TailorphonManager does."""
        fields = self.ended(page)
        if "event_bake" in fields:
            return self.recipe.bake(fields)

        return self.show(TestTailorphonRequests.without(page, swappProgressDialog.ID), fields)

    # -----------------------------------------------------------------------

    def open(self, language: str) -> str:
        """Open the dictionary of a language, and return the page which shows it."""
        page = self.press(self.recipe.bake(dict()), "open")

        return self.open_from(page, language)

    # -----------------------------------------------------------------------

    def open_from(self, page: str, language: str) -> str:
        """Open the dictionary of a language from a page which shows the form, and return the page which shows it."""
        events = swappPageFields(page).submitted("event_name", "tailor")
        self.assertIn("tailorphon_open_language", events)
        events["tailorphon_open_language"] = language

        return self.loaded(self.show(page, events))

    # -----------------------------------------------------------------------

    def import_file(self, page: str, language: str) -> str:
        """Import the file the test chose, and return the page which shows its progress, or why there is none."""
        page = self.press(page, "import")
        events = swappPageFields(page).submitted("event_name", "tailor_file")
        self.assertIn("tailorphon_import_language", events)
        events["tailorphon_import_language"] = language

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def import_new(self, page: str, code: str) -> str:
        """Import the file the test chose for a new language, and return the page as it is then.

        :param page: (str) The page the menu is in
        :param code: (str) The code of the language

        """
        page = self.press(page, "import")
        events = swappPageFields(page).submitted("event_name", "tailor_file")
        TestTailorphonRequests.give_new_language(events, code)

        return self.show(page, events)

    # -----------------------------------------------------------------------

    @staticmethod
    def give_new_language(events: dict, code: str) -> None:
        """Write a new language in the fields of the action to import a dictionary, as TailorphonManager has them sent.

        :param events: (dict) What the form sends, which is changed
        :param code: (str) The code of the language

        """
        events["tailorphon_import_choice"] = "new"
        events.pop("tailorphon_import_language", None)
        events["tailorphon_import_code"] = code

    # -----------------------------------------------------------------------

    def changed(self) -> tuple:
        """Return the page and the folder of a dictionary which has changes that are not saved."""
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        state = folder.read_state()
        dictionary = folder.read_dictionary()
        dictionary.add_pron("vil", "v-i-l")
        folder.write_dictionary(dictionary, state.get_changed())

        return self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form")), folder

    # -----------------------------------------------------------------------

    @staticmethod
    def said(page: str, dialog: str = "error_dialog") -> str:
        """Return what a dialog of the page holds, the one of the errors by default."""
        start = page.index(">", page.index('<dialog id="{}"'.format(dialog))) + 1
        return page[start:page.index("</dialog>", start)].strip()

    # -----------------------------------------------------------------------

    def test_open(self):
        """Its progress, over the page, then its table and its file; the dictionary of SPPAS is never written."""
        page = self.press(self.recipe.bake(dict()), "open")
        events = swappPageFields(page).submitted("event_name", "tailor")
        self.assertIn(events["tailorphon_open_language"], ("eng", "fra"))
        events["tailorphon_open_language"] = "fra"

        # The progress is answered alone, with the folder of the session, which the page transmits from then on.
        answered = self.send(events)
        self.assertEqual(["progress", "record"], sorted(answered))
        self.assertTrue(answered["progress"].strip().startswith('<dialog id="progress_dialog"'))
        self.assertIn("Loading fra.dict", answered["progress"])
        self.assertEqual(["tailorphon_deposit_folder"], list(answered["record"]))

        # The page is the one which is asked for at the end.
        page = TestTailorphonRequests.place(page, answered)
        self.assertEqual("tailor", swappPageFields(page).fields_of("tailorphon_form")["event_bake"])
        page = self.loaded(page)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertNotIn('<dialog id="progress_dialog"', page)
        self.assertIn('<fieldset id="tailorphon_open_panel" hidden>', page)
        self.assertNotIn("Tailorphon shows a pronunciation dictionary", page)
        self.assertEqual(3, page.count('<th scope="row">'))
        self.assertIn('<tr><th scope="row">petit</th><td>p-@-t-i</td></tr>', page)
        self.assertIn('<tr><th scope="row">petit</th><td>p-t-i</td></tr>', page)
        self.assertIn('<tr><th scope="row">r&amp;b</th><td>E-R</td></tr>', page)
        self.assertIn(os.path.join(self.dict, "fra.dict") + " — what you see is saved", page)
        with open(os.path.join(self.dict, "fra.dict"), encoding="utf-8") as fd:
            self.assertEqual("petit [petit] p @ t i\npetit(2) [petit] p t i\nr&b [r&b] E R\n", fd.read())
        self.assertEqual(["eng.dict", "fra.dict", "fra.dump"], sorted(os.listdir(self.dict)))

        # The dictionary stays in the page at the next request, and another one replaces it.
        page = self.press(page, "open")
        self.assertEqual(3, page.count('<th scope="row">'))
        page = self.open_from(page, "eng")
        self.assertEqual(1, page.count('<th scope="row">'))
        self.assertIn("eng.dict — what you see is saved", page)

        # One deposit folder was asked for, and the record of Tailorphon names it.
        self.assertEqual([swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"]],
                         os.listdir(self.space))

    # -----------------------------------------------------------------------

    def ask(self, page: str, task: str, given: dict) -> dict:
        """Press the button of an action which leaves the page the same, and return what the server answers.

        :param page: (str) The page which shows the dictionary
        :param task: (str) The task of the action
        :param given: (dict) What the user writes in its form

        """
        if task in WITH_FORM:
            page = self.show_form(page, task + "_form")
        events = swappPageFields(page).submitted("event_name", task)
        for name in given:
            self.assertIn(name, events)
            events[name] = given[name]

        answered = self.send(events)
        if ("progress" in answered) is False:
            return answered

        # What it was given stays in the page: it is sent again at the end.
        page = TestTailorphonRequests.place(page, answered)
        fields = self.ended(page)
        self.assertEqual(task, fields["event_name"])
        fields.update(given)

        return self.send(fields)

    # -----------------------------------------------------------------------

    def test_the_actions_are_shown_with_the_dictionary(self):
        """Hidden at first and while it is loading, then shown; a treatment which is not written is disabled."""
        hidden = '<section id="tailorphon_action_bar" aria-label="Actions on the dictionary" hidden>'
        shown = '<section id="tailorphon_action_bar" aria-label="Actions on the dictionary">'
        page = self.press(self.recipe.bake(dict()), "open")
        self.assertIn(hidden, page)
        page = self.show(page, swappPageFields(page).submitted("event_name", "tailor"))
        self.assertIn('<dialog id="progress_dialog"', page)
        self.assertIn(hidden, page)
        page = self.loaded(page)
        self.assertIn(shown, page)
        self.assertNotIn('<fieldset id="tailorphon_action_form">', page)

        button = page[page.index('value="remove_pronunciations"'):]
        self.assertTrue(button[:button.index(">")].endswith(" disabled"))

    # -----------------------------------------------------------------------

    def test_a_form_is_answered_alone(self):
        """The one of the menu or of an action on the dictionary, without the page nor the dictionary."""
        page = self.recipe.bake(dict())
        for task, identifier in (("open", "tailorphon_open_panel"),
                                 ("create", "tailorphon_create_panel")):
            answered = self.send(swappPageFields(page).submitted("event_name", task))
            self.assertEqual(["form"], list(answered))
            self.assertTrue(answered["form"].strip().startswith('<fieldset id="{}">'.format(identifier)))
        asked = self.send(swappPageFields(page).submitted("event_name", "open"))
        for language in ("eng", "fra"):
            self.assertIn('<option value="{}">'.format(language), asked["form"])

        # The form of an action on the dictionary requires one.
        for task in WITH_FORM:
            events = swappPageFields(page).fields_of("tailorphon_form")
            events["event_name"] = task + "_form"
            self.assertEqual(dict(), self.send(events))

        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        history = swappHistory()
        history.put("vil", ["v-i-l"])
        folder.write_removal(folder.read_dictionary(), history)
        page = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))

        # Only the one which offers the phonemes of the dictionary reads it.
        read_dictionary = swappFolderModel.read_dictionary
        for task in WITH_FORM:
            read = mock.Mock(side_effect=AssertionError)
            if task in ("add_token", "add_pronunciation", "change_pronunciation"):
                read = read_dictionary
            with mock.patch.object(swappFolderModel, "read_dictionary", read):
                answered = self.send(swappPageFields(page).submitted("event_name",
                                                                     task + "_form"))
                self.assertEqual(["form"], list(answered))
                start = '<fieldset id="tailorphon_action_form">'
                if task in ("extract", "remove_tokens"):
                    start = '<section id="tailorphon_criteria">'
                self.assertTrue(answered["form"].strip().startswith(start))
                self.assertIn(' value="{}"'.format(task), answered["form"])
                self.assertNotIn("tailorphon_dictionary_table", answered["form"])

    # -----------------------------------------------------------------------

    def test_the_form_of_an_action_is_not_in_the_page(self):
        """It is answered alone: the whole page has the section of the criteria, hidden, and the actions."""
        page = self.open("fra")
        events = swappPageFields(page).fields_of("tailorphon_form")
        for task in WITH_FORM:
            events["event_bake"] = task
            asked = self.recipe.bake(events)
            self.assertNotIn('<fieldset id="tailorphon_action_form">', asked)
            positions = (
                asked.index('<section id="tailorphon_criteria" hidden>'),
                asked.index('<section id="tailorphon_action_bar" aria-label="Actions on the dictionary">'),
                asked.index("<table")
            )
            self.assertEqual(sorted(positions), list(positions))
            self.assertEqual(0, main_of(asked).count('aria-expanded="true"'))

    # -----------------------------------------------------------------------

    def test_what_an_action_finds(self):
        """The dialog of the result is answered alone, and the dictionary stays as it was."""
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        state = folder.read_state()

        answered = self.ask(page, "look_up", {"tailorphon_token": "petit"})
        self.assertEqual(["dialog"], list(answered))
        self.assertIn("Look up a token: petit", answered["dialog"])
        self.assertEqual(2, answered["dialog"].count('<th scope="row">'))

        answered = self.ask(page, "look_up", {"tailorphon_token": "petiit"})
        self.assertIn("The dictionary does not contain &quot;petiit&quot;.", answered["dialog"])

        answered = self.ask(page, "homophones", dict())
        self.assertIn("Nothing was found.", answered["dialog"])

        answered = self.ask(page, "distribution", {"tailorphon_n": "2"})
        self.assertIn('<tr><th scope="row">t-i</th><td>2</td></tr>', answered["dialog"])

        answered = self.ask(page, "orthographic_neighbors", {"tailorphon_token": "petis"})
        self.assertEqual(2, answered["dialog"].count('<th scope="row">petit</th>'))

        answered = self.ask(page, "pronunciation_neighbors", {"tailorphon_token": "petit"})
        self.assertIn("Nothing was found.", answered["dialog"])

        answered = self.ask(page, "suspicious_pronunciations", {"tailorphon_threshold_" + FEWER: "0.7"})
        self.assertIn("2 phonemes for 3 characters: fewer than 0.7 times as many", answered["dialog"])
        self.assertIn("3 phonemes for 5 characters: fewer than 0.7 times as many", answered["dialog"])
        self.assertEqual(2, answered["dialog"].count('<th scope="row">'))

        self.assertEqual(state.serialize(), folder.read_state().serialize())
        shown = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))
        self.assertEqual(3, shown.count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def search(self, page: str, criteria: tuple, sent: str, kept: str = "matching") -> dict:
        """Write criteria, press one of the buttons which apply them, and return what the server answers at the end.

        :param page: (str) The page which shows the dictionary
        :param criteria: (tuple) What each one bears on, its function, True if it is negated, and its value
        :param sent: (str) What the button sends
        :param kept: (str) Which pronunciations are kept

        """
        page = self.show_form(page, "extract_form")
        events = swappPageFields(page).submitted("event_name", sent)
        self.assertEqual("matching", events["tailorphon_kept"])
        events["tailorphon_kept"] = kept
        for rank, (column, function, negated, value) in enumerate(criteria, 1):
            if rank > 1:
                # One more criterion is asked for: what the user wrote stays.
                events["event_name"] = "extract_next_form"
                answered = self.send(events)
                self.assertEqual(["form"], list(answered))
                page = TestTailorphonRequests.place_criteria(page, answered["form"])
                written = swappPageFields(page).submitted("event_name", sent)
                events["event_name"] = sent
                self.assertEqual(events, {name: written[name] for name in events})
                events = written
            for name, given in (("tailorphon_criterion_column", column), ("tailorphon_criterion_function", function),
                                ("tailorphon_criterion_value", value)):
                self.assertIn(name + "_" + str(rank), events)
                events[name + "_" + str(rank)] = given
            self.assertNotIn("tailorphon_criterion_negated_" + str(rank), events)
            if negated is True:
                events["tailorphon_criterion_negated_" + str(rank)] = "True"

        answered = self.send(events)
        if ("progress" in answered) is False:
            return answered
        ended = self.ended(TestTailorphonRequests.place(page, answered))
        self.assertEqual(sent, ended["event_name"])
        ended.update(events)

        return self.send(ended)

    # -----------------------------------------------------------------------

    def test_the_tokens_which_meet_criteria(self):
        """They are in the dialog of the result, with the criteria in words, and are saved in a dictionary."""
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        state = folder.read_state()
        criteria = (("pronunciation", "startswith", False, "p"),
                    ("pronunciation", "contains", True, "@"))
        any_of_them = "extract_any"
        only = "only the pronunciations that meet the criteria"
        every = "all the pronunciations of the tokens"
        for sent, kept, logic, said, expected in (
                ("extract", "matching", "and", only, "petit [petit] p t i\n"),
                ("extract", "all", "and", every, "petit [petit] p @ t i\npetit(2) [petit] p t i\n"),
                (any_of_them, "matching", "or", only,
                 "petit [petit] p @ t i\npetit(2) [petit] p t i\nr&b [r&b] E R\n")):
            answered = self.search(page, criteria, sent, kept)
            self.assertEqual(["dialog"], list(answered))
            self.assertIn("Pronunciation starts with &quot;p&quot; " + logic +
                          " not (Pronunciation contains &quot;@&quot;); " + said, answered["dialog"])
            self.assertEqual(expected.count("\n"), answered["dialog"].count('<th scope="row">'))

            shown = TestTailorphonRequests.place(page, answered)
            name = logic + "_" + kept + ".dict"
            saved = self.save_result(shown, self.root, name)
            self.assertIn(os.path.join(self.root, name), saved["dialog"])
            with open(os.path.join(self.root, name), "r", encoding="utf-8") as fd:
                self.assertEqual(expected, fd.read())

            # The file is a dictionary of sppas, and the one which stands there is not replaced.
            self.assertTrue(sppasDictPron(os.path.join(self.root, name), nodump=True).is_pron_of("petit", "p-t-i"))
            self.assertEqual({"error": MSG_ERRORS["file_exists"].format(name)},
                             self.save_result(shown, self.root, name))

        # What can't be written is said, and nothing is there.
        with mock.patch.object(sppasDictPron, "save_as_ascii", return_value=False):
            self.assertEqual({"error": MSG_ERRORS["result_not_saved"]},
                             self.save_result(shown, self.root, "failed.dict"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "failed.dict")))

        answered = self.search(page, (("token", "exact", False, "<b>"),), "extract")
        self.assertIn("Nothing was found.", answered["dialog"])
        self.assertNotIn("<b>", answered["dialog"])
        self.assertEqual(state.serialize(), folder.read_state().serialize())

    # -----------------------------------------------------------------------

    def test_the_tokens_which_meet_criteria_online(self):
        """The dictionary of these tokens is a download."""
        page = self.open("fra")
        with mock.patch.object(swapp_settings, "served_locally", False):
            shutil.copytree(self.space, swappDepositSettings().space)
            self.recipe = swappTailorphonResponseRecipe()
            answered = self.search(page, (("token", "contains", False, "&"),), "extract")
            shown = TestTailorphonRequests.place(page, answered)
            asked = self.ask_for_page(shown, self.save_result(shown, "", "found.dict"))
            self.assertEqual("r&b [r&b] E R\n".encode("utf-8"), self.download(asked))

    # -----------------------------------------------------------------------

    def test_criteria_on_the_syllables(self):
        """They require that the dictionary is syllabified: what they bear on is disabled until then."""
        page = self.open("fra")
        disabled = '<option value="syllables" disabled>'
        self.assertIn(disabled, self.show_form(page, "extract_form"))
        criteria = (("syllables", "exact", False, "p-@"),)
        self.assertEqual({"error": MSG_ERRORS["syllables_expected"]}, self.search(page, criteria, "extract"))

        page = self.syllabify(page, "fra")
        self.assertNotIn(disabled, self.show_form(page, "extract_form"))
        for kept, nb_rows in (("matching", 1), ("all", 2)):
            answered = self.search(page, criteria, "extract", kept)
            self.assertIn("Syllables is exactly &quot;p-@&quot;", answered["dialog"])
            self.assertEqual(nb_rows, answered["dialog"].count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def test_criteria_which_are_refused(self):
        """A regular expression which is not valid is said; what no page sends is ignored."""
        page = self.open("fra")
        with mock.patch.object(swappSearchModel, "perform", side_effect=AssertionError):
            self.assertEqual({"error": MSG_ERRORS["wrong_regexp"]},
                             self.search(page, (("token", "regexp", False, "("),), "extract"))
            self.assertEqual(dict(),
                             self.search(page, (("token", "aligned", False, "a"),), "extract"))
            self.assertEqual(dict(), self.search(page, (("frequency", "exact", False, "a"),), "extract"))
            self.assertEqual(dict(), self.search(page, (("token", "exact", False, "a"),), "extract", "some"))
            events = swappPageFields(page).fields_of("tailorphon_form")
            events["event_name"] = "extract"
            self.assertEqual(dict(), self.send(events))

    # -----------------------------------------------------------------------

    def test_the_progress_of_an_action(self):
        """A search, a syllabification: its progress alone, named by what the user asked for; not a token."""
        page = self.open("fra")
        for task, given, said in (("homophones", dict(), "Find the homophones"),
                                  ("minimal_pairs", dict(), "Find the minimal pairs"),
                                  ("distribution", {"tailorphon_n": "3"},
                                   "Compute a distribution: n = 3, phonemes"),
                                  ("orthographic_neighbors", {"tailorphon_token": "<a>"}, ": &lt;a&gt;"),
                                  ("pronunciation_neighbors", {"tailorphon_token": "petit"}, ": petit"),
                                  ("suspicious_pronunciations", dict(), "Find the suspicious pronunciations"),
                                  ("syllabify", dict(), MSG_PROGRESS["syllabify"])):
            shown = page
            if task in WITH_FORM:
                shown = self.show_form(page, task + "_form")
            events = swappPageFields(shown).submitted("event_name", task)
            events.update(given)
            answered = self.send(events)
            self.assertEqual(["progress", "record"], sorted(answered))
            label = answered["progress"].split('aria-label="')[1].split('"')[0]
            self.assertIn(said, label)
            self.ended(TestTailorphonRequests.place(shown, answered))

        self.assertEqual(["dialog"], list(self.send(dict(swappPageFields(page).fields_of("tailorphon_form"),
                                                         event_name="look_up"))))

    # -----------------------------------------------------------------------

    def test_the_result_is_the_one_which_was_asked_for(self):
        """The page is not shown the result of another action, nor what was found with something else."""
        page = self.open("fra")
        form = self.show_form(page, "distribution_form")
        events = swappPageFields(form).submitted("event_name", "distribution")
        fields = dict(events)
        fields.update(self.ended(TestTailorphonRequests.place(page, self.send(events))))
        self.assertIn("dialog", self.send(fields))

        fields["tailorphon_n"] = "3"
        self.assertEqual({"error": MSG_ERRORS["not_performed"]}, self.send(fields))
        fields["tailorphon_n"] = "2"
        fields["event_name"] = "homophones"
        self.assertEqual({"error": MSG_ERRORS["not_performed"]}, self.send(fields))

        # Another dictionary takes the place of the one it was found in.
        self.open_from(self.press(page, "open"), "eng")
        fields["event_name"] = "distribution"
        self.assertEqual({"error": MSG_ERRORS["not_performed"]}, self.send(fields))

    # -----------------------------------------------------------------------

    def test_a_process_which_cannot_be_started(self):
        """It is said, and nothing is done."""
        page = self.open("fra")
        with mock.patch.object(swappProcess, "start", side_effect=OSError):
            self.assertEqual({"error": MSG_ERRORS["not_performed"]},
                             self.ask(page, "homophones", dict()))
            shown = self.press(page, "open")
            self.assertEqual({"error": MSG_ERRORS["not_performed"]},
                             self.send(swappPageFields(shown).submitted("event_name", "tailor")))

    # -----------------------------------------------------------------------

    def test_a_process_whose_file_cannot_be_read(self):
        """The page is shown, and says that the action failed."""
        page = self.open("fra")
        answered = self.send(swappPageFields(page).submitted("event_name", "homophones"))
        sent = self.ended(self.place(page, answered))
        with mock.patch.object(swappProcess, "read", side_effect=OSError):
            with mock.patch.object(swappProcess, "is_running", side_effect=OSError):
                self.assertEqual(MSG_ERRORS["not_performed"], self.send(sent)["error"])

    # -----------------------------------------------------------------------

    def syllabify(self, page: str, language: str) -> str:
        """Syllabify the dictionary, and return the page which is shown once it is done.

        :param page: (str) The page which shows the dictionary
        :param language: (str) The language whose rules are applied

        """
        return self.loaded(self.ask_to_syllabify(page, language))

    # -----------------------------------------------------------------------

    def ask_to_syllabify(self, page: str, language: str) -> str:
        """Ask to syllabify the dictionary, and return the page which shows its progress, or why there is none.

        :param page: (str) The page which shows the dictionary
        :param language: (str) The language whose rules are applied

        """
        page = self.show_form(page, "syllabify_form")
        events = swappPageFields(page).submitted("event_name", "syllabify")
        self.assertIn("tailorphon_rules_language", events)
        events["tailorphon_rules_language"] = language

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def test_syllabify(self):
        """The page shows the syllables, their classes and their structures, and still does at the next request."""
        row = '<tr><th scope="row">petit</th><td>p-@-t-i</td><td>p-@.t-i</td><td>P-V.P-V</td><td>C-V.C-V</td></tr>'
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        state = folder.read_state()
        self.assertEqual(2, page.count('<th scope="col">'))
        self.assertIn('<option value="syllables" disabled>',
                      self.show_form(page, "distribution_form"))

        # The table is answered alone, with what the page transmits from then on.
        progress = self.ask_to_syllabify(page, "fra")
        self.assertIn("<table", progress)
        answered = self.send(self.ended(progress))
        self.assertEqual(["record", "table"], sorted(answered))
        self.assertEqual("syllabify", answered["record"]["tailorphon_shown_task"])

        page = self.syllabify(page, "fra")
        self.assertEqual("", TestTailorphonRequests.said(page))
        for shown in (page, self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))):
            self.assertIn("The tokens and their pronunciations, syllabified", shown)
            self.assertEqual(5, shown.count('<th scope="col">'))
            for column in ("Syllables", "Syllable classes", "Syllable structures"):
                self.assertIn(column, shown)
            self.assertIn(row, TestTailorphonRequests.rows_of(shown))
            self.assertEqual(3, len(TestTailorphonRequests.rows_of(shown)))
        self.assertEqual("fra", folder.read_syllables().get_language())
        self.assertEqual(state.serialize(), folder.read_state().serialize())

        # A distribution can be computed over the syllables.
        answered = self.ask(page, "distribution", {"tailorphon_n": "1", "tailorphon_unit": "syllable classes"})
        self.assertIn('<tr><th scope="row">P-V</th><td>2</td></tr>', answered["dialog"])

        # The syllables of another language take their place.
        page = self.syllabify(page, "eng")
        self.assertEqual(5, page.count('<th scope="col">'))
        self.assertEqual("eng", folder.read_syllables().get_language())

    # -----------------------------------------------------------------------

    def test_nothing_else_is_done_while_the_dictionary_is_syllabified(self):
        """The progress is shown again, over the dictionary, and what would ask an action is not answered."""
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        goes_on = threading.Event()
        annotate = Syllabifier.annotate

        def wait_for_it(syllabifier, phonemes):
            goes_on.wait(10)
            return annotate(syllabifier, phonemes)

        with mock.patch.object(Syllabifier, "annotate", wait_for_it):
            page = self.ask_to_syllabify(page, "fra")
            process = swappPageFields(page).fields_of("tailorphon_form")[PROCESS_FIELD]
            while len(swappProcess(process).read()[1]) == 0:
                time.sleep(0.01)

            # An action which is answered alone.
            for task in ("homophones", "save", "tailor", "remove_token"):
                events = swappPageFields(page).fields_of("tailorphon_form")
                events["event_name"] = task
                events["tailorphon_token"] = "petit"
                answered = self.send(events)
                self.assertEqual(["progress", "record"], sorted(answered))
                self.assertEqual(process,
                                 swappPageFields(answered["progress"]).fields_of("tailorphon_form")[PROCESS_FIELD])
            self.assertEqual(2, len(folder.read_dictionary()))

            # The page: the dictionary, and over it the progress.
            for task in ("", "import", "syllabify"):
                events = swappPageFields(page).fields_of("tailorphon_form")
                self.assertEqual(process, events[PROCESS_FIELD])
                events.pop("event_name")
                events["event_bake"] = task
                shown = self.recipe.bake(events)
                self.assertIn('<dialog id="progress_dialog"', shown)
                self.assertIn('aria-label="{}"'.format(MSG_PROGRESS["syllabify"]), shown)
                self.assertEqual(3, shown.count('<th scope="row">'))
                self.assertIn('<fieldset id="tailorphon_import_panel" hidden>', shown)
                self.assertNotIn('<fieldset id="tailorphon_action_form">', shown)
            self.assertEqual(0, self.asked)
            self.assertEqual("", folder.read_syllables().get_language())
            goes_on.set()
            page = self.loaded(page)
            shown = self.loaded(shown)
        for one in (page, shown):
            self.assertNotIn('<dialog id="progress_dialog"', one)
            self.assertEqual(5, one.count('<th scope="col">'))

    # -----------------------------------------------------------------------

    def test_a_syllabified_dictionary_is_changed(self):
        """The rows have the columns the table shows, and a pronunciation which is added has no syllable."""
        page = self.syllabify(self.open("fra"), "fra")
        answered = self.change(page, "add_token",
                               {"tailorphon_token": "pot", "tailorphon_pronunciations_1": "p O"})
        self.assertEqual('<tr><th scope="row">pot</th><td>p-O</td><td></td><td></td><td></td></tr>',
                         answered["rows"][0]["rows"])
        page = self.assert_changed(page, answered)

        answered = self.change(page, "remove_pronunciation",
                               {"tailorphon_token": "petit", "tailorphon_pronunciation": "p-t-i"})
        self.assertEqual('<tr><th scope="row">petit</th><td>p-@-t-i</td><td>p-@.t-i</td><td>P-V.P-V</td>'
                         '<td>C-V.C-V</td></tr>', answered["rows"][0]["rows"])
        page = self.assert_changed(page, answered)

        # They have their syllables once the dictionary is syllabified again.
        page = self.syllabify(page, "fra")
        self.assertIn('<tr><th scope="row">pot</th><td>p-O</td><td>p-O</td><td>P-V</td><td>C-V</td></tr>', page)

    # -----------------------------------------------------------------------

    def test_another_dictionary_is_not_syllabified(self):
        """The page shows its tokens and their pronunciations, and the former one stays if it can't be loaded."""
        page = self.syllabify(self.open("fra"), "fra")
        with open(self.imported, "wb") as fd:
            fd.write(bytes(range(128, 256)))
        self.chosen = self.imported
        page = self.loaded(self.import_file(page, "fra"))
        self.assertIn("The dictionary mine.dict could not be loaded.", TestTailorphonRequests.said(page))
        self.assertEqual(5, page.count('<th scope="col">'))

        page = self.open_from(self.press(page, "open"), "eng")
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(['<tr><th scope="row">small</th><td>s-m-O:-l</td></tr>'],
                         TestTailorphonRequests.rows_of(page))
        self.assertEqual(2, page.count('<th scope="col">'))

    # -----------------------------------------------------------------------

    def test_the_language_which_is_proposed_first(self):
        """It is the one of the dictionary, by its code when it is a new one, if SPPAS syllabifies it."""
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        for language, code, first in (("fra", "", "fra"), ("eng", "", "eng"), ("", "eng", "eng"),
                                      ("", "fra", "fra")):
            folder.write_dictionary(folder.read_dictionary(),
                                    swappDictionaryState("/a/a.dict", True, language, code, False))
            form = self.show_form(page, "syllabify_form")
            events = swappPageFields(form).submitted("event_name", "syllabify")
            self.assertEqual(first, events["tailorphon_rules_language"])
            form = form[form.index('<select id="tailorphon_rules_language"'):]
            form = form[:form.index("</select>")]
            self.assertEqual(2, form.count("<option"))
            self.assertLess(form.index('value="{}"'.format(first)),
                            form.index('value="{}"'.format({"fra": "eng", "eng": "fra"}[first])))

        # A new language SPPAS does not syllabify: one of the others is proposed.
        folder.write_dictionary(folder.read_dictionary(), swappDictionaryState("/a/a.dict", True, "", "xyz", False))
        form = self.show_form(page, "syllabify_form")
        self.assertIn(swappPageFields(form).submitted("event_name", "syllabify")["tailorphon_rules_language"],
                      ("eng", "fra"))

    # -----------------------------------------------------------------------

    def test_a_syllabification_which_is_refused_or_fails(self):
        """It is said in the dialog of the errors, and the dictionary stays as it was."""
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        for language in ("xxx", ""):
            answered = self.ask_to_syllabify(page, language)
            self.assertNotIn('<dialog id="progress_dialog"', answered)
            self.assertIn(MSG_ERRORS["no_syllabification"], TestTailorphonRequests.said(answered))
            self.assertEqual(2, answered.count('<th scope="col">'))
        self.assertEqual(swappSyllables().serialize(), folder.read_syllables().serialize())

        with mock.patch.object(swappFolderModel, "write_syllables", side_effect=sppasIOError("a file")):
            answered = self.syllabify(page, "fra")
        self.assertIn(html.escape(MSG_ERRORS["not_syllabified"]), TestTailorphonRequests.said(answered))
        self.assertEqual(2, answered.count('<th scope="col">'))

        # The former syllables are still shown when the ones of another language can't be written.
        syllabified = self.syllabify(page, "fra")
        with mock.patch.object(swappFolderModel, "write_syllables", side_effect=sppasIOError("a file")):
            answered = self.syllabify(syllabified, "eng")
        self.assertIn(html.escape(MSG_ERRORS["not_syllabified"]), TestTailorphonRequests.said(answered))
        self.assertEqual(5, answered.count('<th scope="col">'))
        self.assertEqual("fra", folder.read_syllables().get_language())

        # The rules are no longer there: the action is not relevant, and the page shows the dictionary alone.
        page = self.syllabify(page, "fra")
        self.assertEqual(5, page.count('<th scope="col">'))
        shutil.rmtree(self.syll)
        os.makedirs(self.syll)
        page = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))
        self.assertIn(MSG_ERRORS["no_rules"], TestTailorphonRequests.said(page))
        self.assertEqual(2, page.count('<th scope="col">'))
        button = page[page.index('value="syllabify_form"'):]
        self.assertTrue(button[:button.index(">")].endswith(" disabled"))
        events = swappPageFields(page).fields_of("tailorphon_form")
        events["event_name"] = "syllabify"
        events["tailorphon_rules_language"] = "fra"
        self.assertEqual(dict(), self.send(events))

    # -----------------------------------------------------------------------

    def change(self, page: str, task: str, given: dict) -> dict:
        """Do an action which changes the dictionary, and return what the page receives.

        :param page: (str) The page which shows the dictionary
        :param task: (str) The task of the action
        :param given: (dict) What the user writes in its form

        """
        events = swappPageFields(page).fields_of("tailorphon_form")
        events["event_name"] = task
        events.update(given)

        return self.send(events)

    # -----------------------------------------------------------------------

    @staticmethod
    def rows_of(page: str) -> list:
        """Return the rows of the dictionary a page shows, one string each."""
        start = page.index("<tbody>", page.index('<table id="tailorphon_dictionary_table">')) + len("<tbody>")
        written = page[start:page.index("</tbody>", start)]
        return [row.strip() for row in written.split("\n") if len(row.strip()) > 0]

    # -----------------------------------------------------------------------

    def assert_changed(self, page: str, answered: dict) -> str:
        """Assert that the page, with the rows it receives, shows the dictionary as it is then.

        :param page: (str) The page which shows the dictionary before the change
        :param answered: (dict) What the page receives
        :return: (str) The page the server writes for the dictionary as it is then

        """
        self.assertNotIn("error", answered)
        rows = TestTailorphonRequests.rows_of(page)
        for changed in answered["rows"]:
            head = '<tr><th scope="row">{}</th>'
            token = head.format(html.escape(changed["token"]))
            after = head.format(html.escape(changed["after"]))
            rows = [row for row in rows if row.startswith(token) is False]
            place = 0
            for i, row in enumerate(rows, 1):
                if row.startswith(after):
                    place = i
            self.assertEqual(place == 0, len(changed["after"]) == 0)
            rows[place:place] = [row for row in changed["rows"].split("\n") if len(row) > 0]

        written = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))
        self.assertEqual(TestTailorphonRequests.rows_of(written), rows)
        self.assertIn("fra.dict — what you see is not saved", answered["footer"])
        self.assertTrue(answered["footer"].strip().startswith('<p id="tailorphon_dictionary_footer">'))
        for button in ("open", "save", "homophones",
                       "change_pronunciation_form"):
            self.assertIn(button, answered["relevant"])

        return written

    # -----------------------------------------------------------------------

    def ask_removal(self, page: str, sent: str, *criteria) -> dict:
        """Write criteria, press one of the buttons which remove the tokens, and return what is asked then.

        :param page: (str) The page which shows the dictionary
        :param sent: (str) What the button sends
        :param criteria: (tuple) What each one bears on, its function, and its value

        """
        page = self.show_form(page, "remove_tokens_form")
        events = swappPageFields(page).submitted("event_name", sent)
        for rank, given in enumerate(criteria, 1):
            for name, value in zip(("column", "function", "value"), given):
                events["tailorphon_criterion_{}_{:d}".format(name, rank)] = value

        answered = self.send(events)
        self.assertEqual(["progress", "record"], sorted(answered))
        ended = self.ended(TestTailorphonRequests.place(page, answered))
        self.assertEqual(sent, ended["event_name"])
        ended.update(events)

        return self.send(ended)

    # -----------------------------------------------------------------------

    def confirm_removal(self, page: str, asked: dict, answer: str) -> dict:
        """Answer the question asked before tokens are removed, and return what the page receives at the end.

        :param page: (str) The page which shows the dictionary
        :param asked: (dict) The dialog of the question, as the server answers it
        :param answer: (str) Yes or no

        """
        events = swappPageFields(TestTailorphonRequests.place(page, asked)).submitted("tailorphon_answer", answer)
        events["event_name"] = events["tailorphon_asking_task"]
        answered = self.send(events)
        if ("progress" in answered) is False:
            return answered

        # The question is no longer in the page: nothing of it is sent at the end.
        return self.send(self.ended(TestTailorphonRequests.place(page, answered)))

    # -----------------------------------------------------------------------

    def test_remove_the_tokens_which_meet_criteria(self):
        """They are counted, then removed after a yes only, with all their pronunciations, and can be restored."""
        page = self.open("fra")
        folder = swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"]

        # "petit" has a pronunciation which does not meet the criterion: it is removed too.
        criterion = ("pronunciation", "contains", "@")
        asked = self.ask_removal(page, "remove_tokens", criterion)
        self.assertEqual(["dialog"], list(asked))
        self.assertIn("1 tokens will be removed from the displayed dictionary. Do you confirm?", asked["dialog"])
        self.assertEqual(dict(), self.confirm_removal(page, asked, "no"))
        self.assertEqual(["petit", "r&b"], list(swappFolderModel(folder).read_dictionary()))
        self.assertTrue(swappFolderModel(folder).read_state().is_saved())
        self.assertEqual(0, len(swappFolderModel(folder).read_history()))

        answered = self.confirm_removal(page, self.ask_removal(page, "remove_tokens", criterion), "yes")
        self.assertEqual(["footer", "relevant", "rows"], sorted(answered))
        self.assertEqual([{"token": "petit", "after": "", "rows": ""}], answered["rows"])
        self.assertIn("restore_form", answered["relevant"])
        page = self.assert_changed(page, answered)
        self.assertEqual([("petit", ["p-@-t-i", "p-t-i"])], swappFolderModel(folder).read_history().get_removed())

        answered = self.change(page, "restore", {"tailorphon_rank": "1"})
        page = self.assert_changed(page, answered)

        # Several criteria, one of them being enough.
        given = (("token", "exact", "petit"), ("token", "contains", "&"))
        page = self.show_form(page, "remove_tokens_form")
        events = swappPageFields(page).submitted("event_name", "remove_tokens")
        events["event_name"] = "remove_tokens_next_form"
        self.assertIn("tailorphon_criterion_column_2", self.send(events)["form"])
        asked = self.ask_removal(page, "remove_tokens_any", *given)
        self.assertIn("2 tokens will be removed from the displayed dictionary. Do you confirm?", asked["dialog"])
        answered = self.confirm_removal(page, asked, "yes")
        self.assertEqual(["petit", "r&b"], [changed["token"] for changed in answered["rows"]])
        self.assertEqual(0, len(swappFolderModel(folder).read_dictionary()))

    # -----------------------------------------------------------------------

    def test_remove_tokens_which_is_refused(self):
        """No token is found, a criterion is wrong, another search was done, or the dictionary is not written."""
        page = self.open("fra")
        folder = swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"]
        self.assertEqual({"error": MSG_ERRORS["no_token_found"]},
                         self.ask_removal(page, "remove_tokens", ("token", "exact", "chat")))

        events = swappPageFields(self.show_form(page, "remove_tokens_form")).submitted("event_name", "remove_tokens")
        events.update({"tailorphon_criterion_function_1": "regexp", "tailorphon_criterion_value_1": "("})
        self.assertEqual({"error": MSG_ERRORS["wrong_regexp"]}, self.send(events))

        # What was counted is no longer the last result.
        criterion = ("token", "contains", "t")
        asked = self.ask_removal(page, "remove_tokens", criterion)
        self.ask(page, "homophones", dict())
        self.assertEqual({"error": MSG_ERRORS["not_performed"]}, self.confirm_removal(page, asked, "yes"))

        # The removal is never done without an answer.
        events = swappPageFields(page).fields_of("tailorphon_form")
        events["event_name"] = "remove_found_tokens"
        self.assertEqual(dict(), self.send(events))

        asked = self.ask_removal(page, "remove_tokens", criterion)
        with mock.patch.object(swappFolderModel, "write_removal", side_effect=sppasIOError("a file")):
            self.assertEqual({"error": MSG_ERRORS["not_changed"]}, self.confirm_removal(page, asked, "yes"))
        self.assertEqual(["petit", "r&b"], list(swappFolderModel(folder).read_dictionary()))

    # -----------------------------------------------------------------------

    def test_the_dictionary_is_changed(self):
        """The rows of the token are answered, and neither the page, nor the rows of the other tokens."""
        page = self.open("fra")
        restore = "restore_form"
        row = '<tr><th scope="row">{:s}</th><td>{:s}</td></tr>'

        given = {"tailorphon_token": "Pot", "tailorphon_pronunciations_1": "p i"}
        answered = self.change(page, "add_token", given)
        self.assertEqual(["rows", "relevant", "footer"], list(answered))
        self.assertEqual(1, len(answered["rows"]))
        self.assertEqual("pot", answered["rows"][0]["token"])
        self.assertEqual(row.format("pot", "p-i"), answered["rows"][0]["rows"])
        self.assertNotIn(restore, answered["relevant"])
        page = self.assert_changed(page, answered)

        # The keys of the form are the phonemes of the dictionary: it has one more.
        answered = self.change(page, "add_pronunciation",
                               {"tailorphon_token": "pot", "tailorphon_pronunciation": "p-O"})
        self.assertEqual(["rows", "relevant", "footer", "form"], list(answered))
        self.assertIn('class="wexa-key-piano-key" value="O"', answered["form"])
        self.assertEqual({"tailorphon_token": "pot", "tailorphon_pronunciation": "p-O",
                          "event_name": "add_pronunciation"},
                         swappPageFields(answered["form"]).submitted("event_name", "add_pronunciation"))
        self.assertEqual(row.format("pot", "p-i") + "\n" + row.format("pot", "p-O"), answered["rows"][0]["rows"])
        page = self.assert_changed(page, answered)

        answered = self.change(page, "remove_token", {"tailorphon_token": "Petit"})
        self.assertEqual([{"token": "petit", "after": "", "rows": ""}], answered["rows"])
        self.assertNotIn("form", answered)
        self.assertIn(restore, answered["relevant"])
        page = self.assert_changed(page, answered)

        # The form shows the removed tokens the history has then.
        self.change(page, "remove_token", {"tailorphon_token": "r&b"})
        page = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))
        answered = self.change(page, "restore", {"tailorphon_rank": "1"})
        self.assertEqual(2, answered["rows"][0]["rows"].count("<tr>"))
        self.assertEqual(1, answered["form"].count("<option"))
        self.assertNotIn(" disabled", answered["form"])
        self.assertIn(restore, answered["relevant"])
        page = self.assert_changed(page, answered)
        answered = self.change(page, "restore", {"tailorphon_rank": "1"})
        self.assertEqual("r&b", answered["rows"][0]["token"])
        self.assertEqual(0, answered["form"].count("<option"))
        button = answered["form"][answered["form"].index("<button"):]
        self.assertTrue(button[:button.index(">")].endswith(" disabled"))
        self.assertNotIn(restore, answered["relevant"])
        self.assert_changed(page, answered)

        # The dictionary of SPPAS is not written.
        with open(os.path.join(self.dict, "fra.dict"), encoding="utf-8") as fd:
            self.assertEqual("petit [petit] p @ t i\npetit(2) [petit] p t i\nr&b [r&b] E R\n", fd.read())

    # -----------------------------------------------------------------------

    def test_a_pronunciation_is_removed(self):
        """The form proposes the pronunciations which are left; the token goes with its last one."""
        page = self.open("fra")
        given = {"tailorphon_token": "petit", "tailorphon_pronunciation": "p-@-t-i"}
        answered = self.change(page, "remove_pronunciation", given)
        self.assertEqual('<tr><th scope="row">petit</th><td>p-t-i</td></tr>', answered["rows"][0]["rows"])
        self.assertEqual({"tailorphon_token": "petit", "tailorphon_pronunciation": "p-t-i",
                          "event_name": "remove_pronunciation"},
                         swappPageFields(answered["form"]).submitted("event_name", "remove_pronunciation"))
        page = self.assert_changed(page, answered)

        given["tailorphon_pronunciation"] = "p-t-i"
        answered = self.change(page, "remove_pronunciation", given)
        self.assertEqual([{"token": "petit", "after": "", "rows": ""}], answered["rows"])
        self.assertNotIn("<option", answered["form"])
        self.assert_changed(page, answered)

    # -----------------------------------------------------------------------

    def test_a_pronunciation_which_is_empty_or_given_again(self):
        """The token is added without it."""
        page = self.open("fra")
        for number, written in enumerate((["p-i"], ["p-i", ""], ["p-i", "p i"], ["", "p-i", "p-i", "p-i", ""])):
            given = {"tailorphon_token": "pot{}".format(number)}
            for rank, pronunciation in enumerate(written, 1):
                given["tailorphon_pronunciations_" + str(rank)] = pronunciation
            answered = self.change(page, "add_token", given)
            self.assertEqual(1, answered["rows"][0]["rows"].count("<tr>"))
            page = self.assert_changed(page, answered)

        # An addition which is refused says only why it is.
        given = {"tailorphon_token": "petit", "tailorphon_pronunciations_1": "p-i",
                 "tailorphon_pronunciations_2": ""}
        self.assertEqual(["error"], list(self.change(page, "add_token", given)))

    # -----------------------------------------------------------------------

    def test_the_homophones_and_the_neighbors(self):
        """The page shows them, once tokens which have some were added."""
        page = self.open("fra")
        for token in ("pot", "pos"):
            given = {"tailorphon_token": token, "tailorphon_pronunciations_1": "p-o"}
            page = self.assert_changed(page, self.change(page, "add_token", given))

        shown = self.ask(page, "homophones", dict())["dialog"]
        self.assertIn("<td>pot</td>", shown)
        self.assertIn("<td>pos</td>", shown)

        shown = self.ask(page, "orthographic_neighbors", {"tailorphon_token": "pot"})["dialog"]
        self.assertIn('<th scope="row">pos</th><td>p-o</td>', shown)

        shown = self.ask(page, "pronunciation_neighbors", {"tailorphon_token": "pot"})["dialog"]
        self.assertIn("Nothing was found.", shown)

    # -----------------------------------------------------------------------

    def test_a_form_is_asked_for_again(self):
        """With one more pronunciation to write, or with the pronunciations of the token the user wrote."""
        page = self.show_form(self.open("fra"), "add_token_form")
        events = swappPageFields(page).submitted("event_name", "add_token")
        self.assertNotIn("tailorphon_pronunciations_2", events)
        events["event_name"] = "add_token_next_form"
        events["tailorphon_token"] = "pot"
        events["tailorphon_pronunciations_1"] = "p-o"
        answered = self.send(events)
        self.assertEqual({"tailorphon_token": "pot", "tailorphon_pronunciations_1": "p-o",
                          "tailorphon_pronunciations_2": "", "event_name": "add_token"},
                         swappPageFields(answered["form"]).submitted("event_name", "add_token"))

        for task in ("change_pronunciation", "remove_pronunciation"):
            events["event_name"] = task + "_next_form"
            events["tailorphon_token"] = "Petit"
            answered = self.send(events)
            self.assertEqual(["form"], list(answered))
            self.assertIn('<option value="p-@-t-i">', answered["form"])
            self.assertIn('<option value="p-t-i">', answered["form"])

            events["tailorphon_token"] = "petiit"
            answered = self.send(events)
            self.assertEqual('The dictionary does not contain "petiit".', answered["error"])
            self.assertNotIn("<option", answered["form"])

        # The form of another action does not take what was written in this one.
        events["event_name"] = "add_pronunciation_form"
        self.assertNotIn("petiit", self.send(events)["form"])

    # -----------------------------------------------------------------------

    def test_a_pronunciation_is_changed(self):
        """The rows of the token are answered, with the form, where the new pronunciation is the chosen one."""
        page = self.open("fra")
        given = {"tailorphon_token": "Petit", "tailorphon_pronunciation": "p-t-i",
                 "tailorphon_new_pronunciation": "p t i t"}
        answered = self.change(page, "change_pronunciation", given)
        self.assertEqual("petit", answered["rows"][0]["token"])
        self.assertEqual(2, answered["rows"][0]["rows"].count("<tr>"))
        self.assertIn("<td>p-t-i-t</td>", answered["rows"][0]["rows"])
        self.assertEqual({"tailorphon_token": "Petit", "tailorphon_pronunciation": "p-t-i-t",
                          "tailorphon_new_pronunciation": "p t i t",
                          "event_name": "change_pronunciation"},
                         swappPageFields(answered["form"]).submitted("event_name", "change_pronunciation"))
        self.assertNotIn("restore_form", answered["relevant"])
        page = self.assert_changed(page, answered)

        self.assertEqual({"error": '"petit" does not have the pronunciation "p-t-i".'},
                         self.change(page, "change_pronunciation", given))

    # -----------------------------------------------------------------------

    def test_the_dictionary_is_read_once(self):
        """A request reads it when it needs it, and keeps it until the response; the next one reads it again."""
        page = self.open("fra")
        first = "tailorphon_pronunciations_1"
        load = sppasDictPron.load
        for task, given, expected in (
                ("add_token", {"tailorphon_token": "pot", first: "p-O"}, 1),
                ("add_pronunciation", {"tailorphon_token": "pot", "tailorphon_pronunciation": "p-o"}, 1),
                ("change_pronunciation",
                 {"tailorphon_token": "pot", "tailorphon_pronunciation": "p-o",
                  "tailorphon_new_pronunciation": "p-o-t"}, 1),
                ("remove_pronunciation", {"tailorphon_token": "pot", "tailorphon_pronunciation": "p-O"}, 1),
                ("remove_token", {"tailorphon_token": "pot"}, 1),
                ("restore", {"tailorphon_rank": "1"}, 1),
                ("change_pronunciation_next_form",
                 {"tailorphon_token": "petit"}, 1),
                ("look_up", {"tailorphon_token": "petit"}, 1),
                ("remove_token_form", dict(), 0)):
            with mock.patch.object(sppasDictPron, "load", autospec=True, side_effect=load) as loaded:
                self.assertNotIn("error", self.change(page, task, given))
            self.assertEqual(expected, loaded.call_count, task)

    # -----------------------------------------------------------------------

    def test_a_change_which_is_refused_or_fails(self):
        """Only the cause is answered: the dictionary, the page and its form stay as they were."""
        page = self.open("fra")
        first = "tailorphon_pronunciations_1"
        for task, given, said in (
                ("add_token", {"tailorphon_token": "petit", first: "p-o"},
                 'The dictionary already contains "petit".'),
                ("add_token", dict(), MSG_ERRORS["empty_token"]),
                ("add_token", {"tailorphon_token": "pot"}, MSG_ERRORS["empty_pronunciation"]),
                ("remove_token", {"tailorphon_token": "pot"}, 'The dictionary does not contain "pot".'),
                ("remove_pronunciation", {"tailorphon_token": "pot"},
                 'The dictionary does not contain "pot".'),
                ("add_pronunciation", {"tailorphon_token": "petit", "tailorphon_pronunciation": "p-t-i"},
                 '"petit" already has the pronunciation "p-t-i".')):
            self.assertEqual({"error": said}, self.change(page, task, given))

        with mock.patch.object(swappFolderModel, "write_removal", side_effect=sppasIOError("a file")):
            self.assertEqual({"error": MSG_ERRORS["not_changed"]},
                             self.change(page, "remove_token", {"tailorphon_token": "petit"}))
        written = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))
        self.assertEqual(TestTailorphonRequests.rows_of(page), TestTailorphonRequests.rows_of(written))
        self.assertIn("fra.dict — what you see is saved", written)

        # Nothing was removed: what is sent all the same is not done. Then the rank is not in the history.
        self.assertEqual(dict(), self.change(page, "restore", {"tailorphon_rank": "1"}))
        self.change(page, "remove_token", {"tailorphon_token": "petit"})
        self.assertEqual({"error": MSG_ERRORS["not_in_history"]},
                         self.change(page, "restore", {"tailorphon_rank": "2"}))

    # -----------------------------------------------------------------------

    def test_too_many_minimal_pairs(self):
        """None is kept nor shown above the limit, which is not the same one online; how many were found is said."""
        page, folder = self.changed()
        state = folder.read_state()
        dictionary = folder.read_dictionary()
        dictionary.add_pron("vol", "v-O-l")
        dictionary.add_pron("vol", "v-o-l")
        dictionary.add_pron("bol", "b-O-l")
        dictionary.add_pron("bol", "b-o-l")
        folder.write_dictionary(dictionary, state)

        with mock.patch.object(swappConsultationModel, "get_nb_minimal_pairs", return_value=1000):
            answered = self.ask(page, "minimal_pairs", dict())
            self.assertEqual(2, answered["dialog"].count('<th scope="row">'))
            self.assertIn('<th scope="row">bol</th><td>b-O-l|b-o-l</td><td>vol</td><td>v-O-l|v-o-l</td>',
                          answered["dialog"])
        with mock.patch.object(swappConsultationModel, "get_nb_minimal_pairs", return_value=1001):
            answered = self.ask(page, "minimal_pairs", dict())
            self.assertIn("1001 minimal pairs were found.", answered["dialog"])
            self.assertNotIn("<table", answered["dialog"])
            self.assertEqual((0, 1001), (len(folder.read_result().get_rows()), folder.read_result().get_nb_rows()))
        with mock.patch.object(swapp_settings, "served_locally", False):
            shutil.copytree(self.space, swappDepositSettings().space)
            for counted, has_table in ((100, True), (101, False)):
                with mock.patch.object(swappConsultationModel, "get_nb_minimal_pairs", return_value=counted):
                    answered = self.ask(page, "minimal_pairs", dict())
                self.assertEqual(has_table, "<table" in answered["dialog"])
                self.assertEqual(has_table is False, "101 minimal pairs were found." in answered["dialog"])

    # -----------------------------------------------------------------------

    def test_the_pronunciation_neighbors_of_a_token(self):
        """They are sought only for a token the dictionary contains: no process is started for another one."""
        page = self.show_form(self.open("fra"), "pronunciation_neighbors_form")
        events = swappPageFields(page).submitted("event_name", "pronunciation_neighbors")
        for token in ("vol", ""):
            events["tailorphon_token"] = token
            with mock.patch.object(swappProcess, "start", side_effect=AssertionError):
                self.assertEqual({"error": 'The dictionary does not contain "{}".'.format(token)}, self.send(events))

        with mock.patch.object(swappFolderModel, "read_dictionary", side_effect=sppasIOError("a file")):
            self.assertEqual({"error": MSG_ERRORS["not_read"]}, self.send(events))

        # The case of the token does not matter.
        answered = self.ask(page, "pronunciation_neighbors", {"tailorphon_token": "Petit"})
        self.assertEqual(["dialog"], list(answered))

    # -----------------------------------------------------------------------

    def test_an_action_which_is_refused_or_fails(self):
        """The cause is said in the dialog of the errors, and no dialog is answered."""
        page = self.open("fra")
        for n in ("0", "", "1.5"):
            self.assertEqual({"error": MSG_ERRORS["wrong_n"]}, self.ask(page, "distribution", {"tailorphon_n": n}))
        self.assertEqual({"error": MSG_ERRORS["wrong_thresholds"]},
                         self.ask(page, "suspicious_pronunciations", {"tailorphon_threshold_" + MORE: ""}))

        # The dictionary is not syllabified: the unit is disabled, and nothing is done when it is sent all the same.
        self.assertEqual(dict(), self.ask(page, "distribution", {"tailorphon_unit": "syllables"}))

        events = swappPageFields(page).submitted("event_name", "homophones")
        shutil.rmtree(os.path.join(self.space, events["tailorphon_deposit_folder"]))
        fields = self.ended(TestTailorphonRequests.place(page, self.send(events)))
        self.assertEqual({"error": MSG_ERRORS["not_read"]}, self.send(fields))

        # No dictionary is open: no action is relevant.
        self.recipe.bake({"event_name": "homophones"}, {"Accept": "application/json"})
        self.assertEqual(dict(), json.loads(self.recipe.get_data()))

    # -----------------------------------------------------------------------

    def test_open_online(self):
        """The name of the file alone; the action to import is disabled, and opens no window."""
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.open("fra")
            self.assertEqual(3, page.count('<th scope="row">'))
            self.assertIn("fra.dict — what you see is saved", page)
            self.assertNotIn(self.dict, page)
            fields = swappPageFields(page).fields_of("tailorphon_form")
            self.assertEqual([fields["tailorphon_deposit_folder"]], os.listdir(swappDepositSettings().space))

            # The provision of files was given the same one, and transmits it too.
            self.assertEqual(fields["tailorphon_deposit_folder"], swappPageFields(page).hidden()["deposit_folder"])
            button = page[page.index('value="import" data-icon="import"'):]
            self.assertTrue(button[:button.index(">")].endswith(" disabled"))

            for task in ("import", "tailor_file"):
                answered = self.press(page, task)
                self.assertEqual(0, self.asked)
                self.assertNotIn('<dialog id="progress_dialog"', answered)
                self.assertIn('<fieldset id="tailorphon_import_panel" hidden>', answered)
                self.assertIn('<section id="tailorphon_files_panel" hidden>', answered)

    # -----------------------------------------------------------------------

    def test_another_dictionary_takes_the_place_of_the_one_which_was_open(self):
        """Its language is written with it, and nothing is left of the syllables."""
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertEqual("fra", folder.read_state().get_language())
        folder.write_syllables(syllables_of("fra",
                                            (("petit", "p-@-t-i", [[0, 1], [2, 3]]), ("petit", "p-t-i", [[0, 2]]))))

        self.open_from(self.press(page, "open"), "eng")
        self.assertEqual("eng", folder.read_state().get_language())
        self.assertEqual("s-m-O:-l", folder.read_dictionary().get("small"))
        self.assertEqual(1, len(folder.read_dictionary()))
        self.assertEqual(swappSyllables().serialize(), folder.read_syllables().serialize())

    # -----------------------------------------------------------------------

    def test_a_dictionary_the_deposit_refuses(self):
        """Its size is said to be the cause, and only online; the dictionary which was open still is."""
        page = self.open("fra")
        with mock.patch.object(swappDepositSettings, "get_file_size", return_value=10):
            with mock.patch.object(swappDepositSettings, "file_size", 10):
                page = self.open_from(self.press(page, "open"), "eng")
        self.assertIn(MSG_ERRORS["too_large_dictionary"].format("eng.dict"), TestTailorphonRequests.said(page))
        self.assertEqual(3, page.count('<th scope="row">'))
        self.assertIn("fra.dict — what you see is saved", page)

    # -----------------------------------------------------------------------

    def test_a_file_which_is_too_large_online(self):
        """Every action whose file is too large says it, and that the Desktop version has no such limit."""
        for message in (MSG_ERRORS["too_large_dictionary"], MSG_ERRORS["too_large_file"]):
            self.assertIn("too large", message)
            self.assertIn("This limit is only online: the Desktop version of SPPAS does not have it.", message)

        with mock.patch.object(swapp_settings, "served_locally", False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.open("fra")
            limit = mock.PropertyMock(return_value=10)
            with mock.patch.object(swappDepositSettings, "file_size", limit):
                for language in ("eng", "fra"):
                    refused = self.open_from(self.press(page, "open"), language)
                    self.assertIn(MSG_ERRORS["too_large_dictionary"].format(language + ".dict"),
                                  TestTailorphonRequests.said(refused))
                    self.assertEqual(3, refused.count('<th scope="row">'))

                created = self.press(page, "create")
                events = swappPageFields(created).submitted("event_name", "create_dictionary")
                events.update({"tailorphon_create_choice": "language",
                               "tailorphon_create_language": "eng",
                               "tailorphon_create_code": "gal"})
                created = self.loaded(self.show(created, events))
                self.assertIn(MSG_ERRORS["too_large_dictionary"].format("eng.dict"),
                              TestTailorphonRequests.said(created))

                self.assertIn(MSG_ERRORS["too_large_file"], TestTailorphonRequests.said(self.syllabify(page, "fra")))
                self.assertEqual({"error": MSG_ERRORS["too_large_file"]}, self.ask(page, "homophones", dict()))
                for task, given in (("add_token",
                                     {"tailorphon_token": "pot", "tailorphon_pronunciations_1": "p-o"}),
                                    ("remove_token", {"tailorphon_token": "petit"})):
                    self.assertEqual({"error": MSG_ERRORS["too_large_file"]}, self.change(page, task, given))

            # The dictionary stays as it was, and is changed as soon as the file is accepted.
            written = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))
            self.assertEqual(TestTailorphonRequests.rows_of(page), TestTailorphonRequests.rows_of(written))
            self.assertIn("rows", self.change(page, "remove_token", {"tailorphon_token": "petit"}))

    # -----------------------------------------------------------------------

    def test_a_result_which_is_too_large_online(self):
        """The file of a result which is refused for its size is said to be too large."""
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.open("fra")
            page = TestTailorphonRequests.place(page, self.ask(page, "homophones", dict()))
            events = swappPageFields(page).submitted("event_name", "save_result")
            events["tailorphon_name"] = "homophones.csv"
            limit = mock.PropertyMock(return_value=10)
            with mock.patch.object(swappDepositSettings, "file_size", limit):
                self.assertEqual({"error": MSG_ERRORS["too_large_file"]}, self.send(events))

    # -----------------------------------------------------------------------

    def test_open_a_language_without_dictionary(self):
        """It is refused in the dialog of the errors, and the page stays the same."""
        page = self.press(self.recipe.bake(dict()), "open")
        events = swappPageFields(page).submitted("event_name", "tailor")
        for language in ("xxx", "../eng", ""):
            events["tailorphon_open_language"] = language
            self.assertEqual({"error": MSG_ERRORS["no_reference"]}, self.send(events))

    # -----------------------------------------------------------------------

    def test_import(self):
        """The menu shows the form; its button opens the window, and the file is loaded at once, and never written."""
        self.chosen = self.imported
        before = sorted(os.listdir(self.root))
        page = self.press(self.recipe.bake(dict()), "import")
        self.assertEqual(0, self.asked)
        self.assertIn('<fieldset id="tailorphon_import_panel">', page)
        self.assertIn('<section id="tailorphon_files_panel" hidden>', page)
        self.assertNotIn('<dialog id="progress_dialog"', page)
        events = swappPageFields(page).submitted("event_name", "tailor_file")
        self.assertEqual("", events["tailorphon_import_language"])
        events["tailorphon_import_language"] = "fra"
        page = self.show(page, events)
        self.assertEqual(1, self.asked)
        self.assertIn("Loading mine.dict", page)

        page = self.loaded(page)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn('<tr><th scope="row">chat</th><td>S-a</td></tr>', page)
        self.assertIn(self.imported + " — what you see is saved", page)
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertEqual("fra", folder.read_state().get_language())
        with open(self.imported, encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())
        self.assertEqual(sorted(before + ["mine.dump", os.path.basename(self.space)]), sorted(os.listdir(self.root)))

        # Neither a section of files is shown, nor its title.
        self.assertIn('<section id="tailorphon_files_panel" hidden>', page)
        self.assertNotIn("Add files", main_of(page))

        # Another file takes its place, and the window closed without any file changes nothing.
        self.chosen = os.path.join(self.dict, "eng.dict")
        page = self.loaded(self.import_file(page, "eng"))
        self.assertIn('<th scope="row">small</th>', page)
        self.assertEqual("eng", folder.read_state().get_language())
        self.chosen = ""
        page = self.press(page, "import")
        self.assertEqual(2, self.asked)
        events = swappPageFields(page).submitted("event_name", "tailor_file")
        events["tailorphon_import_language"] = "fra"
        self.assertEqual(dict(), self.send(events))
        self.assertEqual(3, self.asked)
        self.assertEqual("eng", folder.read_state().get_language())

    # -----------------------------------------------------------------------

    def test_import_without_any_window(self):
        """The machine can't open the window: the section of the files is shown, and gives the file."""
        with mock.patch.object(cfg, "feature_installed", return_value=False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.press(self.recipe.bake(dict()), "import")
            self.assertIn('<section id="tailorphon_files_panel">', page)
            self.assertIn('id="files_input" type="file"', page)
            self.assertIn('<fieldset id="tailorphon_import_panel">', page)
            events = swappPageFields(page).submitted("event_name", "tailor_file")
            events["tailorphon_import_language"] = "fra"
            self.assertEqual({"error": MSG_ERRORS["one_file_expected"]}, self.send(events))
            with mock.patch.object(swappProvisionModel, "get_given_files", return_value=[self.imported]):
                page = self.show(page, events)
            self.assertIn('<th scope="row">chat</th>', self.loaded(page))
        self.assertEqual(0, self.asked)

    # -----------------------------------------------------------------------

    def test_import_what_is_not_programmed(self):
        """It is said, no window is opened, and nothing is written."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), "import")
        for source in ("", "anything"):
            events = swappPageFields(page).submitted("event_name", "tailor_file")
            self.assertEqual("dictionary", events["tailorphon_import_source"])
            events["tailorphon_import_source"] = source
            events["tailorphon_import_language"] = "fra"
            self.assertEqual({"error": MSG_ERRORS["not_performed"]}, self.send(events))
        self.assertEqual(0, self.asked)
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def write_phonemes(self) -> None:
        """Write the phonemes in the resources, with the columns of the ones of SPPAS."""
        with open(os.path.join(self.root, "resources", "phonemes.csv"), "w", encoding="utf-8") as fd:
            fd.write("X-SAMPA;IPA;Praat\na;a;a\nA;\u0251;x\nA/;a|\u0251;x\nS;\u0283;x\nZ;\u0292;x\nb;b;b\nu;u;u\n"
                     "R;\u0281;x\no~;o\u0303;x\nO~;\u0254\u0303;x\nv\\;\u028b;x\nP;\u028b;x\n|\\;\u01c0;x\n#;;x\n")

    # -----------------------------------------------------------------------

    def import_ipa(self, content: str) -> tuple:
        """Import a dictionary in IPA, and return the page which shows it, and its folder.

        :param content: (str) The content of the file

        """
        self.chosen = os.path.join(self.root, "ipa.dict")
        with open(self.chosen, "w", encoding="utf-8") as fd:
            fd.write(content)
        page = self.press(self.recipe.bake(dict()), "import")
        events = swappPageFields(page).submitted("event_name", "tailor_file")
        events["tailorphon_import_source"] = "ipa"
        events["tailorphon_import_language"] = "fra"
        page = self.loaded(self.show(page, events))
        self.assertEqual("", TestTailorphonRequests.said(page))
        with open(self.chosen, encoding="utf-8") as fd:
            self.assertEqual(content, fd.read())

        fields = swappPageFields(page).fields_of("tailorphon_form")
        return page, swappFolderModel(fields["tailorphon_deposit_folder"])

    # -----------------------------------------------------------------------

    def test_import_a_dictionary_in_ipa(self):
        """Each phoneme is written in X-SAMPA, the file stays the same, and what is seen is not saved."""
        self.write_phonemes()
        before = sorted(os.listdir(self.root))
        page, folder = self.import_ipa("bonjour [bonjour] b \u0254\u0303 \u0292 u \u0281\n"
                                       "chat [chat] \u0283 a\nchat(2) [chat] \u0283 \u0251\n# [] sil\n")
        dictionary = folder.read_dictionary()
        self.assertEqual("b-O~-Z-u-R", dictionary.get_pron("bonjour"))
        self.assertEqual("S-a|S-A", dictionary.get_pron("chat"))
        self.assertEqual("sil", dictionary.get_pron("#"))
        self.assertEqual(swappDictionaryState(self.chosen, False, "fra", "", True).serialize(),
                         folder.read_state().serialize())
        self.assertIn(self.chosen + " — what you see is not saved", page)
        self.assertEqual(sorted(before + ["ipa.dict", os.path.basename(self.space)]), sorted(os.listdir(self.root)))

        # It is saved in X-SAMPA, in another file.
        answered = self.save_as(page, self.save(page), self.root, "xsampa.dict")
        self.assertEqual(["dialog", "footer"], sorted(answered))
        with open(os.path.join(self.root, "xsampa.dict"), encoding="utf-8") as fd:
            self.assertIn("bonjour [bonjour] b O~ Z u R\n", fd.read())

    # -----------------------------------------------------------------------

    def test_the_meta_phonemes_in_ipa(self):
        """They are written with their phonemes, in any order; two variants are not one."""
        self.write_phonemes()
        page, folder = self.import_ipa("one [one] \u0283 a|\u0251 b\ntwo [two] \u0283 \u0251|a b\n"
                                       "three [three] a|\u0251\nfour [four] a\nfour(2) [four] \u0251\n"
                                       "five [five] b a\nfive(2) [five] \u0251 b\na|\u0251 [] b\n")
        dictionary = folder.read_dictionary()
        for token, expected in (("one", "S-A/-b"), ("two", "S-A/-b"), ("three", "A/"), ("four", "a|A"),
                                ("five", "b-a|A-b"), ("a|\u0251", "b")):
            self.assertEqual(expected, dictionary.get_pron(token))

    # -----------------------------------------------------------------------

    def test_the_symbols_in_ipa(self):
        """Both Unicode forms are read; what SPPAS does not provide, or a pronunciation can't hold, stays the same."""
        self.write_phonemes()
        page, folder = self.import_ipa("one [one] b \u00f5\ntwo [two] b o\u0303\nthree [three] b \u028b\n"
                                       "four [four] b \u03b8\nfive [five] b \u01c0 a\n")
        dictionary = folder.read_dictionary()
        for token, expected in (("one", "b-o~"), ("two", "b-o~"), ("three", "b-v\\"), ("four", "b-\u03b8"),
                                ("five", "b-\u01c0-a")):
            self.assertEqual(expected, dictionary.get_pron(token))

    # -----------------------------------------------------------------------

    def test_import_a_dictionary_in_ipa_which_is_refused(self):
        """Without the phonemes, no window is opened; what can't be read is said, and nothing is written."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), "import")
        self.assertIn('<option value="ipa" disabled>', page)
        events = swappPageFields(page).submitted("event_name", "tailor_file")
        events["tailorphon_import_source"] = "ipa"
        events["tailorphon_import_language"] = "fra"
        self.assertEqual({"error": MSG_ERRORS["no_phonemes"]}, self.send(events))
        self.assertEqual(0, self.asked)

        self.write_phonemes()
        with open(self.imported, "wb") as fd:
            fd.write(b"\xff\xfe\xfa")
        page = self.press(self.recipe.bake(dict()), "import")
        self.assertNotIn('<option value="ipa" disabled>', page)
        page = self.loaded(self.show(page, events))
        self.assertIn("mine.dict", TestTailorphonRequests.said(page))
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_import_for_a_new_language(self):
        """Its code is written with the dictionary, and stays when it is changed."""
        self.chosen = self.imported
        page = self.loaded(self.import_new(self.recipe.bake(dict()), "gal"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn('<th scope="row">chat</th>', page)
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertEqual(swappDictionaryState(self.imported, True, "", "gal", True).serialize(),
                         folder.read_state().serialize())

        # The code can have uppercase letters, digits and underscores, and 8 characters.
        page = self.loaded(self.import_new(page, "Gal_2026"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(swappDictionaryState(self.imported, True, "", "Gal_2026", True).serialize(),
                         folder.read_state().serialize())
        page = self.loaded(self.import_new(page, "gal"))

        self.ask(page, "add_token",
                 {"tailorphon_token": "vil", "tailorphon_pronunciations_1": "v i l"})
        self.assertEqual(swappDictionaryState(self.imported, False, "", "gal", True).serialize(),
                         folder.read_state().serialize())

        # Nothing is left of it in the form, the next time it is asked for.
        fields = swappPageFields(self.press(page, "import")).submitted("event_name", "tailor_file")
        self.assertEqual(("sppas", ""),
                         (fields["tailorphon_import_choice"], fields["tailorphon_import_language"]))
        self.assertNotIn("tailorphon_import_code", fields)

    # -----------------------------------------------------------------------

    def test_import_without_a_language(self):
        """It is refused, and nothing is written."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), "import")
        for language in ("", "xxx"):
            events = swappPageFields(page).submitted("event_name", "tailor_file")
            events["tailorphon_import_language"] = language
            self.assertEqual({"error": MSG_ERRORS["no_language"]}, self.send(events))
        self.assertEqual(0, self.asked)
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_import_for_a_new_language_which_is_refused(self):
        """A code is required; it is well written, and is not the one of a language of SPPAS."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), "import")
        for code, expected in (("", MSG_ERRORS["no_code"]),
                               ("  ", MSG_ERRORS["no_code"]),
                               ("../gal", MSG_ERRORS["wrong_code"]),
                               ("gal-bzh", MSG_ERRORS["wrong_code"]),
                               ("gal bzh", MSG_ERRORS["wrong_code"]),
                               ("gàl", MSG_ERRORS["wrong_code"]),
                               ("gal.", MSG_ERRORS["wrong_code"]), ("gal\u0663", MSG_ERRORS["wrong_code"]),
                               ("gal_20261", MSG_ERRORS["wrong_code"]),
                               ("fra", MSG_ERRORS["language_exists"].format("fra")),
                               (" FRA ", MSG_ERRORS["language_exists"].format("fra"))):
            events = swappPageFields(page).submitted("event_name", "tailor_file")
            TestTailorphonRequests.give_new_language(events, code)
            self.assertEqual({"error": expected}, self.send(events))
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_the_question_carries_a_new_language(self):
        """The dictionary which replaces the one which is not saved is written for it."""
        self.chosen = self.imported
        page, folder = self.changed()
        asked = self.import_new(page, "gal")
        self.assertIn(MSG_QUESTIONS["replace"], asked)
        self.assertEqual("fra", folder.read_state().get_language())
        page = self.loaded(self.reply(asked, "yes"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(swappDictionaryState(self.imported, True, "", "gal", True).serialize(),
                         folder.read_state().serialize())

    # -----------------------------------------------------------------------

    def create_new(self, page: str, code: str) -> str:
        """Create an empty dictionary, and return the page as it is then.

        :param page: (str) The page the menu is in
        :param code: (str) The code of its language

        """
        page = self.press(page, "create")
        events = swappPageFields(page).submitted("event_name", "create_dictionary")
        self.assertEqual(("empty", ""),
                         (events["tailorphon_create_choice"], events["tailorphon_create_code"]))
        events["tailorphon_create_code"] = code

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def test_create_an_empty_dictionary(self):
        """Its progress, then its table without any row; it is not saved, and it has the code of its language."""
        asked = self.create_new(self.recipe.bake(dict()), " gal ")
        self.assertIn('<dialog id="progress_dialog"', asked)
        self.assertIn("Loading gal", asked)

        page = self.loaded(asked)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn('<fieldset id="tailorphon_create_panel" hidden>', page)
        self.assertNotIn("Tailorphon shows a pronunciation dictionary", page)
        self.assertEqual(1, page.count("<table"))
        self.assertNotIn('<th scope="row">', page)
        filename = os.path.join(self.dict, "gal.dict")
        self.assertIn(filename + " — what you see is not saved", page)
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertEqual(swappDictionaryState(filename, False, "", "gal", False).serialize(),
                         folder.read_state().serialize())
        self.assertFalse(os.path.exists(filename))

        # Nothing is left of it in the form, the next time it is asked for: create_new() verifies it.
        # It is not saved: it is replaced only once the user has answered yes.
        asked = self.create_new(page, "bzh")
        self.assertIn(MSG_QUESTIONS["replace"], asked)
        self.reply(asked, "no")
        self.assertEqual("gal", folder.read_state().get_language())
        page = self.loaded(self.reply(asked, "yes"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(swappDictionaryState(os.path.join(self.dict, "bzh.dict"), False, "", "bzh",
                                              False).serialize(), folder.read_state().serialize())

    # -----------------------------------------------------------------------

    def test_create_with_the_fillers_only(self):
        """They are the ones of the resources of SPPAS, with their pronunciations, and their file is only read."""
        page = self.press(self.recipe.bake(dict()), "create")
        events = swappPageFields(page).submitted("event_name", "create_dictionary")
        events["tailorphon_create_code"] = "gal"
        events["tailorphon_create_choice"] = "fillers"
        with open(self.fillers, encoding="utf-8") as fd:
            before = fd.read()
        asked = self.show(page, events)
        self.assertIn("Loading fillers.dict", asked)
        page = self.loaded(asked)
        self.assertEqual("", TestTailorphonRequests.said(page))
        rows = page.split("<tbody>")[1].split("</tbody>")[0].split()
        expected = (("#", "sil"), ("*", "noise"), ("+", "sp"), ("@", "laugh"), ("dummy", "dummy"), ("fp", "fp"))
        self.assertEqual("".join('<tr><th scope="row">{}</th><td>{}</td></tr>'.format(*row) for row in expected),
                         " ".join(rows).replace("</tr> <tr>", "</tr><tr>"))
        self.assertIn(os.path.join(self.dict, "gal.dict") + " — what you see is not saved", page)
        with open(self.fillers, encoding="utf-8") as fd:
            self.assertEqual(before, fd.read())

    # -----------------------------------------------------------------------

    def create_from(self, page: str, code: str, language: str) -> str:
        """Create a dictionary from the one of a language, and return the page as it is then.

        :param page: (str) The page the menu is in
        :param code: (str) The code of its language
        :param language: (str) The language it is created from

        """
        page = self.press(page, "create")
        events = swappPageFields(page).submitted("event_name", "create_dictionary")
        self.assertIn("tailorphon_create_language", events)
        events["tailorphon_create_code"] = code
        events["tailorphon_create_choice"] = "language"
        events["tailorphon_create_language"] = language

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def test_create_from_the_dictionary_of_a_language(self):
        """It has all the entries of the reference dictionary, which never changes; it is the one of its language."""
        reference = os.path.join(self.dict, "fra.dict")
        with open(reference, encoding="utf-8") as fd:
            before = fd.read()
        asked = self.create_from(self.recipe.bake(dict()), "gal", "fra")
        self.assertIn("Loading fra.dict", asked)
        page = self.loaded(asked)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn(os.path.join(self.dict, "gal.dict") + " — what you see is not saved", page)
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertEqual(swappDictionaryState(os.path.join(self.dict, "gal.dict"), False, "", "gal",
                                              False).serialize(), folder.read_state().serialize())
        created = folder.read_dictionary()
        self.assertEqual({"petit": "p-@-t-i|p-t-i", "r&b": "E-R"},
                         {token: created.get_pron(token) for token in created})

        # It is tailored, then saved in its own file.
        self.ask(page, "add_token",
                 {"tailorphon_token": "chat", "tailorphon_pronunciations_1": "S a"})
        self.assertIn("what you see is saved", self.ask(page, "save", dict())["footer"])
        with open(os.path.join(self.dict, "gal.dict"), encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n" + before, fd.read())
        with open(reference, encoding="utf-8") as fd:
            self.assertEqual(before, fd.read())

    # -----------------------------------------------------------------------

    def test_create_from_a_language_in_place_of_the_open_dictionary(self):
        """The question carries the language and the code; the answer creates the dictionary."""
        page = self.loaded(self.create_new(self.recipe.bake(dict()), "bzh"))
        asked = self.create_from(page, "gal", "eng")
        self.assertIn(MSG_QUESTIONS["replace"], asked)
        page = self.loaded(self.reply(asked, "yes"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertEqual("gal", folder.read_state().get_language())
        self.assertEqual(["small"], list(folder.read_dictionary()))

    # -----------------------------------------------------------------------

    def test_create_from_a_language_which_is_refused(self):
        """SPPAS has to provide its dictionary; the code is still the one of a new language."""
        page = self.recipe.bake(dict())
        for code, language, expected in (("gal", "", MSG_ERRORS["no_reference"]),
                                         ("gal", "../fra", MSG_ERRORS["no_reference"]),
                                         ("fra", "fra", MSG_ERRORS["language_exists"].format("fra")),
                                         ("", "fra", MSG_ERRORS["no_code"])):
            self.assertEqual(expected, html.unescape(TestTailorphonRequests.said(
                self.create_from(page, code, language))))
        self.assertFalse(os.path.exists(self.space) and len(os.listdir(self.space)) > 0)

    # -----------------------------------------------------------------------

    def test_create_from_a_dictionary_which_can_not_be_read(self):
        """It is said which one, and the form stays, with the choice, the language and the code."""
        with open(os.path.join(self.dict, "fra.dict"), "wb") as fd:
            fd.write(b"\xff\xfe\x00\xe9")
        fields = self.ended(self.create_from(self.recipe.bake(dict()), "gal", "fra"))
        fields.update({"tailorphon_create_code": "gal", "tailorphon_create_choice": "language",
                       "tailorphon_create_language": "fra"})
        page = self.recipe.bake(fields)
        self.assertIn("The dictionary fra.dict could not be loaded.", TestTailorphonRequests.said(page))
        self.assertIn('<fieldset id="tailorphon_create_panel">', page)
        given = swappPageFields(page).fields_of("tailorphon_form")
        self.assertEqual(("gal", "language", "fra"),
                         (given["tailorphon_create_code"], given["tailorphon_create_choice"],
                          given["tailorphon_create_language"]))

    # -----------------------------------------------------------------------

    def test_the_fillers_are_missing(self):
        """The choice is disabled, in the page and in the form alone, and it is refused."""
        os.remove(self.fillers)
        page = self.recipe.bake({"event_bake": "create"})
        disabled = '<option value="fillers" disabled>'
        self.assertIn(disabled, page)
        self.assertIn(disabled, self.send({"event_name": "create"})["form"])
        events = swappPageFields(page).submitted("event_name", "create_dictionary")
        events["tailorphon_create_code"] = "gal"
        events["tailorphon_create_choice"] = "fillers"
        self.assertEqual({"error": MSG_ERRORS["not_performed"]}, self.send(events))

    # -----------------------------------------------------------------------

    def test_the_created_dictionary_is_tailored_and_saved(self):
        """A token is added to it, then it is saved among the dictionaries of SPPAS, which then provides it."""
        page = self.loaded(self.create_new(self.recipe.bake(dict()), "gal"))
        answered = self.ask(page, "add_token",
                            {"tailorphon_token": "chat", "tailorphon_pronunciations_1": "S a"})
        self.assertEqual([{"token": "chat", "after": "",
                           "rows": '<tr><th scope="row">chat</th><td>S-a</td></tr>'}], answered["rows"])

        answered = self.ask(page, "save", dict())
        self.assertIn("what you see is saved", answered["footer"])
        with open(os.path.join(self.dict, "gal.dict"), encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())
        self.assertEqual(["eng", "fra", "gal"], sorted(swappLoadingModel.get_langlist()))

    # -----------------------------------------------------------------------

    def test_the_created_dictionary_takes_the_place_of_the_open_one(self):
        """The syllables, the history and the last result of the former one go with it."""
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        folder.write_syllables(syllables_of("fra", (("petit", "p-t-i", [[0, 2]]),)))
        folder.write_result(swappResult("homophones", dict(), list()))
        folder.write_removal(folder.read_dictionary(), swappHistory.parse([["vil", ["v-i-l"]]]))

        page = self.loaded(self.reply(self.create_new(page, "gal"), "yes"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertEqual(0, len(folder.read_dictionary()))
        self.assertEqual(swappSyllables().serialize(), folder.read_syllables().serialize())
        self.assertEqual(0, len(folder.read_history()))
        self.assertEqual(swappResult().serialize(), folder.read_result().serialize())

    # -----------------------------------------------------------------------

    def test_an_empty_dictionary_is_searched(self):
        """No action fails on it, and none finds anything."""
        page = self.loaded(self.create_new(self.recipe.bake(dict()), "gal"))
        for task, given in (("look_up", {"tailorphon_token": "chat"}), ("distribution", dict()),
                            ("homophones", dict()), ("minimal_pairs", dict()),
                            ("orthographic_neighbors", {"tailorphon_token": "chat"}), ("suspicious_pronunciations",
                                                                                               dict())):
            answered = self.ask(page, task, given)
            self.assertEqual(["dialog"], list(answered), task)
            self.assertNotIn('<th scope="row">', answered["dialog"])
        answered = self.ask(page, "syllabify", {"tailorphon_rules_language": "fra"})
        self.assertEqual(["record", "table"], sorted(answered))

    # -----------------------------------------------------------------------

    def test_create_online(self):
        """The dictionary is created as it is locally, and the page gives the name of its file without its path."""
        with mock.patch.object(swapp_settings, "served_locally", False):
            page = self.loaded(self.create_new(self.recipe.bake(dict()), "gal"))
            self.assertEqual("", TestTailorphonRequests.said(page))
            self.assertIn("gal.dict — what you see is not saved", page)
            self.assertNotIn(self.dict, page)

    # -----------------------------------------------------------------------

    def test_create_when_sppas_provides_no_dictionary(self):
        """An empty dictionary requires none."""
        for name in os.listdir(self.dict):
            os.remove(os.path.join(self.dict, name))
        page = self.loaded(self.create_new(self.recipe.bake(dict()), "gal"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn(os.path.join(self.dict, "gal.dict") + " — what you see is not saved", page)

    # -----------------------------------------------------------------------

    def test_create_for_a_language_which_is_refused(self):
        """As for an import, a code is required; it is well written, and is not the one of a language of SPPAS."""
        page = self.press(self.recipe.bake(dict()), "create")
        for code, expected in (("", MSG_ERRORS["no_code"]),
                               ("../gal", MSG_ERRORS["wrong_code"]),
                               ("gal_20261", MSG_ERRORS["wrong_code"]),
                               (" FRA ", MSG_ERRORS["language_exists"].format("fra"))):
            events = swappPageFields(page).submitted("event_name", "create_dictionary")
            events["tailorphon_create_code"] = code
            self.assertEqual({"error": expected}, self.send(events))
        self.assertFalse(os.path.exists(self.space) and len(os.listdir(self.space)) > 0)

        # What a dictionary can't be created from is refused too.
        events["tailorphon_create_code"] = "gal"
        events["tailorphon_create_choice"] = "anything"
        self.assertEqual({"error": MSG_ERRORS["not_performed"]}, self.send(events))

    # -----------------------------------------------------------------------

    def test_a_dictionary_which_could_not_be_created(self):
        """It is said, and the form stays, with what the user gave."""
        asked = self.press(self.recipe.bake(dict()), "create")
        events = swappPageFields(asked).submitted("event_name", "create_dictionary")
        events["tailorphon_create_code"] = "gal"
        with mock.patch.object(swappFolderModel, "write_dictionary", side_effect=sppasIOError("a file")):
            fields = self.ended(self.show(asked, events))
        fields["tailorphon_create_code"] = "gal"
        page = self.recipe.bake(fields)
        self.assertIn("The dictionary gal could not be loaded.", TestTailorphonRequests.said(page))
        self.assertIn('<fieldset id="tailorphon_create_panel">', page)
        self.assertEqual("gal", swappPageFields(page).fields_of("tailorphon_form")["tailorphon_create_code"])
        self.assertNotIn("<table", page)

    # -----------------------------------------------------------------------

    def test_import_a_file_which_is_not_a_dictionary(self):
        """The failure is said, and the dictionary which was open still is."""
        with open(self.imported, "wb") as fd:
            fd.write(bytes(range(128, 256)))
        self.chosen = self.imported
        page = self.import_file(self.recipe.bake(dict()), "fra")
        fields = self.ended(page)
        fields["tailorphon_import_language"] = "fra"
        page = self.recipe.bake(fields)
        self.assertIn("The dictionary mine.dict could not be loaded.", TestTailorphonRequests.said(page))

        # The form stays, with the language which was given.
        self.assertIn('<fieldset id="tailorphon_import_panel">', page)
        self.assertEqual("fra", swappPageFields(page).fields_of("tailorphon_form")["tailorphon_import_language"])
        self.assertIn("Tailorphon shows a pronunciation dictionary", page)
        self.assertNotIn("<table", page)
        self.assertIn('data-icon="save" disabled>', page)
        export = page.split('data-icon="export"')[1]
        self.assertTrue(export[:export.index(">")].endswith(" disabled"))

        page = self.loaded(self.import_file(self.open("fra"), "fra"))
        self.assertIn("The dictionary mine.dict could not be loaded.", TestTailorphonRequests.said(page))
        self.assertEqual(3, page.count('<th scope="row">'))
        self.assertIn("fra.dict — what you see is saved", page)

    # -----------------------------------------------------------------------

    def test_the_question_when_the_dictionary_is_not_saved(self):
        """Nothing is replaced until the user answers yes, whether another one is opened or imported."""
        self.chosen = self.imported
        for task, field, expected in (("tailor", "tailorphon_open_language", "small"),
                                      ("tailor_file", "tailorphon_import_language", "chat")):
            page, folder = self.changed()
            self.assertIn("fra.dict — what you see is not saved", page)
            self.assertNotIn('<dialog id="tailorphon_confirmation_dialog"', page)
            if task == "tailor":
                page = self.press(page, "open")
            else:
                page = self.press(page, "import")
            events = swappPageFields(page).submitted("event_name", task)
            events[field] = "eng"
            asked = self.show(page, events)
            self.assertIn('<dialog id="tailorphon_confirmation_dialog"', asked)
            self.assertIn(MSG_QUESTIONS["replace"], asked)
            self.assertNotIn('<dialog id="progress_dialog"', asked)
            self.assertEqual(4, asked.count('<th scope="row">'))

            # The answer is no: nothing is replaced, and nothing is asked again.
            page = self.reply(asked, "no")
            self.assertNotIn(MSG_QUESTIONS["replace"], page)
            self.assertNotIn('<dialog id="progress_dialog"', page)
            self.assertIn("fra.dict — what you see is not saved", page)
            self.assertEqual(3, len(folder.read_dictionary()))

            # The dialog is closed without an answer: another action is done, and not the one which asked.
            page = self.press(asked, "create")
            self.assertIn('<fieldset id="tailorphon_create_panel">', page)
            self.assertEqual(4, page.count('<th scope="row">'))

            # The answer is yes: the task is done, with the language it carried.
            page = self.loaded(self.reply(asked, "yes"))
            self.assertEqual("", TestTailorphonRequests.said(page))
            self.assertIn('<th scope="row">{}</th>'.format(expected), page)
            self.assertEqual("eng", folder.read_state().get_language())
            self.assertIn("what you see is saved", page)

    # -----------------------------------------------------------------------

    def test_nothing_else_is_done_while_a_dictionary_is_loading(self):
        """Its progress is shown again, and what would ask an action is not answered."""
        goes_on = threading.Event()

        def read_it(filename):
            goes_on.wait(10)
            return sppasDictPron(filename)

        with mock.patch("sppas.ui.swapp.app_tailorphon.models.loading_model.sppasDictPron", read_it):
            self.chosen = self.imported
            page = self.import_file(self.recipe.bake(dict()), "fra")
            process = swappPageFields(page).fields_of("tailorphon_form")[PROCESS_FIELD]
            while len(swappProcess(process).read()[1]) == 0:
                time.sleep(0.01)
            for task in ("", "import", "tailor_file", "open"):
                events = swappPageFields(page).fields_of("tailorphon_form")
                events["event_bake"] = task
                shown = self.recipe.bake(events)
                self.assertEqual(process, swappPageFields(shown).fields_of("tailorphon_form")[PROCESS_FIELD])
                self.assertIn("Loading mine.dict", shown)
                self.assertNotIn("<table", shown)
            for task in ("tailor_file", "open"):
                events = swappPageFields(page).fields_of("tailorphon_form")
                events["event_name"] = task
                self.assertEqual(["progress", "record"], sorted(self.send(events)))
            self.assertEqual(1, self.asked)
            goes_on.set()
            self.assertIn('<th scope="row">chat</th>', self.loaded(page))

    # -----------------------------------------------------------------------

    def test_the_folder_of_the_session_is_gone(self):
        """It is said, and the page is the one at first."""
        page = self.open("fra")
        shutil.rmtree(self.space)
        page = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))
        self.assertIn(MSG_ERRORS["not_read"], TestTailorphonRequests.said(page))
        self.assertIn("Tailorphon shows a pronunciation dictionary", page)
        self.assertNotIn("tailorphon_dictionary", swappPageFields(page).fields_of("tailorphon_form"))

        # It is said once, and another dictionary can be opened.
        page = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(3, self.open("fra").count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def test_another_dictionary_when_the_folder_of_the_session_is_gone(self):
        """There is nothing left to replace: the dictionary is opened or imported, and no question is asked."""
        self.chosen = self.imported
        for task, form, field, expected in (("tailor", "open", "tailorphon_open_language", "small"),
                                            ("tailor_file", "import", "tailorphon_import_language",
                                             "chat")):
            page, folder = self.changed()
            page = self.press(page, form)
            shutil.rmtree(self.space)
            events = swappPageFields(page).submitted("event_name", task)
            events[field] = "eng"
            page = self.show(page, events)
            self.assertNotIn(MSG_QUESTIONS["replace"], page)
            page = self.loaded(page)
            self.assertEqual("", TestTailorphonRequests.said(page))
            self.assertIn('<th scope="row">{}</th>'.format(expected), page)
            self.assertEqual(1, page.count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def test_another_dictionary_when_the_open_one_cannot_be_read(self):
        """It is said, and nothing is replaced, since its changes may not be saved."""
        self.chosen = self.imported
        for task, form, field in (("tailor", "open", "tailorphon_open_language"),
                                  ("tailor_file", "import", "tailorphon_import_language")):
            page, folder = self.changed()
            events = swappPageFields(self.press(page, form)).submitted("event_name", task)
            events[field] = "eng"
            with mock.patch.object(swappFolderModel, "read_state", side_effect=sppasIOError("a file")):
                self.assertEqual({"error": MSG_ERRORS["not_read"]}, self.send(events))
            self.assertEqual(0, self.asked)
            self.assertEqual(3, len(folder.read_dictionary()))

            # The next page must not find this session.
            shutil.rmtree(self.space)

    # -----------------------------------------------------------------------

    def save(self, page: str) -> dict:
        """Press the button to save the dictionary, and return what the page receives."""
        return self.send(swappPageFields(page).submitted("event_name", "save"))

    # -----------------------------------------------------------------------

    def save_as(self, page: str, asked: dict, path: str, name: str) -> dict:
        """Press the button of the form which asks for the file of an imported dictionary, as the page sends it.

        :param page: (str) The page which shows the dictionary
        :param asked: (dict) What the page received when the user asked to save the dictionary
        :param path: (str) What the user writes as path
        :param name: (str) What the user writes as name

        """
        self.assertEqual(["form"], list(asked))
        events = swappPageFields(page).fields_of("tailorphon_form")
        events.update(swappPageFields(asked["form"]).submitted("event_name", "save_as"))
        events["tailorphon_dictionary_path"] = path
        events["tailorphon_dictionary_name"] = name

        return self.send(events)

    # -----------------------------------------------------------------------

    def answer(self, page: str, answered: dict, answer: str) -> dict:
        """Answer the question a page received, as TailorphonManager does, and return what the page receives.

        :param page: (str) The page the dialog of the question is put in
        :param answered: (dict) What the page received, among it the dialog
        :param answer: (str) Yes or no

        """
        events = swappPageFields(page + answered["dialog"]).submitted("tailorphon_answer", answer)
        events["event_name"] = events["tailorphon_asking_task"]

        return self.send(events)

    # -----------------------------------------------------------------------

    def reply(self, page: str, answer: str) -> str:
        """Answer the question a page shows, as TailorphonManager does, and return the page as it is then.

        :param page: (str) The page which holds the dialog of the question
        :param answer: (str) Yes or no

        """
        events = swappPageFields(page).submitted("tailorphon_answer", answer)
        events["event_name"] = events["tailorphon_asking_task"]

        return self.show(TestTailorphonRequests.without(page, "tailorphon_confirmation_dialog"), events)

    # -----------------------------------------------------------------------

    def save_result(self, page: str, path: str, name: str) -> dict:
        """Press the button of the dialog of a result which saves it, and return what the server answers.

        :param page: (str) The page which holds the dialog
        :param path: (str) What the user writes as path, nothing when there is no field for it
        :param name: (str) What the user writes as name

        """
        events = swappPageFields(page).submitted("event_name", "save_result")
        self.assertEqual(len(path) > 0, "tailorphon_path" in events)
        if len(path) > 0:
            events["tailorphon_path"] = path
        events["tailorphon_name"] = name
        answered = self.send(events)
        if ("progress" in answered) is False:
            return answered

        self.assertEqual(["progress", "record"], sorted(answered))
        fields = dict(events)
        fields.update(self.ended(TestTailorphonRequests.place(page, answered)))
        fields["tailorphon_name"] = name
        if len(path) > 0:
            fields["tailorphon_path"] = path

        return self.send(fields)

    # -----------------------------------------------------------------------

    def test_the_saved_result_is_read_once(self):
        """Its file is read by the request which saves it, and a single time."""
        page = self.open("fra")
        shown = TestTailorphonRequests.place(page, self.ask(page, "homophones", dict()))
        read_result = swappFolderModel.read_result
        with mock.patch.object(swappFolderModel, "read_result", autospec=True, side_effect=read_result) as reading:
            answered = self.save_result(shown, self.root, "once.csv")
        self.assertEqual(["dialog"], list(answered))
        self.assertEqual(1, reading.call_count)

    # -----------------------------------------------------------------------

    def test_save_a_result(self):
        """It is written with what the dialog shows, in the file the user gives; nothing is searched again."""
        page = self.open("fra")
        for task, given, expected in (
                ("look_up", {"tailorphon_token": "petit"},
                 "Token;Pronunciation\npetit;p-@-t-i\npetit;p-t-i\n"),
                ("distribution", {"tailorphon_n": "4"}, "N-gram;Occurrences\np-@-t-i;1\n"),
                ("homophones", dict(), "Pronunciation;Token\n"),
                ("minimal_pairs", dict(), PAIRS_CSV.split("\n")[0] + "\n"),
                ("suspicious_pronunciations", {"tailorphon_threshold_fewer": "0.7"},
                 "Token;Pronunciation;Why\n"
                 "petit;p-t-i;3 phonemes for 5 characters: fewer than 0.7 times as many\n"
                 "r&b;E-R;2 phonemes for 3 characters: fewer than 0.7 times as many\n")):
            shown = TestTailorphonRequests.place(page, self.ask(page, task, given))
            with mock.patch.object(swappSearchModel, "perform", side_effect=AssertionError):
                answered = self.save_result(shown, self.root, task + ".csv")
            self.assertEqual(["dialog"], list(answered))
            self.assertIn(os.path.join(self.root, task + ".csv"), answered["dialog"])
            with open(os.path.join(self.root, task + ".csv"), "r", encoding="utf-8") as fd:
                self.assertEqual(expected, fd.read())

            # The file which stands there is not replaced.
            self.assertEqual({"error": MSG_ERRORS["file_exists"].format(task + ".csv")},
                             self.save_result(shown, self.root, task + ".csv"))

        # Another action found something since then: it is not saved in place of this one.
        self.ask(page, "homophones", dict())
        self.assertEqual({"error": MSG_ERRORS["result_not_saved"]},
                         self.save_result(shown, self.root, "other.csv"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "other.csv")))

    # -----------------------------------------------------------------------

    def test_open_without_any_language(self):
        """SPPAS provides no dictionary: the action to open one is disabled, it is said why, and no form is shown."""
        why = '<p id="{}"> {} </p>'.format("tailorphon_open_state", MSG_NO_DICTIONARY)
        with mock.patch.object(swappLoadingModel, "get_langlist", return_value=list()):
            page = self.recipe.bake(dict())
            button = page.split('value="open"')[1].split(">")[0]
            self.assertIn(' disabled aria-describedby="tailorphon_open_state"', button)
            self.assertIn("</form> " + why, " ".join(page.split()))
            self.assertEqual(dict(), self.send({"event_name": "open"}))
            page = self.recipe.bake({"event_bake": "open"})
            self.assertTrue(" hidden" in page.split('id="tailorphon_open_panel"')[1].split(">")[0])

            # What requires a dictionary of SPPAS is disabled in the form to create one, in the page and alone.
            page = self.recipe.bake({"event_bake": "create"})
            for shown in (page, self.send({"event_name": "create"})["form"]):
                options = shown.split('<select id="tailorphon_create_choice"')[1].split("</select>")[0]
                self.assertEqual(2, options.count(" disabled>"))

        page = self.recipe.bake(dict())
        self.assertNotIn(" disabled", page.split('value="open"')[1].split(">")[0])
        self.assertNotIn("tailorphon_open_state", page)

    # -----------------------------------------------------------------------

    def test_a_result_which_cannot_be_saved(self):
        """Without a name, with the name of something else than a file, or in a folder which is not there."""
        page = self.open("fra")
        shown = TestTailorphonRequests.place(page, self.ask(page, "homophones", dict()))
        for name in ("", " ", ".", "..", "a/b.csv", "../b.csv"):
            self.assertEqual({"error": MSG_ERRORS["wrong_file_name"]}, self.save_result(shown, self.root, name))
        nowhere = os.path.join(self.root, "nowhere")
        self.assertEqual({"error": MSG_ERRORS["no_path"]}, self.save_result(shown, nowhere, "a.csv"))
        events = swappPageFields(shown).submitted("event_name", "save_result")
        events["tailorphon_name"] = "a.csv"
        self.assertEqual({"error": MSG_ERRORS["no_path"]}, self.send(events))
        with mock.patch.object(swappCSVModel, "write", side_effect=OSError):
            self.assertEqual({"error": MSG_ERRORS["result_not_saved"]},
                             self.save_result(shown, self.root, "a.csv"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "a.csv")))

    # -----------------------------------------------------------------------

    def give_minimal_pairs(self) -> str:
        """Open a dictionary, give it the entries of the mockup, and return the page."""
        page, folder = self.changed()
        state = folder.read_state()
        dictionary = sppasDictPron()
        for token, pronunciation in TestTailorphonConsultation.ENTRIES:
            dictionary.add_pron(token, pronunciation)
        folder.write_dictionary(dictionary, state)

        return page

    # -----------------------------------------------------------------------

    def test_save_minimal_pairs_which_were_counted(self):
        """They are found again in a process, whose progress is shown; the file has them all."""
        page = self.give_minimal_pairs()
        with mock.patch.object(swappConsultationModel, "get_nb_minimal_pairs", return_value=1001):
            shown = TestTailorphonRequests.place(page, self.ask(page, "minimal_pairs", dict()))
            events = swappPageFields(shown).submitted("event_name", "save_result")
            events.update({"tailorphon_path": self.root, "tailorphon_name": "first.csv"})
            answered = self.send(events)
            self.assertIn('aria-label="Save the result"', answered["progress"])
            self.ended(TestTailorphonRequests.place(shown, answered))

            # The dialog stays open: they can be saved again, under another name.
            for name in ("second.csv", "third.csv"):
                answered = self.save_result(shown, self.root, name)
                self.assertEqual(["dialog"], list(answered))
                self.assertIn(os.path.join(self.root, name), answered["dialog"])
            for name in ("first.csv", "second.csv", "third.csv"):
                with open(os.path.join(self.root, name), "r", encoding="utf-8") as fd:
                    self.assertEqual(PAIRS_CSV, fd.read())

            self.assertEqual({"error": MSG_ERRORS["file_exists"].format("third.csv")},
                             self.save_result(shown, self.root, "third.csv"))
            with mock.patch.object(swappCSVModel, "write", side_effect=OSError):
                self.assertEqual({"error": MSG_ERRORS["result_not_saved"]},
                                 self.save_result(shown, self.root, "fourth.csv"))

    # -----------------------------------------------------------------------

    def ask_for_page(self, page: str, answered: dict) -> str:
        """Ask for the whole page the server says to, as TailorphonManager does, and return it, signed by WhakerPy.

        :param page: (str) The page the action is in
        :param answered: (dict) What the server answered, among it what is sent to ask for the page

        """
        self.assertEqual(["page"], list(answered))
        events = swappPageFields(page).fields_of("tailorphon_form")
        events.pop("event_name", None)
        events.update(answered["page"])
        baked = self.recipe.bake(events)
        self.assertEqual(200, self.recipe.status.code)

        policy = HTTPDPolicy()
        policy.configure({"signedurl": WebSiteData(SWAPP_JSON).signed_url})
        return policy.finalize_html(baked.encode("utf-8")).decode("utf-8")

    # -----------------------------------------------------------------------

    def download(self, page: str) -> bytes:
        """Follow the link of the dialog of the information, and return what the server of swapp answers.

        :param page: (str) The page which holds the dialog

        """
        said = TestTailorphonRequests.said(page, "info_dialog")
        address = html.unescape(said.split('href="')[1].split('"')[0])
        path, _, query = address.partition("?")
        started = list()
        content = swappDepositMiddleware(None, SWAPP_JSON)({"PATH_INFO": path, "QUERY_STRING": query},
                                                           lambda status, headers: started.append(status))
        self.assertEqual(["200 OK"], started)

        return b"".join(content)

    # -----------------------------------------------------------------------

    def test_save_a_result_online(self):
        """It is a download, under its name; the minimal pairs whose file would be too large are not saved."""
        page = self.give_minimal_pairs()
        with mock.patch.object(swapp_settings, "served_locally", False):
            shutil.copytree(self.space, swappDepositSettings().space)
            self.recipe = swappTailorphonResponseRecipe()
            shown = TestTailorphonRequests.place(page, self.ask(page, "minimal_pairs", dict()))
            saved = [self.ask_for_page(shown, self.save_result(shown, "", "kept.csv"))]
            with mock.patch.object(swappConsultationModel, "get_nb_minimal_pairs", return_value=101):
                shown = TestTailorphonRequests.place(page, self.ask(page, "minimal_pairs", dict()))
                saved.append(self.ask_for_page(shown, self.save_result(shown, "", "counted.csv")))
                for one, name, table in zip(saved, ("kept.csv", "counted.csv"), (True, False)):
                    said = TestTailorphonRequests.said(one, "info_dialog")
                    self.assertNotIn(self.root, said)
                    self.assertIn(' download="{}"'.format(name), said)
                    self.assertEqual(PAIRS_CSV.encode("utf-8"), self.download(one))
                    self.assertEqual("", TestTailorphonRequests.said(one))

                    # The dialog of the result stays, and the result can be saved again.
                    result = TestTailorphonRequests.said(one, "tailorphon_result_dialog")
                    self.assertEqual(table, "<table" in result)
                    self.assertEqual("minimal_pairs", swappPageFields(one).hidden()["tailorphon_result_task"])
                    self.assertNotIn("tailorphon_written_file", swappPageFields(one).hidden())
                again = self.save_result(one, "", "again.csv")
                self.assertEqual(PAIRS_CSV.encode("utf-8"), self.download(self.ask_for_page(one, again)))

                # Another action found something since then: the page which is asked for again does not show it.
                events = swappPageFields(shown).fields_of("tailorphon_form")
                events.update(again["page"])
                self.ask(page, "homophones", dict())
                asked = self.recipe.bake(events)
                self.assertEqual("", TestTailorphonRequests.said(asked))
                self.assertNotIn('<dialog id="tailorphon_result_dialog"', asked)
                shown = TestTailorphonRequests.place(page, self.ask(page, "minimal_pairs", dict()))

                # The name of a file of the session is refused.
                self.assertEqual({"error": MSG_ERRORS["result_not_saved"]},
                                 self.save_result(shown, "", "result.json"))

                with mock.patch.object(swappFolderModel, "accepts_size", return_value=False):
                    answered = self.ask(page, "minimal_pairs", dict())
                    self.assertIn(MSG_ERRORS["too_many_pairs"], answered["dialog"])
                    self.assertIn('value="save_result" disabled', answered["dialog"])
                    self.assertEqual({"error": MSG_ERRORS["too_many_pairs"]},
                                     self.save_result(shown, "", "large.csv"))

            size = swappDepositSettings().file_size
            self.assertTrue(swappFolderModel("").accepts_size(size))
            self.assertFalse(swappFolderModel("").accepts_size(size + 1))
        self.assertTrue(swappFolderModel("").accepts_size(size + 1))

    # -----------------------------------------------------------------------

    def test_save_an_imported_dictionary(self):
        """Its file is asked for the first time only, and the one it was imported from stays the same."""
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        self.change(page, "add_token",
                    {"tailorphon_token": "pot", "tailorphon_pronunciations_1": "p O"})
        self.assertIn("mine.dict — what you see is not saved",
                      self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form")))

        written = os.path.join(self.root, "ours.dict")
        answered = self.save_as(page, self.save(page), self.root, "ours.dict")
        self.assertEqual(["dialog", "footer"], sorted(answered))
        self.assertTrue(answered["dialog"].strip().startswith('<dialog id="info_dialog"'))
        self.assertIn(html.escape(written), answered["dialog"])
        self.assertNotIn("<a ", answered["dialog"])
        self.assertIn(written + " — what you see is saved", answered["footer"])
        with open(written, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\npot [pot] p O\n", fd.read())
        page = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))
        self.assertIn(written + " — what you see is saved", page)

        # The next times, it is written in this file, and nothing is asked.
        self.change(page, "remove_token", {"tailorphon_token": "chat"})
        answered = self.save(page)
        self.assertEqual(["dialog", "footer"], sorted(answered))
        with open(written, "r", encoding="utf-8") as fd:
            self.assertEqual("pot [pot] p O\n", fd.read())
        with open(self.imported, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())
        page = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form"))

        # Locally, there is no link: a page which names a written file says nothing of it.
        events = swappPageFields(page).fields_of("tailorphon_form")
        events["tailorphon_written_file"] = "mine.dict"
        self.assertEqual("", TestTailorphonRequests.said(self.recipe.bake(events), "info_dialog"))

        # Nothing is asked before another dictionary takes its place.
        self.assertIn('<th scope="row">small</th>', self.open_from(self.press(page, "open"), "eng"))

    # -----------------------------------------------------------------------

    def test_the_file_of_an_imported_dictionary_which_is_refused(self):
        """No file is replaced, the imported one neither; the user can give another name."""
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        asked = self.save(page)
        for name in ("", " ", ".", "..", "a/b.dict", "../b.dict"):
            self.assertEqual({"error": MSG_ERRORS["wrong_file_name"]}, self.save_as(page, asked, self.root, name))
        for path in ("", os.path.join(self.root, "nowhere")):
            self.assertEqual({"error": MSG_ERRORS["no_path"]}, self.save_as(page, asked, path, "a.dict"))
        self.assertEqual({"error": MSG_ERRORS["file_exists"].format("mine.dict")},
                         self.save_as(page, asked, self.root, "mine.dict"))
        refusal = swappRefusedFile("file_exists", "a.dict")
        with mock.patch.object(swappSavingModel, "save_as", side_effect=refusal):
            self.assertEqual({"error": MSG_ERRORS["file_exists"].format("a.dict")},
                             self.save_as(page, asked, self.root, "a.dict"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "a.dict")))
        self.assertEqual(["dialog", "footer"], sorted(self.save_as(page, asked, self.root, "a.dict")))

        # The dictionary has its file: another one is not asked for, and is not written.
        self.assertEqual(dict(), self.save_as(page, asked, self.root, "b.dict"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "b.dict")))

    # -----------------------------------------------------------------------

    def test_the_model_never_writes_the_imported_file(self):
        """It refuses to save the dictionary without another file, and to replace one."""
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        fields = swappPageFields(page).fields_of("tailorphon_form")
        saving = swappSavingModel(swappFolderModel(fields["tailorphon_deposit_folder"]))
        with self.assertRaises(IOError):
            saving.save()
        with self.assertRaises(swappRefusedFile) as raised:
            saving.save_as(self.root, "mine.dict")
        self.assertEqual("file_exists", raised.exception.get_reason())
        with open(self.imported, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())

    # -----------------------------------------------------------------------

    def test_save_a_dictionary_of_sppas(self):
        """The user is asked first; it is replaced once they answered yes, and only then."""
        reference = os.path.join(self.dict, "fra.dict")
        with open(reference, "r", encoding="utf-8") as fd:
            former = fd.read()
        page = self.open("fra")
        self.change(page, "remove_token", {"tailorphon_token": "petit"})

        asked = self.save(page)
        self.assertEqual(["dialog"], list(asked))
        self.assertIn(html.escape(MSG_QUESTIONS["replace_reference"].format("fra.dict")), asked["dialog"])
        self.assertEqual(dict(), self.answer(page, asked, "no"))
        with open(reference, "r", encoding="utf-8") as fd:
            self.assertEqual(former, fd.read())
        self.assertIn("fra.dict — what you see is not saved",
                      self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form")))

        answered = self.answer(page, self.save(page), "yes")
        self.assertEqual(["dialog", "footer"], sorted(answered))
        self.assertIn(html.escape(reference), answered["dialog"])
        self.assertIn("fra.dict — what you see is saved", answered["footer"])
        with open(reference, "r", encoding="utf-8") as fd:
            self.assertEqual("r&b [r&b] E R\n", fd.read())

        # It is the one which is opened then, and saving it again asks again.
        self.assertEqual(1, self.open("fra").count('<th scope="row">'))
        self.assertIn(html.escape(MSG_QUESTIONS["replace_reference"].format("fra.dict")), self.save(page)["dialog"])

        # An imported file can be the one of a dictionary of SPPAS: it is not replaced either.
        self.chosen = os.path.join(self.dict, "eng.dict")
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        self.assertEqual({"error": MSG_ERRORS["file_exists"].format("eng.dict")},
                         self.save_as(page, self.save(page), self.dict, "eng.dict"))

    # -----------------------------------------------------------------------

    def test_save_online(self):
        """It is a download: the dictionaries of SPPAS stay what they are, and nothing is asked."""
        reference = os.path.join(self.dict, "fra.dict")
        with open(reference, "r", encoding="utf-8") as fd:
            former = fd.read()
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.open("fra")
            folder = swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"]
            for task, given, expected in (
                    ("remove_token", {"tailorphon_token": "petit"}, "r&b [r&b] E R\n"),
                    ("add_pronunciation", {"tailorphon_token": "r&b", "tailorphon_pronunciation": "E-r"},
                     "r&b [r&b] E R\nr&b(2) [r&b] E r\n")):
                self.change(page, task, given)
                shown = self.ask_for_page(page, self.save(page))
                said = TestTailorphonRequests.said(shown, "info_dialog")
                self.assertNotIn(self.root, said)
                self.assertIn(' download="fra.dict"', said)
                self.assertIn("fra.dict — what you see is saved", shown)
                self.assertNotIn('<dialog id="tailorphon_result_dialog"', shown)
                self.assertEqual(expected.encode("utf-8"), self.download(shown))

                # It is said once.
                shown = self.recipe.bake(swappPageFields(shown).fields_of("tailorphon_form"))
                self.assertEqual("", TestTailorphonRequests.said(shown, "info_dialog"))

            # The syllables the table shows are still there.
            shown = self.syllabify(page, "fra")
            shown = self.ask_for_page(shown, self.save(shown))
            self.assertEqual(5, shown.count('<th scope="col">'))

            # The dictionary of the session is another file.
            self.assertTrue(swappFolderModel(folder).has_dictionary())
            self.assertIn("fra.dict — what you see is saved",
                          self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form")))
        with open(reference, "r", encoding="utf-8") as fd:
            self.assertEqual(former, fd.read())

    # -----------------------------------------------------------------------

    def test_a_dictionary_which_is_not_saved(self):
        """It is said, and what the user sees is still not saved; without a dictionary, nothing is done."""
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        self.change(page, "add_token",
                    {"tailorphon_token": "pot", "tailorphon_pronunciations_1": "p O"})
        with mock.patch.object(sppasDictPron, "save_as_ascii", return_value=False):
            self.assertEqual({"error": MSG_ERRORS["dictionary_not_saved"]},
                             self.save_as(page, self.save(page), self.root, "ours.dict"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "ours.dict")))
        with open(self.imported, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())
        self.assertIn("mine.dict — what you see is not saved",
                      self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form")))

        # The next page must not find this session.
        shutil.rmtree(self.space)
        events = swappPageFields(self.recipe.bake(dict())).fields_of("tailorphon_form")
        for task in ("save", "save_as"):
            events["event_name"] = task
            self.assertEqual(dict(), self.send(events))

    # -----------------------------------------------------------------------

    def test_a_file_for_the_user(self):
        """It is put in the folder of the session under its name, unless it is the one of a file of the session."""
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        stands = folder.put_file(self.imported)
        self.assertEqual("mine.dict", os.path.basename(stands))
        with open(stands, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())

        for name in ("dictionary.dict", "dictionary.json", "syllables.json", "history.json", "result.json",
                     "tailorphon_process.txt"):
            filename = os.path.join(self.root, name)
            shutil.copy(self.imported, filename)
            with self.assertRaises(OSError):
                folder.put_file(filename)
        self.assertEqual(2, len(folder.read_dictionary()))

    # -----------------------------------------------------------------------

    def test_no_deposit_folder_is_left(self):
        """It is said, and nothing is loaded."""
        self.chosen = self.imported
        page = self.recipe.bake(dict())
        with mock.patch.object(swappDepositSpace, "ask_for_deposit_folder", return_value=("", 60.)):
            page = self.press(page, "import")
        self.assertIn(MSG_ERRORS["every_folder_taken"], TestTailorphonRequests.said(page))
        self.assertNotIn('<dialog id="progress_dialog"', page)
        self.assertEqual(0, self.asked)

    # -----------------------------------------------------------------------

    def merge(self, page: str, first: str, second: str) -> str:
        """Create the dictionary "gal" with the ones of two languages, and return the page as it is then.

        :param page: (str) The page the menu is in
        :param first: (str) The code of a language
        :param second: (str) The code of the other one

        """
        page = self.press(page, "create")
        events = swappPageFields(page).submitted("event_name", "create_dictionary")
        events.update({"tailorphon_create_code": "gal", "tailorphon_create_choice": "two_languages",
                       "tailorphon_create_language": first, "tailorphon_create_second_language": second})

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def test_create_by_merging_two_languages(self):
        """It has the entries of both; a token they share has the pronunciations of both, each one once."""
        with open(os.path.join(self.dict, "eng.dict"), "a", encoding="utf-8") as fd:
            fd.write("petit [petit] p @ t i\npetit(2) [petit] p E t i\n")
        page = self.loaded(self.merge(self.recipe.bake(dict()), "fra", "eng"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn(os.path.join(self.dict, "gal.dict") + " — what you see is not saved", page)

        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        created = folder.read_dictionary()
        self.assertEqual({"petit": "p-@-t-i|p-t-i|p-E-t-i", "r&b": "E-R", "small": "s-m-O:-l"},
                         {token: created.get_pron(token) for token in created})
        self.assertEqual("gal", folder.read_state().get_language())

        # The question carries both languages, and nothing is replaced without a yes.
        asked = self.merge(page, "eng", "fra")
        self.assertIn(MSG_QUESTIONS["replace"], asked)
        page = self.loaded(self.reply(asked, "yes"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        # This model keeps what it read.
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        self.assertEqual("p-@-t-i|p-E-t-i|p-t-i", folder.read_dictionary().get_pron("petit"))

    # -----------------------------------------------------------------------

    def test_merge_a_language_without_dictionary(self):
        """SPPAS has to provide both."""
        page = self.recipe.bake(dict())
        for first, second in (("fra", "xyz"), ("xyz", "fra"), ("fra", "")):
            self.assertEqual(MSG_ERRORS["no_reference"], TestTailorphonRequests.said(self.merge(page, first, second)))

    # -----------------------------------------------------------------------

    def create_with(self, page: str, answered: dict, code: str) -> str:
        """Create a dictionary with the result a dialog shows, and return the page as it is then.

        :param page: (str) The page which shows the dictionary
        :param answered: (dict) The dialog of the result, as the server answers it
        :param code: (str) The code of the new language

        """
        page = TestTailorphonRequests.place(page, answered)
        events = swappPageFields(page).submitted("event_name", "create_from_result")
        events["tailorphon_new_code"] = code

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def test_create_with_a_result(self):
        """The dictionary has what was found, and nothing else; its code is verified as any other one."""
        page = self.open("fra")
        answered = self.ask(page, "look_up", {"tailorphon_token": "petit"})
        self.assertEqual(MSG_ERRORS["no_code"], TestTailorphonRequests.said(self.create_with(page, answered, "")))

        created = self.loaded(self.create_with(page, answered, "gal"))
        self.assertEqual("", TestTailorphonRequests.said(created))
        self.assertIn(os.path.join(self.dict, "gal.dict") + " — what you see is not saved", created)
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        dictionary = folder.read_dictionary()
        self.assertEqual({"petit": "p-@-t-i|p-t-i"}, {token: dictionary.get_pron(token) for token in dictionary})

        # The new one is not saved: the question carries the result.
        answered = self.ask(created, "look_up", {"tailorphon_token": "petit"})
        asked = self.create_with(created, answered, "bzh")
        self.assertIn(MSG_QUESTIONS["replace"], asked)
        self.assertEqual("gal", folder.read_state().get_language())
        self.assertEqual("", TestTailorphonRequests.said(self.loaded(self.reply(asked, "yes"))))
        self.assertEqual("bzh", folder.read_state().get_language())

    # -----------------------------------------------------------------------

    def test_create_with_a_result_which_has_no_entry(self):
        """The button is disabled when nothing was found, and is not there when no pronunciation is."""
        page = self.open("fra")
        answered = self.ask(page, "look_up", {"tailorphon_token": "chat"})
        self.assertIn('value="create_from_result" disabled', answered["dialog"])
        for task in ("homophones", "distribution"):
            self.assertNotIn("create_from_result", self.ask(page, task, dict())["dialog"])

        events = swappPageFields(page).submitted("event_name", "homophones")
        events.update({"event_name": "create_from_result", "tailorphon_result_task": "homophones",
                       "tailorphon_new_code": "gal"})
        self.assertEqual({"error": MSG_ERRORS["not_performed"]}, self.send(events))

    # -----------------------------------------------------------------------

    def export(self, page: str, given: dict) -> dict:
        """Export with the form of the menu, and return what the server answers once the process has ended.

        :param page: (str) The page which shows the dictionary
        :param given: (dict) What the user gives, by name of field

        """
        page = self.show_form(page, "export_form")
        if given.get("tailorphon_exported", "") == "lexicon":
            events = swappPageFields(page).submitted("event_name", "export")
            events["event_name"] = "export_next_form"
            events["tailorphon_exported"] = "lexicon"
            form = self.send(events)["form"]
            self.assertNotIn("tailorphon_export_name", form)
            self.assertNotIn("tailorphon_export_encoding", form)

        events = swappPageFields(page).submitted("event_name", "export")
        events.update(given)
        answered = self.send(events)
        if ("progress" in answered) is False:
            return answered

        fields = dict(events)
        fields.update(self.ended(TestTailorphonRequests.place(page, answered)))
        return self.send(fields)

    # -----------------------------------------------------------------------

    def test_export_the_dictionary(self):
        """In X-SAMPA or in IPA, in a new file; the dictionary, its file and its state stay as they were."""
        self.write_phonemes()
        with open(os.path.join(self.dict, "fra.dict"), "w", encoding="utf-8") as fd:
            fd.write("bon [bon] b O~\nchat [chat] S a\nchat(2) [chat] S A/\nxyz [xyz] zz v\\\n")
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        before = folder.read_state().serialize()

        for encoding, name, expected in (
                ("xsampa", "x.dict", "bon [bon] b O~\nchat [chat] S a\nchat(2) [chat] S A/\nxyz [xyz] zz v\\\n"),
                ("ipa", "i.dict", "bon [bon] b \u0254\u0303\nchat [chat] \u0283 a\n"
                                  "chat(2) [chat] \u0283 a|\u0251\nxyz [xyz] zz \u028b\n")):
            answered = self.export(page, {"tailorphon_export_path": self.root, "tailorphon_export_name": name,
                                          "tailorphon_export_encoding": encoding})
            self.assertEqual(["dialog"], list(answered))
            self.assertIn(os.path.join(self.root, name), html.unescape(answered["dialog"]))
            with open(os.path.join(self.root, name), encoding="utf-8") as fd:
                self.assertEqual(expected, fd.read())
        self.assertEqual(before, folder.read_state().serialize())

    # -----------------------------------------------------------------------

    def test_export_which_is_refused(self):
        """The file is verified as any other one; IPA is disabled without the phonemes, and refused."""
        page = self.open("fra")
        form = self.show_form(page, "export_form")
        self.assertIn('<option value="ipa" disabled>', form)
        self.assertIn(MSG_ERRORS["no_ipa"], form)
        for name, encoding, expected in (("", "xsampa", "wrong_file_name"), ("mine.dict", "xsampa", "file_exists"),
                                         ("new.dict", "ipa", "no_ipa"), ("new.dict", "", "not_performed")):
            answered = self.export(page, {"tailorphon_export_path": self.root, "tailorphon_export_name": name,
                                          "tailorphon_export_encoding": encoding})
            self.assertEqual({"error": MSG_ERRORS[expected].format(name)}, answered)
        self.assertFalse(os.path.exists(os.path.join(self.root, "new.dict")))

    # -----------------------------------------------------------------------

    def test_create_the_lexicon(self):
        """It has the spellings, under the code of the language; the one of SPPAS is replaced after a yes only."""
        vocab = os.path.join(self.root, "resources", "vocab")
        os.makedirs(vocab)
        filename = os.path.join(vocab, "fra.vocab")
        page = self.open("fra")
        answered = self.export(page, {"tailorphon_exported": "lexicon"})
        self.assertEqual(["dialog"], list(answered))
        self.assertIn(filename, html.unescape(answered["dialog"]))
        with open(filename, encoding="utf-8") as fd:
            self.assertEqual(["petit", "r&b"], sorted(fd.read().split()))

        with open(filename, "w", encoding="utf-8") as fd:
            fd.write("former\n")
        for answer, expected in (("no", ["former"]), ("yes", ["petit", "r&b"])):
            asked = self.export(page, {"tailorphon_exported": "lexicon"})
            self.assertIn("SPPAS already has a lexicon for the language fra.", asked["dialog"])
            events = swappPageFields(TestTailorphonRequests.place(page, asked)).submitted("tailorphon_answer", answer)
            events["event_name"] = events["tailorphon_asking_task"]
            self.send(events)
            with open(filename, encoding="utf-8") as fd:
                self.assertEqual(expected, sorted(fd.read().split()))

    # -----------------------------------------------------------------------

    def test_export_online(self):
        """What is written is downloaded; there is no path, and no question, since nothing is replaced."""
        os.makedirs(os.path.join(self.root, "resources", "vocab"))
        lexicon = os.path.join(self.root, "resources", "vocab", "fra.vocab")
        with open(lexicon, "w", encoding="utf-8") as fd:
            fd.write("former\n")
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.open("fra")
            self.assertNotIn("tailorphon_export_path", self.show_form(page, "export_form"))
            space = swappDepositSettings().space
            folder = swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"]
            for given, name in (({"tailorphon_export_name": "x.dict", "tailorphon_export_encoding": "xsampa"},
                                 "x.dict"), ({"tailorphon_exported": "lexicon"}, "fra.vocab")):
                answered = self.export(page, given)
                self.assertEqual({"event_bake": "export", "tailorphon_written_file": name}, answered["page"])
                self.assertTrue(os.path.exists(os.path.join(space, folder, name)))
        with open(lexicon, encoding="utf-8") as fd:
            self.assertEqual("former\n", fd.read())

    # -----------------------------------------------------------------------

    def test_the_dictionary_the_user_left(self):
        """A page asked for by its address shows it as it was, with its syllables, and writes nothing."""
        self.assertNotIn("what you see", self.recipe.bake(dict()))
        page = self.open("fra")
        folder = swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"]
        self.change(page, "remove_token", {"tailorphon_token": "r&b"})

        self.recipe = swappTailorphonResponseRecipe()
        found = self.recipe.bake(dict())
        fields = swappPageFields(found).fields_of("tailorphon_form")
        self.assertEqual((folder, "open"), (fields["tailorphon_deposit_folder"], fields["tailorphon_dictionary"]))
        self.assertIn("fra.dict — what you see is not saved", found)
        self.assertEqual(2, found.count('<th scope="row">'))
        self.assertNotIn('<dialog id="progress_dialog"', found)

        self.syllabify(found, "fra")
        fields = swappPageFields(self.recipe.bake(dict())).fields_of("tailorphon_form")
        self.assertEqual("syllabify", fields["tailorphon_shown_task"])

        # Online, a folder is the one of somebody else.
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.recipe = swappTailorphonResponseRecipe()
            self.assertNotIn(folder, self.recipe.bake(dict()))

    # -----------------------------------------------------------------------

    def test_the_process_the_user_left(self):
        """While it still goes, its progress is over the page, which is asked for whole at its end."""
        page = self.open("fra")
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        ended = threading.Event()
        process = swappProcess.start(lambda progress: ended.wait(10), ())
        folder.write_process(process.get_name())
        self.assertEqual(process.get_name(), folder.read_process())
        try:
            found = self.recipe.bake(dict())
            self.assertIn('<dialog id="progress_dialog"', found)
            self.assertIn("event_bake", swappPageFields(found).fields_of("tailorphon_form"))
        finally:
            ended.set()
        found = self.loaded(found)
        self.assertEqual("", TestTailorphonRequests.said(found))
        self.assertEqual(3, found.count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def write_corpus(self) -> list:
        """Write the tokens and the phonetization of a recording, and return the names of their two files."""
        phonetized = (((0, 1), (("chat",), ("S-a", "S-A")), (("euh",), ("fp",))),
                      ((1, 2), (("#",), ("sil",)), (("zorg",), (symbols.unk,)), (("Le", "la"), ("l-@", "l-a"))))
        tokens = sppasTranscription("tokens")
        phones = sppasTranscription("phones")
        tokens_tier = tokens.create_tier("Tokens")
        phones_tier = phones.create_tier("Phones")
        for (begin, end), *labels in phonetized:
            location = sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end)))
            of_tokens = [sppasLabel([sppasTag(tag) for tag in spellings]) for spellings, _ in labels]
            of_phones = [sppasLabel([sppasTag(tag) for tag in prons]) for _, prons in labels]
            for i, label in enumerate(of_phones):
                label.set_key("k{:d}".format(i))
            tokens_tier.create_annotation(location, of_tokens)
            annotation = phones_tier.create_annotation(location.copy(), of_phones)
        annotation.set_meta("phon-k2-1", "l-@")
        annotation.set_meta("phon-k2-2", "l-a")

        filenames = list()
        for name, trs in (("rec-token.xra", tokens), ("rec-phon.xra", phones)):
            filenames.append(os.path.join(self.root, name))
            sppasTrsRW(filenames[-1]).write(trs)

        return filenames

    # -----------------------------------------------------------------------

    def import_corpus(self, corpus: list) -> str:
        """Import a corpus given in the section of the files, and return the page as it is then."""
        page = self.press(self.recipe.bake(dict()), "import")
        self.assertIn('id="files_browse"', page)
        events = swappPageFields(page).submitted("event_name", "tailor_file")
        events["tailorphon_import_source"] = "corpus"
        events["tailorphon_import_language"] = "fra"

        # The page puts the container the service answers in place of the former one, with what it transmits.
        if len(corpus) > 0:
            self.chosen = corpus
            designated = self.recipe.bake(swappPageFields(page).fields_of("tailorphon_form") | {"designate": ""})
            events.update(swappPageFields(designated).hidden())
        asked = self.asked
        page = self.show(page, events)
        self.assertEqual(asked, self.asked)

        return page

    # -----------------------------------------------------------------------

    def test_import_a_phonetized_corpus(self):
        """The dictionary has its tokens with their pronunciations, and is saved in the file the user gives."""
        page = self.import_corpus(self.write_corpus())
        self.assertIn("Loading the corpus", page)
        page = self.loaded(page)
        self.assertEqual("", TestTailorphonRequests.said(page))
        folder = swappFolderModel(swappPageFields(page).fields_of("tailorphon_form")["tailorphon_deposit_folder"])
        dictionary = folder.read_dictionary()
        prons = {token: sorted(dictionary.get_pron(token).split("|")) for token in dictionary}
        self.assertEqual({"chat": ["S-A", "S-a"], "euh": ["fp"], "#": ["sil"], "le": ["l-@"], "la": ["l-a"]}, prons)
        self.assertEqual(swappDictionaryState(self.root, False, "fra", "", True).serialize(),
                         folder.read_state().serialize())

        answered = self.save_as(page, self.save(page), self.root, "corpus.dict")
        self.assertEqual(["dialog", "footer"], sorted(answered))
        self.assertTrue(os.path.exists(os.path.join(self.root, "corpus.dict")))

    # -----------------------------------------------------------------------

    def test_import_a_corpus_which_is_refused(self):
        """No file, a file which can't be read, or no phonetization: it is said, and the section of the files stays."""
        self.assertEqual(MSG_ERRORS["no_corpus"], TestTailorphonRequests.said(self.import_corpus(list())))

        tokens, phones = self.write_corpus()
        damaged = os.path.join(self.root, "damaged.xra")
        with open(damaged, "w", encoding="utf-8") as fd:
            fd.write("nothing")
        for corpus, expected in (([tokens], MSG_ERRORS["no_phonetization"]),
                                 ([damaged], MSG_ERRORS["corpus_file_not_read"].format("damaged.xra"))):
            fields = self.ended(self.import_corpus(corpus))
            fields.update({"event_bake": "tailor_file", "tailorphon_import_source": "corpus",
                           "tailorphon_import_choice": "sppas", "tailorphon_import_language": "fra"})
            page = self.recipe.bake(fields)
            self.assertIn(expected, TestTailorphonRequests.said(page))
            self.assertIn('<section id="tailorphon_files_panel">', page)
            self.assertIn('<fieldset id="tailorphon_import_panel">', page)

    # -----------------------------------------------------------------------

    def test_import_a_corpus_after_a_dictionary(self):
        """The window chose one file: the section of the files is ready for several ones the next time."""
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        page = self.press(page, "import")
        self.assertIn('id="files_browse"', page)
        self.assertIn('<section id="tailorphon_files_panel" hidden>', page)

    # -----------------------------------------------------------------------

    def test_the_script_of_the_page(self):
        """It starts the two managers."""
        page = self.recipe.bake(dict())
        self.assertIn("new TailorphonManager()", page)
        self.assertIn("new SwappFiles()", page)


if __name__ == "__main__":
    unittest.main()
