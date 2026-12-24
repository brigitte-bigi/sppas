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
import shutil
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
from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import sppasBaseProgress
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis.dictpronstats import DEFAULT_THRESHOLDS
from sppas.src.analysis.dictpronstats import FAR_MORE
from sppas.src.analysis.dictpronstats import FEWER
from sppas.src.analysis.dictpronstats import MORE
from sppas.src.annotations.Syll import Syllabifier
from sppas.src.resources import sppasDictPron
from sppas.ui.swapp.swapp_core.swapp_deposit_middleware import swappDepositMiddleware
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.swapp_core.swapps import WEB_APPLICATIONS
from sppas.ui.swapp.swapp_base.swapp_head import swappHeadNode
from sppas.ui.swapp.swapp_base.swapp_provision import swappBaseProvision
from sppas.ui.swapp.services.deposit import swappDepositSettings
from sppas.ui.swapp.services.deposit import swappDepositSpace
from sppas.ui.swapp.services.files import swappFilesManager
from sppas.ui.swapp.services.files.files_provision import MSG_NO_DEPOSIT_FOLDER
from sppas.ui.swapp.services.files.files_view import MSG_BROWSE
from sppas.ui.swapp.services.files.files_view import MSG_ONE_EXPECTED
from sppas.ui.swapp.services.process import PROCESS_FIELD
from sppas.ui.swapp.services.process import swappProcess
from sppas.ui.swapp.services.process import swappProgressDialog
from sppas.ui.swapp.app_tailorphon import swappTailorphonWebData
from sppas.ui.swapp.app_tailorphon import swappTailorphonResponseRecipe
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_NAME
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_PATH
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_RESULT_TASK
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_WRITTEN_FILE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_SAVE_RESULT
from sppas.ui.swapp.app_tailorphon.tailorphon_record import swappTailorphonRecord
from sppas.ui.swapp.app_tailorphon.tailorphon_view import swappTailorphonView
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_DICTIONARY
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_PATH
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_WRONG_FILE_NAME
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MINIMAL_PAIRS_LOCAL
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MINIMAL_PAIRS_ONLINE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_LANGUAGE_EXISTS
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_LANGUAGE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_CODE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_REFERENCE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_RULES
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_SYLLABIFICATION
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NOT_IN_HISTORY
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NOT_READ
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NOT_SAVED
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NOT_WRITTEN
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_REPLACE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_REPLACE_REFERENCE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_WRONG_CODE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_WRONG_N
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_WRONG_THRESHOLDS
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import swappTailorphonController
from sppas.ui.swapp.app_tailorphon.tailorphon_model import MSG_FILE_EXISTS
from sppas.ui.swapp.app_tailorphon.tailorphon_model import MSG_RESULT_NOT_SAVED
from sppas.ui.swapp.app_tailorphon.tailorphon_model import MSG_NOT_PERFORMED
from sppas.ui.swapp.app_tailorphon.tailorphon_model import swappTailorphonModel
from sppas.ui.swapp.app_tailorphon.tailorphon_provision import swappModelProvision
from sppas.ui.swapp.app_tailorphon.tailorphon_folder import swappModelFolder
from sppas.ui.swapp.app_tailorphon.tailorphon_tailoring import swappModelTailoring
from sppas.ui.swapp.app_tailorphon.tailorphon_creation import swappModelCreation
from sppas.ui.swapp.app_tailorphon.tailorphon_consultation import MSG_NOT_SYLLABIFIED
from sppas.ui.swapp.app_tailorphon.tailorphon_consultation import MSG_SYLLABIFYING
from sppas.ui.swapp.app_tailorphon.tailorphon_consultation import UNIT_PHONEMES
from sppas.ui.swapp.app_tailorphon.tailorphon_consultation import UNIT_SYLLABLES
from sppas.ui.swapp.app_tailorphon.tailorphon_consultation import UNIT_SYLLABLE_CLASSES
from sppas.ui.swapp.app_tailorphon.tailorphon_consultation import UNIT_SYLLABLE_STRUCTURES
from sppas.ui.swapp.app_tailorphon.tailorphon_consultation import swappModelConsultation
from sppas.ui.swapp.app_tailorphon.tailorphon_modification import swappModelModification
from sppas.ui.swapp.app_tailorphon.tailorphon_modification import HISTORY_SIZE
from sppas.ui.swapp.app_tailorphon.tailorphon_modification import MSG_EMPTY_PRONUNCIATION
from sppas.ui.swapp.app_tailorphon.tailorphon_modification import MSG_EMPTY_TOKEN
from sppas.ui.swapp.app_tailorphon.tailorphon_modification import swappHistory
from sppas.ui.swapp.app_tailorphon.tailorphon_modification import swappRefusedModification
from sppas.ui.swapp.app_tailorphon.tailorphon_verification import swappModelVerification
from sppas.ui.swapp.app_tailorphon.tailorphon_suggestion import swappModelSuggestion
from sppas.ui.swapp.app_tailorphon.tailorphon_rules import swappModelRules
from sppas.ui.swapp.app_tailorphon.tailorphon_rules import swappPhonologicalRule
from sppas.ui.swapp.app_tailorphon.tailorphon_corpus import swappModelCorpus
from sppas.ui.swapp.app_tailorphon.tailorphon_saving import swappModelSaving
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import MSG_IMPORT
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import MSG_TOO_LARGE
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappTailorphonMenu
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappConfirmationDialog
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappImportDictionaryPanel
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappOpenDictionaryPanel
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappCreateDictionaryPanel
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappCriteriaSection
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappCriterionLine
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappActionBar
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappActionForm
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappResultDialog
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappPronunciationField
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappResultTable
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappColumnChooser
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappDictionaryFooter
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_FORM
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_FILES
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_CRITERIA
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_CONFIRMATION_DIALOG
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_ACTION_BAR
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_ACTION_FORM
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_DICTIONARY
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_FOOTER
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_RESULT_DIALOG
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_IMPORT_BUTTON
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_IMPORT_PANEL
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_IMPORT_STATE
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_OPEN_PANEL
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_OPEN_STATE
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_CREATE_PANEL
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_IMPORT_LANGUAGE
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_OPEN_LANGUAGE
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_CREATE_CHOICE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_DICTIONARY
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_DEPOSIT_FOLDER
from sppas.ui.swapp.app_tailorphon.tailorphon_record import DICTIONARY_OPEN
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_OPEN_LANGUAGE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_IMPORT_LANGUAGE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_ANSWER
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_ASKING_TASK
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_CARRIED_CODE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_CARRIED_LANGUAGE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_IMPORT_CHOICE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_IMPORT_CODE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import LANGUAGE_NEW
from sppas.ui.swapp.app_tailorphon.tailorphon_record import LANGUAGE_OF_SPPAS
from sppas.ui.swapp.app_tailorphon.tailorphon_record import ANSWER_NO
from sppas.ui.swapp.app_tailorphon.tailorphon_record import ANSWER_YES
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_IMPORT
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_OPEN
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_CREATE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_SAVE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_EXPORT
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_TAILOR
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_TAILOR_FILE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import DOMAINS
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_N
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_NEW_PRONUNCIATION
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_PRONUNCIATION
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_PRONUNCIATIONS
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_RANK
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_RULES_LANGUAGE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_SHOWN_TASK
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_THRESHOLDS
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_TOKEN
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_UNIT
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_ADD_PRONUNCIATION
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_ADD_TOKEN
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_CHANGE_PRONUNCIATION
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_DISTRIBUTION
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_EXTRACT
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_HOMOPHONES
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_LOOK_UP
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_MINIMAL_PAIRS
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_ORTHOGRAPHIC_NEIGHBORS
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_PRONUNCIATION_NEIGHBORS
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_REMOVE_PRONUNCIATION
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_REMOVE_TOKEN
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_RESTORE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_SUSPICIOUS
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_SYLLABIFY
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASKS_WITH_FORM
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASKS_WITH_NEXT_FORM

from tests.swapp.page_requests import main_of
from tests.swapp.page_requests import swappPageFields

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

    @mock.patch.object(swappTailorphonModel, "get_langlist", new=lambda model: ["fra"])
    def test_the_page_at_first(self):
        """The menu, the files, the actions to import, to open and to create, the criteria, each hidden; the text."""
        recipe = swappTailorphonResponseRecipe()
        self.assertIn(swapp_settings.css + "app_tailorphon.css", recipe.bake(dict()))
        menu_start = '<form id="{}" method="post" class="wrap-panel" aria-label="Menu of Tailorphon" novalidate>'
        menu_start = menu_start.format(ID_FORM)
        for events, opening, creating in ((dict(), False, False),
                                          ({"event_bake": TASK_OPEN}, True, False),
                                          ({"event_bake": TASK_CREATE}, False, True)):
            main = main_of(recipe.bake(events))
            import_panel = main.find('<fieldset id="{}" hidden>'.format(ID_IMPORT_PANEL))
            open_legend = main.find("Open a dictionary")
            create_legend = main.find("Create a dictionary")
            files = main.find('<section id="{}" hidden>'.format(ID_FILES))
            positions = (
                main.find(menu_start),
                files,
                main.find('<section id="files_deposit"'),
                import_panel,
                open_legend,
                create_legend,
                main.find('<section id="{}" hidden>'.format(ID_CRITERIA)),
                main.find('<section id="{}" aria-label="Actions on the dictionary" hidden>'.format(ID_ACTION_BAR)),
                main.find("Tailorphon shows a pronunciation dictionary")
            )
            for position in positions:
                self.assertGreaterEqual(position, 0)
            self.assertEqual(sorted(positions), list(positions))

            # Each action is shown only when the user asked for it with the menu.
            open_fieldset = main.rfind("<fieldset", 0, open_legend)
            create_fieldset = main.rfind("<fieldset", 0, create_legend)
            hidden_open = '<fieldset id="{}" hidden>'.format(ID_OPEN_PANEL)
            hidden_create = '<fieldset id="{}" hidden>'.format(ID_CREATE_PANEL)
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
        self.assertTrue(issubclass(swappModelProvision, swappBaseProvision))

    # -----------------------------------------------------------------------

    def test_the_folder_of_the_session_is_given(self):
        """It is given to the provision of files; what is not a name is refused."""
        manager = swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier)
        provision = swappModelProvision(manager)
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

    def test_the_folder_of_the_session(self):
        """It is a deposit folder; it holds the dictionary, and what is written with it."""
        with self.assertRaises(sppasTypeError):
            swappModelFolder(None)

        # Nothing stands in a folder which was not asked for, and none is made.
        folder = swappModelFolder("")
        self.assertFalse(folder.has_dictionary())
        for operation in (folder.read_state, folder.read_dictionary):
            with self.assertRaises(IOError):
                operation()
        with self.assertRaises(IOError):
            folder.write_dictionary(sppasDictPron(), "a.dict", True, "", "")
        self.assertEqual(list(), os.listdir(self.root))

        name = folder.make()
        self.assertEqual([name], os.listdir(swappDepositSettings().space))
        self.assertEqual(name, folder.make())
        self.assertEqual(name, swappModelFolder(name).make())
        self.assertFalse(folder.has_dictionary())

        # A name which is not the one of a deposit folder is answered by a new folder.
        self.assertNotIn(swappModelFolder("../resources").make(), ("", "../resources", name))

        dictionary = sppasDictPron()
        dictionary.add_pron("petit", "p-@-t-i")
        dictionary.add_pron("petit", "p-t-i")
        folder.write_dictionary(dictionary, "/a/fra.dict", True, "fra", "")
        folder = swappModelFolder(name)
        self.assertTrue(folder.has_dictionary())
        self.assertEqual("p-@-t-i|p-t-i", folder.read_dictionary().get("petit"))
        self.assertEqual(("/a/fra.dict", True, "fra", ""), folder.read_state())

        # What cannot be written leaves what was.
        other = sppasDictPron()
        other.add_pron("small", "s-m-O:-l")
        with mock.patch.object(sppasDictPron, "save_as_ascii", return_value=False):
            with self.assertRaises(IOError):
                folder.write_dictionary(other, "/a/eng.dict", False, "eng", "")
        put = swappDepositSpace.put

        def refuses_the_state(space, where, what, content, overwrite=False):
            if what.endswith(".json"):
                return False, "refused"
            return put(space, where, what, content, overwrite)

        with mock.patch.object(swappDepositSpace, "put", refuses_the_state):
            with self.assertRaises(IOError):
                folder.write_dictionary(other, "/a/eng.dict", False, "eng", "")
        self.assertEqual(("/a/fra.dict", True, "fra", ""), folder.read_state())
        self.assertEqual("p-@-t-i|p-t-i", folder.read_dictionary().get("petit"))
        self.assertEqual(1, len(folder.read_dictionary()))

    # -----------------------------------------------------------------------

    def test_the_syllables(self):
        """There are none at first; they are taken out alone, and the dictionary stays as it is."""
        folder = swappModelFolder("")
        folder.make()
        dictionary = sppasDictPron()
        dictionary.add_pron("bol", "b-O-l")
        dictionary.add_pron("été", "e-t-e")
        folder.write_dictionary(dictionary, "/a/fra.dict", True, "fra", "")
        self.assertEqual((dict(), ""), folder.read_syllables())
        folder.clear()

        syllables = {"été": [[[0, 0], [1, 2]]]}
        folder.write_syllables(syllables, "fra")
        self.assertEqual((syllables, "fra"), folder.read_syllables())

        # What cannot be taken out is said.
        with mock.patch.object(swappDepositSpace, "remove", return_value=False):
            with self.assertRaises(IOError):
                folder.clear()
        folder.clear()
        self.assertEqual((dict(), ""), folder.read_syllables())
        self.assertEqual(2, len(folder.read_dictionary()))
        self.assertEqual(("/a/fra.dict", True, "fra", ""), folder.read_state())

    # -----------------------------------------------------------------------

    def test_the_result(self):
        """It is the last one, with the task which found it and what it was given; it goes with the dictionary."""
        folder = swappModelFolder("")
        name = folder.make()
        self.assertEqual(("", dict(), list()), folder.read_result())

        folder.write_result(TASK_LOOK_UP, {"token": "r&b"}, [("r&b", "E-R")])
        self.assertEqual((TASK_LOOK_UP, {"token": "r&b"}, [["r&b", "E-R"]]), swappModelFolder(name).read_result())
        given = {"n": 2, "unit": UNIT_PHONEMES}
        folder.write_result(TASK_DISTRIBUTION, given, [("a-b", 3)])
        self.assertEqual((TASK_DISTRIBUTION, given, [["a-b", 3]]), swappModelFolder(name).read_result())
        folder.write_result(TASK_SUSPICIOUS, DEFAULT_THRESHOLDS, list())
        self.assertEqual((TASK_SUSPICIOUS, DEFAULT_THRESHOLDS, list()), swappModelFolder(name).read_result())

        # What cannot be written leaves what was.
        with mock.patch.object(swappDepositSpace, "put", return_value=(False, "refused")):
            with self.assertRaises(IOError):
                folder.write_result(TASK_HOMOPHONES, dict(), list())
        self.assertEqual(TASK_SUSPICIOUS, folder.read_result()[0])

        folder.clear()
        self.assertEqual(("", dict(), list()), folder.read_result())

    # -----------------------------------------------------------------------

    def test_the_history(self):
        """It is written with the dictionary, both or neither, and it goes with the dictionary it belongs to."""
        folder = swappModelFolder("")
        folder.make()
        dictionary = sppasDictPron()
        dictionary.add_pron("bol", "b-O-l")
        dictionary.add_pron("été", "e-t-e")
        folder.write_dictionary(dictionary, "/a/fra.dict", True, "fra", "")
        self.assertEqual(list(), folder.read_history())

        history = swappHistory()
        history.put("été", ["e-t-e", "E-t-e"])
        dictionary.remove("été")
        folder.write_removal(dictionary, history)
        self.assertEqual([("été", ["e-t-e", "E-t-e"])], folder.read_history())
        self.assertEqual(["bol"], list(folder.read_dictionary()))
        self.assertEqual(("/a/fra.dict", False, "fra", ""), folder.read_state())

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
            self.assertEqual([("été", ["e-t-e", "E-t-e"])], folder.read_history())
            self.assertEqual(["bol"], list(folder.read_dictionary()))

        # A dictionary can lose its last token.
        folder.write_removal(dictionary, history)
        self.assertEqual(0, len(folder.read_dictionary()))
        self.assertEqual(2, len(folder.read_history()))

        folder.clear()
        self.assertEqual(list(), folder.read_history())

    # -----------------------------------------------------------------------

    def test_a_search_writes_nothing(self):
        """The files of the folder are the same ones, and the next request reads the same dictionary."""
        folder = swappModelFolder("")
        name = folder.make()
        dictionary = sppasDictPron()
        dictionary.add_pron("bol", "b-O-l")
        dictionary.add_pron("petit", "p-@-t-i")
        folder.write_dictionary(dictionary, "/a/fra.dict", True, "fra", "")
        where = os.path.join(swappDepositSettings().space, name)
        before = sorted(os.listdir(where))
        consultation = swappModelConsultation(folder)
        self.assertEqual([("petit", "p-@-t-i")], consultation.look_up("petit"))
        self.assertEqual(list(), consultation.get_homophones())
        self.assertEqual(list(), consultation.get_minimal_pairs())
        self.assertEqual(list(), consultation.get_orthographic_neighbors("petit"))
        self.assertEqual(list(), consultation.get_pronunciation_neighbors("petit"))
        self.assertEqual(5, len(consultation.get_distribution(2, UNIT_PHONEMES)))
        self.assertEqual(list(), swappModelVerification(folder).get_suspicious_pronunciations(DEFAULT_THRESHOLDS))

        self.assertEqual(before, sorted(os.listdir(where)))
        self.assertEqual(2, len(swappModelFolder(name).read_dictionary()))

    # -----------------------------------------------------------------------

    def test_what_is_not_written_yet_in_the_folder_of_the_session(self):
        """The rules."""
        folder = swappModelFolder("")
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
        creation = swappModelCreation()
        consultation = swappModelConsultation(None)
        modification = swappModelModification(None)
        verification = swappModelVerification(None)
        suggestion = swappModelSuggestion()
        rules = swappModelRules()
        corpus = swappModelCorpus()
        saving = swappModelSaving(None)
        operations = (
            (creation.create, ("fra", None, None)),
            (consultation.extract, (None,)),
            (consultation.export_tokens, (None,)),
            (consultation.rewrite, (None,)),
            (consultation.export_table, (None,)),
            (modification.remove_tokens, (None,)),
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
            (corpus.get_frequencies, (None,)),
            (saving.create_lexicon, ())
        )
        for operation, arguments in operations:
            with self.assertRaises(NotImplementedError):
                operation(*arguments)

    # -----------------------------------------------------------------------

    def test_the_result_in_a_csv_file(self):
        """Its columns and its rows, separated by a semicolon; the size of the one of the minimal pairs."""
        consultation = swappModelConsultation(FolderInMemory(TestTailorphonConsultation.ENTRIES))
        with tempfile.TemporaryDirectory() as path:
            stands = consultation.export_minimal_pairs(path, "pairs.csv")
            self.assertEqual(os.path.join(path, "pairs.csv"), stands)
            with open(stands, "r", encoding="utf-8", newline="") as fd:
                self.assertEqual(PAIRS_CSV, fd.read())
            self.assertEqual(os.path.getsize(stands), consultation.get_minimal_pairs_size())

            rows = [("a;b", 'say "a"'), ("été", "e-t-e|E-t-e")]
            stands = consultation.export_result((("Token", "Pronunciation"), rows), path, "result.csv")
            with open(stands, "r", encoding="utf-8", newline="") as fd:
                self.assertEqual('Token;Pronunciation\n"a;b";"say ""a"""\nété;e-t-e|E-t-e\n', fd.read())

            # A file which stands there is never replaced, and what cannot be entirely written is not there.
            with self.assertRaises(FileExistsError):
                consultation.export_result((("Token",), list()), path, "result.csv")
            with self.assertRaises(csv.Error):
                consultation.export_result((("Token",), [("a",), None]), path, "half.csv")
            with self.assertRaises(OSError):
                consultation.export_result((("Token",), list()), os.path.join(path, "nowhere"), "result.csv")
            self.assertEqual(["pairs.csv", "result.csv"], sorted(os.listdir(path)))

        # The size is in bytes, and not in characters.
        folder = FolderInMemory((("été", "e"), ("os", "o")))
        written = PAIRS_CSV.split("\n")[0] + "\nos;o;été;e\n"
        self.assertEqual(len(written.encode("utf-8")), swappModelConsultation(folder).get_minimal_pairs_size())

    # -----------------------------------------------------------------------

    def test_the_languages(self):
        """The languages SPPAS provides a dictionary for: a list of codes, empty before the Setup app."""
        languages = swappModelTailoring.get_langlist()
        self.assertIsInstance(languages, list)
        for code in languages:
            self.assertIsInstance(code, str)

        model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        self.assertEqual(languages, model.get_langlist())

    # -----------------------------------------------------------------------

    def test_the_classes_of_the_data(self):
        """The content of a rule is not designed; the history has its own tests."""
        self.assertEqual(dict(), vars(swappPhonologicalRule()))

    # -----------------------------------------------------------------------

    def test_the_facade(self):
        """It refuses what is not a manager; it delegates each treatment to its domain."""
        with self.assertRaises(sppasTypeError):
            swappTailorphonModel("manager", "")
        with self.assertRaises(sppasTypeError):
            swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), None)

        model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        operations = (
            (model.create, ("fra", None, None)),
            (model.extract, (None,)),
            (model.export_tokens, (None,)),
            (model.rewrite, (None,)),
            (model.export_table, (None,)),
            (model.remove_tokens, (None,)),
            (model.remove_pronunciations, (None,)),
            (model.get_words_without_pronunciation, ()),
            (model.suggest, ("token",)),
            (model.add_token_with_kept_pronunciations, ("token", None)),
            (model.write_rule, (None,)),
            (model.apply_rules, ()),
            (model.get_missing_tokens, (None,)),
            (model.get_faked_spellings, (None,)),
            (model.add_faked_spellings, (None, None)),
            (model.get_chosen_variants, (None,)),
            (model.get_frequencies, (None,)),
            (model.create_lexicon, ())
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


class FolderInMemory:
    """A folder of the session which stands in the memory, and in no file.

    It holds one dictionary, and its syllables.

    """

    def __init__(self, entries: tuple):
        """Create the folder of a dictionary.

        :param entries: (tuple) A token and one of its pronunciations each

        """
        self.__syllables = json.dumps((dict(), ""))
        self.__result = json.dumps(("", dict(), list()))
        self.__dictionary = sppasDictPron()
        for token, pronunciation in entries:
            self.__dictionary.add_pron(token, pronunciation)

    def read_dictionary(self) -> sppasDictPron:
        return self.__dictionary

    def read_syllables(self) -> tuple:
        syllables, language = json.loads(self.__syllables)
        return syllables, language

    def write_syllables(self, syllables: dict, language: str) -> None:
        self.__syllables = json.dumps((syllables, language))

    def read_result(self) -> tuple:
        task, given, found = json.loads(self.__result)
        return task, given, found

    def write_result(self, task: str, given: dict, found: list) -> None:
        self.__result = json.dumps((task, given, found))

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

    # The entries SPPAS provides which are not tokens.
    FILLERS = (("#", "sil"), ("+", "sil"), ("*", "noise"), ("@", "laugh"), ("dummy", "dummy"))

    def setUp(self):
        self.folder = FolderInMemory(self.FILLERS + self.ENTRIES)
        self.consultation = swappModelConsultation(self.folder)

    # -----------------------------------------------------------------------

    def test_look_up(self):
        """The token with all its pronunciations, whatever its case, or nothing; a filler is found by its name."""
        self.assertEqual(list(), self.consultation.look_up("petiit"))
        self.assertEqual([("petit", "p-@-t-i"), ("petit", "p-t-i")], self.consultation.look_up(" Petit "))
        self.assertEqual([("dummy", "dummy")], self.consultation.look_up("dummy"))
        self.assertEqual(9, len(self.folder.entries()))

    # -----------------------------------------------------------------------

    def test_distribution(self):
        """The bigrams of phonemes of the mockup, in its order; the dictionary does not change."""
        expected = [("O-l", 2), ("t-i", 2), ("b-O", 1), ("p-@", 1), ("@-t", 1), ("p-t", 1), ("v-i", 1), ("i-l", 1),
                    ("v-O", 1)]
        self.assertEqual(expected, self.consultation.get_distribution(2, UNIT_PHONEMES))
        self.assertEqual(9, len(self.folder.entries()))

        # A pronunciation shorter than n has no n-gram.
        self.assertEqual([("p-@-t-i", 1)], self.consultation.get_distribution(4, UNIT_PHONEMES))
        self.assertEqual(list(), self.consultation.get_distribution(5, UNIT_PHONEMES))
        self.assertEqual(("l", 3), self.consultation.get_distribution(1, UNIT_PHONEMES)[0])

        # It is the one of the whole dictionary, whatever was looked up.
        self.consultation.look_up("vol")
        self.assertEqual(expected, self.consultation.get_distribution(2, UNIT_PHONEMES))

        with self.assertRaises(sppasValueError):
            self.consultation.get_distribution(0, UNIT_PHONEMES)
        with self.assertRaises(sppasValueError):
            self.consultation.get_distribution(2, "letters")

    # -----------------------------------------------------------------------

    def test_homophones(self):
        """They are grouped by pronunciation, the fillers too."""
        self.assertEqual([("sil", "#"), ("sil", "+")], self.consultation.get_homophones())
        self.assertEqual(9, len(self.folder.entries()))

        folder = FolderInMemory(self.FILLERS + (("ver", "v-E-R"), ("vers", "v-E-R-s"), ("verre", "v-E-R"),
                                                ("vers", "v-E-R"), ("os", "O-s"), ("eau", "o"), ("os", "o")))
        homophones = swappModelConsultation(folder).get_homophones()
        self.assertEqual([("sil", "#"), ("sil", "+"), ("o", "eau"), ("o", "os"), ("v-E-R", "ver"),
                          ("v-E-R", "verre"), ("v-E-R", "vers")],
                         homophones)

        # The dictionary does not change.
        self.assertEqual("v-E-R-s|v-E-R", folder.entries()["vers"])

    # -----------------------------------------------------------------------

    def test_minimal_pairs(self):
        """The pairs of the mockup; neither the variants of a token, nor a phoneme added or removed."""
        self.assertEqual([("bol", "b-O-l", "vol", "v-O-l"), ("vil", "v-i-l", "vol", "v-O-l")],
                         self.consultation.get_minimal_pairs())
        self.assertEqual(9, len(self.folder.entries()))

        folder = FolderInMemory((("les", "l-e"), ("les", "l-E"), ("l", "l"), ("lait", "l-E"), ("chat", "S-a"),
                                 ("achat", "a-S-a"), ("a", "a")))
        self.assertEqual([("a", "a", "l", "l"), ("lait", "l-E", "les", "l-e")],
                         swappModelConsultation(folder).get_minimal_pairs())

        # A phoneme of several characters is one phoneme.
        folder = FolderInMemory((("un", "9~"), ("on", "o~"), ("eau", "o")))
        self.assertEqual(3, len(swappModelConsultation(folder).get_minimal_pairs()))
        self.assertEqual(3, swappModelConsultation(folder).get_nb_minimal_pairs())

        # Two tokens are one pair, with all their pronunciations which differ by a single phoneme.
        folder = FolderInMemory((("les", "l-e"), ("les", "l-E"), ("des", "d-e"), ("des", "d-E")))
        self.assertEqual([("des", "d-e|d-E", "les", "l-e|l-E")], swappModelConsultation(folder).get_minimal_pairs())
        self.assertEqual(1, swappModelConsultation(folder).get_nb_minimal_pairs())

    # -----------------------------------------------------------------------

    def test_orthographic_neighbors(self):
        """Those of the mockup, with all their pronunciations; the dictionary may not contain the token."""
        self.assertEqual([("bol", "b-O-l"), ("vil", "v-i-l")], self.consultation.get_orthographic_neighbors("Vol"))
        self.assertEqual([("petit", "p-@-t-i"), ("petit", "p-t-i")],
                         self.consultation.get_orthographic_neighbors("petiz"))
        self.assertEqual(list(), self.consultation.get_orthographic_neighbors("vols"))
        self.assertEqual([("dummy", "dummy")], self.consultation.get_orthographic_neighbors("mummy"))
        self.assertEqual(9, len(self.folder.entries()))

    # -----------------------------------------------------------------------

    def test_pronunciation_neighbors(self):
        """Those of the mockup, with all their pronunciations; the dictionary has to contain the token."""
        with self.assertRaises(sppasKeyError):
            self.consultation.get_pronunciation_neighbors("val")
        self.assertEqual([("bol", "b-O-l"), ("vil", "v-i-l")], self.consultation.get_pronunciation_neighbors("Vol"))
        self.assertEqual(9, len(self.folder.entries()))

        # A filler has none.
        folder = FolderInMemory((("#", "sil"), ("a", "a"), ("eau", "o")))
        self.assertEqual(list(), swappModelConsultation(folder).get_pronunciation_neighbors("#"))

        folder = FolderInMemory((("les", "l-e"), ("les", "l-E"), ("des", "d-e"), ("des", "d-E"), ("des", "d-e-z")))
        self.assertEqual([("des", "d-e"), ("des", "d-E"), ("des", "d-e-z")],
                         swappModelConsultation(folder).get_pronunciation_neighbors("les"))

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
        self.folder = FolderInMemory((("@", "laugh"),) + self.ENTRIES)
        self.consultation = swappModelConsultation(self.folder)

    def tearDown(self):
        self.resources.stop()
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    @staticmethod
    def syllabify(consultation: swappModelConsultation, folder: FolderInMemory, language: str) -> list:
        """Syllabify the dictionary of a folder, and return its pronunciations with their syllables."""
        consultation.syllabify(language, ProgressInMemory())
        return consultation.get_syllabified(list(folder.read_dictionary()))

    # -----------------------------------------------------------------------

    def test_the_progress(self):
        """It says what is done, then goes up; a failure is its text, and the former syllables stay."""
        progress = ProgressInMemory()
        self.consultation.syllabify("fra", progress)
        self.assertEqual([MSG_SYLLABIFYING], progress.headers)
        self.assertEqual(sorted(set(progress.percents)), progress.percents)
        self.assertEqual(5, len(progress.percents))
        self.assertLess(progress.percents[-1], 100)
        self.assertEqual(list(), progress.messages)

        # It is not written for each token of a large dictionary.
        folder = FolderInMemory(tuple(("bol{:d}".format(i), "b-O-l") for i in range(1000)))
        progress = ProgressInMemory()
        swappModelConsultation(folder).syllabify("fra", progress)
        self.assertLess(len(progress.percents), 101)

        progress = ProgressInMemory()
        with mock.patch.object(self.folder, "write_syllables", side_effect=OSError):
            with self.assertRaises(OSError):
                self.consultation.syllabify("eng", progress)
        self.assertEqual([MSG_NOT_SYLLABIFIED], progress.messages)
        self.assertEqual("fra", self.folder.read_syllables()[1])

        progress = ProgressInMemory()
        with self.assertRaises(sppasValueError):
            self.consultation.syllabify("xxx", progress)
        self.assertEqual([MSG_NOT_SYLLABIFIED], progress.messages)

    # -----------------------------------------------------------------------

    def test_syllabify(self):
        """The table of the mockup; a filler has no syllable; the dictionary does not change."""
        self.assertTrue(self.consultation.can_syllabify())
        self.assertEqual(["eng", "fra"], sorted(self.consultation.get_syll_langlist()))
        expected = [
            ("@", "laugh", "", "", ""),
            ("bol", "b-O-l", "b-O-l", "P-V-L", "C-V-C"),
            ("petit", "p-@-t-i", "p-@.t-i", "P-V.P-V", "C-V.C-V"),
            ("petit", "p-t-i", "p-t-i", "P-P-V", "C-C-V"),
            ("vil", "v-i-l", "v-i-l", "F-V-L", "C-V-C"),
            ("vol", "v-O-l", "v-O-l", "F-V-L", "C-V-C")
        ]
        self.assertEqual(expected, self.syllabify(self.consultation, self.folder, "fra"))
        syllables, language = self.folder.read_syllables()
        self.assertEqual([[0, 1], [2, 3]], syllables["petit"]["p-@-t-i"])
        self.assertEqual("fra", language)
        self.assertEqual(5, len(self.folder.entries()))

    # -----------------------------------------------------------------------

    def test_the_rules_of_the_language_are_applied(self):
        """The ones of the file, and no vowel makes no syllable."""
        folder = FolderInMemory((("patrie", "p-a-t-R-i"), ("partie", "p-a-R-t-i"), ("pst", "p-s-t")))
        rows = self.syllabify(swappModelConsultation(folder), folder, "fra")
        self.assertEqual(["p-a-R.t-i", "p-a.t-R-i", ""], [row[2] for row in rows])

    # -----------------------------------------------------------------------

    def test_a_language_without_rules(self):
        """It is refused, and the syllables of the dictionary stay what they were."""
        with self.assertRaises(sppasValueError):
            self.consultation.syllabify("xxx", ProgressInMemory())
        self.assertEqual((dict(), ""), self.folder.read_syllables())

        self.consultation.syllabify("fra", ProgressInMemory())
        with self.assertRaises(sppasValueError):
            self.consultation.syllabify("xxx", ProgressInMemory())
        self.assertEqual("fra", self.folder.read_syllables()[1])

        # No rules at all, until the Setup app of SPPAS has been run.
        for name in ("syllConfig-fra.txt", "syllConfig-eng.txt"):
            os.remove(os.path.join(self.root, "syll", name))
        self.assertFalse(self.consultation.can_syllabify())
        with self.assertRaises(sppasValueError):
            self.consultation.get_distribution(1, UNIT_SYLLABLES)

    # -----------------------------------------------------------------------

    def test_another_language(self):
        """Its syllables take the place of the other ones, and its rules give the classes of the distribution."""
        folder = FolderInMemory((("bol", "b-O-l"),))
        consultation = swappModelConsultation(folder)
        consultation.syllabify("fra", ProgressInMemory())
        self.assertEqual([("P-V-L", 1)], consultation.get_distribution(1, UNIT_SYLLABLE_CLASSES))
        self.assertEqual([("bol", "b-O-l", "b-O-l", "P-V-N", "C-V-C")],
                         self.syllabify(consultation, folder, "eng"))
        self.assertEqual([("P-V-N", 1)], consultation.get_distribution(1, UNIT_SYLLABLE_CLASSES))

    # -----------------------------------------------------------------------

    def test_the_distributions(self):
        """The n-grams of syllables, of their classes and of their structures."""
        self.consultation.syllabify("fra", ProgressInMemory())
        self.assertEqual([("b-O-l", 1), ("p-@", 1), ("t-i", 1), ("p-t-i", 1), ("v-i-l", 1), ("v-O-l", 1)],
                         self.consultation.get_distribution(1, UNIT_SYLLABLES))
        self.assertEqual([("P-V", 2), ("F-V-L", 2), ("P-V-L", 1), ("P-P-V", 1)],
                         self.consultation.get_distribution(1, UNIT_SYLLABLE_CLASSES))
        self.assertEqual([("C-V-C", 3), ("C-V", 2), ("C-C-V", 1)],
                         self.consultation.get_distribution(1, UNIT_SYLLABLE_STRUCTURES))

        self.assertEqual([("p-@.t-i", 1)], self.consultation.get_distribution(2, UNIT_SYLLABLES))
        self.assertEqual([("P-V.P-V", 1)], self.consultation.get_distribution(2, UNIT_SYLLABLE_CLASSES))
        self.assertEqual([("C-V.C-V", 1)], self.consultation.get_distribution(2, UNIT_SYLLABLE_STRUCTURES))
        self.assertEqual(list(), self.consultation.get_distribution(3, UNIT_SYLLABLES))

    # -----------------------------------------------------------------------

    def test_every_pronunciation_has_to_be_syllabified(self):
        """Neither before the syllabification, nor when a part only was: the number of occurrences would be wrong."""
        with self.assertRaises(sppasKeyError):
            self.consultation.get_distribution(1, UNIT_SYLLABLES)

        self.consultation.syllabify("fra", ProgressInMemory())
        self.assertEqual(6, len(self.consultation.get_distribution(1, UNIT_SYLLABLES)))
        syllables, language = self.folder.read_syllables()
        syllables["petit"].pop("p-t-i")
        self.folder.write_syllables(syllables, language)
        with self.assertRaises(sppasKeyError):
            self.consultation.get_distribution(1, UNIT_SYLLABLES)

    # -----------------------------------------------------------------------

    def test_the_syllables_of_some_tokens(self):
        """They are the ones which were written; a pronunciation which was added since then has none."""
        with self.assertRaises(sppasKeyError):
            self.consultation.get_syllabified(["petit"])

        rows = self.syllabify(self.consultation, self.folder, "fra")
        self.assertEqual(rows[2:4], self.consultation.get_syllabified(["petit"]))

        self.folder.read_dictionary().add_pron("petit", "p-i")
        self.folder.read_dictionary().add_pron("pot", "p-O")
        self.assertEqual(rows[2:4] + [("petit", "p-i", "", "", ""), ("pot", "p-O", "", "", "")],
                         self.consultation.get_syllabified(["petit", "pot"]))

        # The rules which were applied are no longer there.
        os.remove(os.path.join(self.root, "syll", "syllConfig-fra.txt"))
        with self.assertRaises(sppasValueError):
            self.consultation.get_syllabified(["petit"])

    # -----------------------------------------------------------------------

    def test_the_facade(self):
        """It gives what the domain gives."""
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_model.swappModelFolder", return_value=self.folder):
            model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        self.assertTrue(model.can_syllabify())
        self.assertEqual(2, len(model.get_syll_langlist()))
        model.syllabify("fra", ProgressInMemory())
        self.assertEqual(6, len(model.get_syllabified(list(self.folder.read_dictionary()))))
        self.assertEqual([("bol", "b-O-l", "b-O-l", "P-V-L", "C-V-C")], model.get_syllabified(["bol"]))
        self.assertEqual([("p-@.t-i", 1)], model.get_distribution(2, UNIT_SYLLABLES))

# ---------------------------------------------------------------------------


class TestTailorphonVerification(unittest.TestCase):
    """The suspicious pronunciations."""

    def test_the_default_thresholds(self):
        """They are given as a copy: the ones of the user do not change them."""
        thresholds = swappModelVerification(None).get_default_thresholds()
        self.assertEqual({FEWER: 0.5, MORE: 1.4, FAR_MORE: 1.8}, thresholds)
        thresholds[FEWER] = 0.1
        self.assertEqual(0.5, swappModelVerification(None).get_default_thresholds()[FEWER])

    # -----------------------------------------------------------------------

    def test_suspicious(self):
        """Those of the mockup, and why; a pronunciation at a threshold is not suspicious, nor is a filler."""
        folder = FolderInMemory((("@", "a-b-c-d"), ("eaux", "o"), ("eaux", "o-z"), ("ok", "o-k-e"), ("ok", "o-k"),
                                 ("y", "i-g-R-E-k"), ("abcde", "a-b-c-d-e-f-g"), ("fghij", "a-b-c-d-e-f-g-h-i")))
        expected = [
            ("eaux", "o", 1, 4, FEWER),
            ("fghij", "a-b-c-d-e-f-g-h-i", 9, 5, MORE),
            ("ok", "o-k-e", 3, 2, MORE),
            ("y", "i-g-R-E-k", 5, 1, FAR_MORE)
        ]
        verification = swappModelVerification(folder)
        self.assertEqual(expected, verification.get_suspicious_pronunciations(DEFAULT_THRESHOLDS))
        self.assertEqual(6, len(folder.entries()))

        # The user adjusts the thresholds.
        self.assertEqual([("y", "i-g-R-E-k", 5, 1, MORE)],
                         verification.get_suspicious_pronunciations({FEWER: 0.1, MORE: 2., FAR_MORE: 6.}))

# ---------------------------------------------------------------------------


class TestTailorphonFacade(unittest.TestCase):
    """The treatments which are written, asked for as the controller does."""

    def test_the_facade_gives_what_the_domains_find(self):
        """Each one works on the whole dictionary, whatever the previous one found."""
        folder = FolderInMemory(TestTailorphonConsultation.ENTRIES)
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_model.swappModelFolder", return_value=folder):
            model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")

        self.assertEqual(2, len(model.get_minimal_pairs()))
        self.assertEqual(list(), model.get_homophones())
        self.assertEqual(2, len(model.get_pronunciation_neighbors("vol")))
        self.assertEqual([("vol", "v-O-l")], model.look_up("vol"))
        self.assertEqual(6, len(model.get_distribution(3, UNIT_PHONEMES)))
        self.assertEqual(2, len(model.get_orthographic_neighbors("vol")))
        self.assertEqual(list(), model.get_suspicious_pronunciations(DEFAULT_THRESHOLDS))
        self.assertEqual(DEFAULT_THRESHOLDS, model.get_default_thresholds())
        self.assertEqual([UNIT_PHONEMES, UNIT_SYLLABLES, UNIT_SYLLABLE_CLASSES, UNIT_SYLLABLE_STRUCTURES],
                         model.get_units())

    # -----------------------------------------------------------------------

    def test_a_long_process(self):
        """It says what it does, writes what it found, and says why it failed."""
        folder = FolderInMemory(TestTailorphonConsultation.ENTRIES)
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_model.swappModelFolder", return_value=folder):
            model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")

        for task, given, found in ((TASK_DISTRIBUTION, {"n": 3, "unit": UNIT_PHONEMES}, 6),
                                   (TASK_HOMOPHONES, dict(), 0),
                                   (TASK_MINIMAL_PAIRS, {"limit": 2}, 2),
                                   (TASK_ORTHOGRAPHIC_NEIGHBORS, {"token": "vol"}, 2),
                                   (TASK_PRONUNCIATION_NEIGHBORS, {"token": "vol"}, 2),
                                   (TASK_SUSPICIOUS, DEFAULT_THRESHOLDS, 0)):
            progress = ProgressInMemory()
            model.perform(task, given, progress)
            self.assertGreater(len(progress.headers[0]), 0)
            self.assertEqual(sorted(progress.percents), progress.percents)
            self.assertGreater(len(progress.percents), 1)
            self.assertEqual(list(), progress.messages)
            self.assertEqual((task, given), model.read_result()[:2])
            self.assertEqual(found, len(model.read_result()[2]))

        # Above the limit, the minimal pairs are only counted: they are not asked for.
        progress = ProgressInMemory()
        with mock.patch.object(swappModelConsultation, "get_minimal_pairs", side_effect=AssertionError):
            model.perform(TASK_MINIMAL_PAIRS, {"limit": 1}, progress)
        self.assertEqual(list(), progress.messages)
        self.assertEqual((TASK_MINIMAL_PAIRS, {"limit": 1}, {"pairs": 2, "size": len(PAIRS_CSV)}), model.read_result())

        # A token which is looked up is a result too.
        self.assertEqual([("vol", "v-O-l")], model.look_up("vol"))
        self.assertEqual((TASK_LOOK_UP, {"token": "vol"}, [["vol", "v-O-l"]]), model.read_result())

        # The former result stays when nothing is found, and why is said.
        for error, expected in ((sppasKeyError("a", "b"), 'The dictionary does not contain "xxx".'),
                                (OSError, MSG_NOT_READ), (sppasValueError("a", "b"), MSG_NO_RULES)):
            progress = ProgressInMemory()
            with mock.patch.object(swappModelConsultation, "get_pronunciation_neighbors", side_effect=error):
                model.perform(TASK_PRONUNCIATION_NEIGHBORS, {"token": "xxx"}, progress)
            self.assertEqual([expected], progress.messages)
        progress = ProgressInMemory()
        with mock.patch.object(folder, "write_result", side_effect=OSError):
            model.perform(TASK_HOMOPHONES, dict(), progress)
        self.assertEqual([MSG_NOT_PERFORMED], progress.messages)
        self.assertEqual(TASK_LOOK_UP, model.read_result()[0])

    # -----------------------------------------------------------------------

    def test_whether_the_dictionary_is_syllabified(self):
        """Every pronunciation of every token has its syllables; the fillers are not looked at."""
        folder = FolderInMemory(TestTailorphonConsultation.FILLERS + TestTailorphonConsultation.ENTRIES)
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_model.swappModelFolder", return_value=folder):
            model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        self.assertFalse(model.is_syllabified())

        syllables = {"bol": {"b-O-l": [[0, 2]]}, "petit": {"p-@-t-i": [[0, 1], [2, 3]]},
                     "vil": {"v-i-l": [[0, 2]]}, "vol": {"v-O-l": [[0, 2]]}}
        folder.write_syllables(syllables, "fra")
        self.assertFalse(model.is_syllabified())
        syllables["petit"]["p-t-i"] = [[0, 2]]
        folder.write_syllables(syllables, "fra")
        self.assertTrue(model.is_syllabified())

        # A pronunciation which was added since then has no syllable.
        folder.read_dictionary().add_pron("vil", "v-i")
        self.assertFalse(model.is_syllabified())

# ---------------------------------------------------------------------------


class TestTailorphonModification(unittest.TestCase):
    """What the user adds, changes, removes and restores, in the folder of the session."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="test_tailorphon_")
        self.temporary = mock.patch.object(tempfile, "tempdir", self.root)
        self.temporary.start()
        self.folder = swappModelFolder("")
        self.folder.make()
        dictionary = sppasDictPron()
        for token, pronunciation in TestTailorphonConsultation.FILLERS + TestTailorphonConsultation.ENTRIES:
            dictionary.add_pron(token, pronunciation)
        self.folder.write_dictionary(dictionary, "/a/fra.dict", True, "fra", "")
        self.modification = swappModelModification(self.folder)

    def tearDown(self):
        self.temporary.stop()
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    def read(self) -> sppasDictPron:
        """Return the dictionary of the file, as another request reads it, which is the one of this request too."""
        dictionary = swappModelFolder(self.folder.make()).read_dictionary()
        kept = self.folder.read_dictionary()
        self.assertEqual([(token, dictionary.get(token)) for token in dictionary],
                         [(token, kept.get(token)) for token in kept])

        return dictionary

    # -----------------------------------------------------------------------

    def assert_unchanged(self, operation, given: tuple, error) -> None:
        """Assert that an operation is refused, and that it writes nothing."""
        before = list(self.read())
        history = self.folder.read_history()
        state = self.folder.read_state()
        with self.assertRaises(error):
            operation(*given)
        self.assertEqual(before, list(self.read()))
        self.assertEqual(history, self.folder.read_history())
        self.assertEqual(state, self.folder.read_state())

    # -----------------------------------------------------------------------

    def test_add_token(self):
        """The token with its pronunciations, whatever separates the phonemes; what is empty is ignored."""
        self.assertEqual(["", "p-o", ""], self.modification.add_token(" Pot ", ["p-o", "", " p  O t ", "p o", " - "]))
        self.assertEqual("p-o|p-O-t", self.read().get("pot"))
        self.assertEqual(("/a/fra.dict", False, "fra", ""), self.folder.read_state())
        self.assertEqual(list(), self.folder.read_history())

        # A phoneme the dictionary does not have, and a token of several words.
        self.assertEqual(list(), self.modification.add_token("pomme de terre", ["p-O-m-d-@-t-E-R"]))
        self.assertEqual("p-O-m-d-@-t-E-R", self.read().get("pomme de terre"))

        for given in (("petit", ["p-t-i"]), ("PETIT", ["p-t-i"]), ("", ["p"]), ("sou", list()), ("sou", ["", " - "]),
                      ("sou", ["s-u|s"]), ("sou", ["s.u"]),
                      ("s(ou", ["s-u"]), ("s[ou", ["s-u"]), ("s]ou", ["s-u"])):
            self.assert_unchanged(self.modification.add_token, given, swappRefusedModification)

    # -----------------------------------------------------------------------

    def test_a_token_is_read_again_as_it_was_written(self):
        """What is not refused is held by the file of the dictionary as the user wrote it."""
        for token in ("a)b", "l'été", "a-b", "a|b", "2", "a{b", "œuf", "a:b", "@home"):
            self.modification.add_token(token, ["a-b", "b-{-@"])
            self.assertEqual("a-b|b-{-@", self.read().get(token))
        self.assertEqual(18, len(self.read()))

    # -----------------------------------------------------------------------

    def test_remove_token(self):
        """It goes into the history with its pronunciations."""
        self.modification.remove_token("Petit")
        self.assertNotIn("petit", self.read())
        self.assertEqual([("petit", ["p-@-t-i", "p-t-i"])], self.folder.read_history())
        self.assertFalse(self.folder.read_state()[1])

        self.assert_unchanged(self.modification.remove_token, ("petit",), sppasKeyError)
        self.assert_unchanged(self.modification.remove_token, (" ",), swappRefusedModification)

    # -----------------------------------------------------------------------

    def test_add_pronunciation(self):
        """To a token the dictionary contains, and which does not have it."""
        self.modification.add_pronunciation("Vol", "v o l")
        self.assertEqual("v-O-l|v-o-l", self.read().get("vol"))
        self.assertFalse(self.folder.read_state()[1])

        self.assert_unchanged(self.modification.add_pronunciation, ("vol", "v-O-l"), swappRefusedModification)
        for refused in ("", "v-o.l", "v-o|l"):
            self.assert_unchanged(self.modification.add_pronunciation, ("vol", refused), swappRefusedModification)
        self.assert_unchanged(self.modification.add_pronunciation, ("pot", "p-o"), sppasKeyError)

    # -----------------------------------------------------------------------

    def test_change_pronunciation(self):
        """The new one stands at the place of the former one, and nothing goes into the history."""
        self.assertEqual(("petit", "p-@-t-i", "p-@-t-i-t"),
                         self.modification.change_pronunciation("Petit", "p-@-t-i", "p @ t i t"))
        self.assertEqual("p-@-t-i-t|p-t-i", self.read().get("petit"))
        self.assertFalse(self.folder.read_state()[1])
        self.assertEqual(list(), self.folder.read_history())

        for given in (("petit", "p-@-t-i", "p"), ("petit", "p-t-i", "p-@-t-i-t"), ("petit", "p-t-i", "p-t-i"),
                      ("petit", "p-t-i", ""), ("petit", "p-t-i", "p-@.t-i"), ("petit", "p-t-i", "p-@|t-i"),
                      ("petit", "", "p")):
            self.assert_unchanged(self.modification.change_pronunciation, given, swappRefusedModification)
        self.assert_unchanged(self.modification.change_pronunciation, ("pot", "p-o", "p-O"), sppasKeyError)

    # -----------------------------------------------------------------------

    def test_remove_pronunciation(self):
        """The history holds the token as it was; it is removed with its last pronunciation."""
        self.modification.remove_pronunciation("petit", "p-t-i")
        self.assertEqual("p-@-t-i", self.read().get("petit"))
        self.modification.remove_pronunciation("petit", "p-@-t-i")
        self.assertNotIn("petit", self.read())
        self.assertEqual([("petit", ["p-@-t-i", "p-t-i"]), ("petit", ["p-@-t-i"])], self.folder.read_history())

        self.assert_unchanged(self.modification.remove_pronunciation, ("vol", "v-o-l"), swappRefusedModification)
        self.assert_unchanged(self.modification.remove_pronunciation, ("vol", ""), swappRefusedModification)
        self.assert_unchanged(self.modification.remove_pronunciation, ("petit", "p-t-i"), sppasKeyError)

    # -----------------------------------------------------------------------

    def test_restore(self):
        """The token as it was, and with no other pronunciation; it is no more in the history."""
        self.modification.remove_token("petit")
        self.modification.remove_token("vil")
        self.modification.add_token("petit", ["p-e-t-i"])
        for rank in (0, 3):
            self.assert_unchanged(self.modification.restore, (rank,), IndexRangeException)

        self.assertEqual(["petit"], self.modification.restore(1))
        self.assertEqual("p-@-t-i|p-t-i", self.read().get("petit"))
        self.assertEqual([("vil", ["v-i-l"])], self.folder.read_history())
        self.modification.restore(1)
        self.assertEqual("v-i-l", self.read().get("vil"))
        self.assertEqual(list(), self.folder.read_history())
        self.assertFalse(self.folder.read_state()[1])

    # -----------------------------------------------------------------------

    def test_a_filler_is_an_entry_like_any_other_one(self):
        """The user adds, changes, removes and restores it."""
        for filler, pronunciation in TestTailorphonConsultation.FILLERS:
            self.modification.add_pronunciation(filler, "a-b")
            self.assertEqual((filler, pronunciation, "s-p"),
                             self.modification.change_pronunciation(filler, pronunciation, "s-p"))
            self.modification.remove_pronunciation(filler, "s-p")
            self.assertEqual("a-b", self.read().get(filler))
            self.modification.remove_token(filler)
            self.assertNotIn(filler, self.read())

            # The history holds it twice: with its two pronunciations, then with the last one.
            self.modification.restore(1)
            self.assertEqual("s-p|a-b", self.read().get(filler))
            self.modification.remove_token(filler)
            self.modification.add_token(filler, [pronunciation])
            self.assertEqual(pronunciation, self.read().get(filler))
            while len(self.folder.read_history()) > 0:
                self.modification.restore(1)

    # -----------------------------------------------------------------------

    def test_the_phonemes_of_the_dictionary(self):
        """Each one once, and not what a filler is represented by."""
        self.assertEqual(["@", "b", "i", "l", "O", "p", "t", "v"],
                         swappModelConsultation(self.folder).get_dictionary_phonemes())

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
        self.assertEqual([("petit", ["p-@-t-i", "p-t-i"]), ("vil", ["v-i-l"]), ("petit", ["p-@-t-i"])],
                         history.get_removed())
        self.assertEqual(("petit", ["p-@-t-i", "p-t-i"]), history.take(1))
        self.assertEqual(("petit", ["p-@-t-i"]), history.take(2))
        self.assertEqual(("vil", ["v-i-l"]), history.take(1))
        with self.assertRaises(IndexRangeException):
            history.take(1)
        self.assertEqual(list(), history.get_removed())

    # -----------------------------------------------------------------------

    def test_its_size(self):
        """The oldest token is forgotten when it is full."""
        history = swappHistory()
        for i in range(HISTORY_SIZE + 1):
            history.put("token{:d}".format(i), ["t"])
        with self.assertRaises(IndexRangeException):
            history.take(HISTORY_SIZE + 1)
        self.assertEqual("token{:d}".format(HISTORY_SIZE), history.take(HISTORY_SIZE)[0])
        self.assertEqual("token1", history.take(1)[0])

# ---------------------------------------------------------------------------


class TestTailorphonRecord(unittest.TestCase):
    """What one request holds."""

    def test_a_new_record_holds_nothing(self):
        """No dictionary, no task, no process."""
        record = swappTailorphonRecord()
        self.assertFalse(record.is_open())
        self.assertEqual("", record.get_task())
        self.assertEqual("", record.get_process())

    # -----------------------------------------------------------------------

    def test_the_task_is_read(self):
        """It is the value of event_bake, empty when there is none."""
        record = swappTailorphonRecord()
        with self.assertRaises(sppasTypeError):
            record.parse("event_bake")

        record.parse({"event_bake": "anything"})
        self.assertEqual("anything", record.get_task())
        record.parse({"event_bake": 1})
        self.assertEqual("", record.get_task())
        record.parse(dict())
        self.assertEqual("", record.get_task())

    # -----------------------------------------------------------------------

    def test_what_the_page_is_to_transmit(self):
        """Whether a dictionary is open, and the process, when there is one; what it gives is read again."""
        record = swappTailorphonRecord()
        self.assertEqual(dict(), record.serialize())

        record.parse({FIELD_DICTIONARY: 1, PROCESS_FIELD: None, FIELD_OPEN_LANGUAGE: list()})
        self.assertEqual(dict(), record.serialize())
        self.assertEqual("", record.get_language())

        record.set_open(True)
        record.set_process("process")
        self.assertEqual({FIELD_DICTIONARY: DICTIONARY_OPEN, PROCESS_FIELD: "process"}, record.serialize())

        transmitted = record.serialize()
        transmitted[FIELD_OPEN_LANGUAGE] = "fra"
        record = swappTailorphonRecord()
        record.parse(transmitted)
        self.assertTrue(record.is_open())
        self.assertEqual("process", record.get_process())
        self.assertEqual("fra", record.get_language())

    # -----------------------------------------------------------------------

    def test_what_an_action_is_given(self):
        """The task is the value of event_name when there is no event_bake; what is not a number is refused."""
        record = swappTailorphonRecord()
        record.parse({"event_name": TASK_LOOK_UP, FIELD_TOKEN: "vol", FIELD_N: "3", FIELD_UNIT: UNIT_SYLLABLES,
                      FIELD_THRESHOLDS[FEWER]: "0.5", FIELD_THRESHOLDS[MORE]: "2", FIELD_THRESHOLDS[FAR_MORE]: "2.5"})
        self.assertEqual(TASK_LOOK_UP, record.get_task())
        self.assertEqual("vol", record.get_token())
        self.assertEqual(3, record.get_n())
        self.assertEqual(UNIT_SYLLABLES, record.get_unit())
        self.assertEqual({FEWER: 0.5, MORE: 2., FAR_MORE: 2.5}, record.get_thresholds())

        record.parse({"event_name": TASK_LOOK_UP, FIELD_N: "1.5", FIELD_THRESHOLDS[FEWER]: "0.5",
                      FIELD_THRESHOLDS[MORE]: ""})
        self.assertEqual("", record.get_token())
        self.assertEqual(0, record.get_n())
        self.assertEqual(dict(), record.get_thresholds())

    # -----------------------------------------------------------------------

    def test_what_a_change_is_given(self):
        """A token and its pronunciations, whose number ends the name of their field, or a rank."""
        record = swappTailorphonRecord()
        record.parse({"event_bake": TASK_ADD_TOKEN, FIELD_TOKEN: "pot", FIELD_PRONUNCIATIONS.format(1): "p-o",
                      FIELD_PRONUNCIATIONS.format(2): "", FIELD_PRONUNCIATIONS.format(3): "p-O-t",
                      FIELD_PRONUNCIATIONS.format(5): "p"})
        self.assertEqual(["p-o", "", "p-O-t"], record.get_pronunciations())
        self.assertEqual("", record.get_pronunciation())
        self.assertEqual(0, record.get_rank())

        record.parse({"event_name": TASK_CHANGE_PRONUNCIATION, FIELD_PRONUNCIATION: "p-o",
                      FIELD_NEW_PRONUNCIATION: "p-O", FIELD_RANK: "2"})
        self.assertEqual(list(), record.get_pronunciations())
        self.assertEqual(("p-o", "p-O", 2),
                         (record.get_pronunciation(), record.get_new_pronunciation(), record.get_rank()))

    # -----------------------------------------------------------------------

    def test_the_language_is_the_one_of_the_task(self):
        """The page transmits the field of each action: the one of the task is read."""
        record = swappTailorphonRecord()
        transmitted = {FIELD_OPEN_LANGUAGE: "eng", FIELD_IMPORT_LANGUAGE: "fra", "event_bake": TASK_TAILOR}
        record.parse(transmitted)
        self.assertEqual("eng", record.get_language())
        transmitted["event_bake"] = TASK_TAILOR_FILE
        record.parse(transmitted)
        self.assertEqual("fra", record.get_language())
        transmitted[FIELD_RULES_LANGUAGE] = "ita"
        transmitted["event_bake"] = TASK_SYLLABIFY
        record.parse(transmitted)
        self.assertEqual("ita", record.get_language())

    # -----------------------------------------------------------------------

    def test_what_the_table_shows(self):
        """The task which gave it is transmitted from a page to the next one, with the answer to a question too."""
        record = swappTailorphonRecord()
        self.assertEqual("", record.get_shown_task())
        self.assertNotIn(FIELD_SHOWN_TASK, record.serialize())
        record.set_shown_task(TASK_SYLLABIFY)
        carried = record.serialize()
        self.assertEqual({FIELD_SHOWN_TASK: TASK_SYLLABIFY}, carried)
        for answer in ("", ANSWER_YES):
            carried[FIELD_ANSWER] = answer
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual(TASK_SYLLABIFY, record.get_shown_task())

    # -----------------------------------------------------------------------

    def test_a_new_language(self):
        """Its code is read when it is the choice, and the language of SPPAS otherwise."""
        record = swappTailorphonRecord()
        transmitted = {FIELD_IMPORT_CHOICE: LANGUAGE_NEW, FIELD_IMPORT_LANGUAGE: "fra",
                       FIELD_IMPORT_CODE: " gal ", "event_bake": TASK_TAILOR_FILE}
        record.parse(transmitted)
        self.assertEqual((True, "", "gal"), (record.is_new_language(), record.get_language(), record.get_code()))

        transmitted[FIELD_IMPORT_CHOICE] = LANGUAGE_OF_SPPAS
        record.parse(transmitted)
        self.assertEqual((False, "fra", ""), (record.is_new_language(), record.get_language(), record.get_code()))

        # It is the choice of the action to import a dictionary only.
        transmitted[FIELD_IMPORT_CHOICE] = LANGUAGE_NEW
        transmitted[FIELD_OPEN_LANGUAGE] = "eng"
        transmitted["event_bake"] = TASK_TAILOR
        record.parse(transmitted)
        self.assertEqual((False, "eng", ""), (record.is_new_language(), record.get_language(), record.get_code()))

    # -----------------------------------------------------------------------

    def test_a_question_carries_a_new_language(self):
        """Its code is given again with the answer, even if it is missing."""
        for code in ("gal", ""):
            record = swappTailorphonRecord()
            record.parse({FIELD_IMPORT_CHOICE: LANGUAGE_NEW, FIELD_IMPORT_CODE: code, "event_bake": TASK_TAILOR_FILE})
            record.show("question", "Is it replaced?")
            carried = record.serialize()
            self.assertEqual({FIELD_ASKING_TASK: TASK_TAILOR_FILE, FIELD_CARRIED_LANGUAGE: "",
                              FIELD_CARRIED_CODE: code}, carried)
            carried[FIELD_ANSWER] = ANSWER_YES
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual((True, "", code), (record.is_new_language(), record.get_language(), record.get_code()))

    # -----------------------------------------------------------------------

    def test_the_answer_to_a_question(self):
        """The task which asked it is asked again, with what it carried; without an answer, it is not."""
        record = swappTailorphonRecord()
        record.parse({FIELD_IMPORT_LANGUAGE: "fra", "event_bake": TASK_TAILOR_FILE})
        self.assertEqual("", record.get_answer())
        self.assertEqual(dict(), record.serialize())
        record.show("question", "Is it replaced?")
        carried = record.serialize()
        self.assertEqual({FIELD_ASKING_TASK: TASK_TAILOR_FILE, FIELD_CARRIED_LANGUAGE: "fra"}, carried)

        carried[FIELD_IMPORT_LANGUAGE] = "eng"
        for answer in (ANSWER_YES, ANSWER_NO):
            carried[FIELD_ANSWER] = answer
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual(answer, record.get_answer())
            self.assertEqual(TASK_TAILOR_FILE, record.get_task())
            self.assertEqual("fra", record.get_language())

        for answer in ("", "anything"):
            carried[FIELD_ANSWER] = answer
            carried["event_bake"] = TASK_OPEN
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual("", record.get_answer())
            self.assertEqual(TASK_OPEN, record.get_task())

# ---------------------------------------------------------------------------


class TestTailorphonViewController(unittest.TestCase):
    """The view, its parts, and the controller."""

    def setUp(self):
        # The head is the one the response of swapp gives the tree it creates.
        self.tree = HTMLTree("test_tailorphon")
        self.tree.head = swappHeadNode(self.tree.identifier, title="Tailorphon")
        self.view = swappTailorphonView(self.tree)

    # -----------------------------------------------------------------------

    def test_the_view_is_given_a_record(self):
        """Anything else is refused."""
        with self.assertRaises(TypeError):
            self.view.populate_tree_content(dict())
        self.view.populate_tree_content(swappTailorphonRecord())

    # -----------------------------------------------------------------------

    def test_the_parts_of_the_page_are_not_written_yet(self):
        """The parts of the actions which are not written yet are not built."""
        parent = self.tree.body_main.identifier
        for part in (swappCriterionLine, swappColumnChooser):
            with self.assertRaises(NotImplementedError):
                part(parent)
        with self.assertRaises(NotImplementedError):
            swappActionForm(parent, TASK_EXTRACT, dict())

    # -----------------------------------------------------------------------

    def test_the_actions_on_the_dictionary(self):
        """One button per domain, which shows its actions; one which is not relevant is disabled."""
        parent = self.tree.body_main.identifier
        bar = swappActionBar(parent, [TASK_LOOK_UP, TASK_HOMOPHONES], "", False).serialize()
        self.assertTrue(bar.strip().startswith(
            '<section id="{}" aria-label="Actions on the dictionary" hidden>'.format(ID_ACTION_BAR)))
        self.assertEqual(6, len(DOMAINS))
        actions = 0
        for domain in DOMAINS:
            actions += len(DOMAINS[domain])
            identifier = ID_ACTION_BAR + "_" + domain
            self.assertIn('<button type="button" aria-expanded="false" aria-controls="{}">'.format(identifier), bar)
            self.assertIn('<section id="{}" aria-label='.format(identifier), bar)
        self.assertEqual(7, bar.count(" hidden>"))
        self.assertEqual(actions + 6, bar.count("<button"))
        self.assertEqual(actions - 2, bar.count(" disabled>"))

        # An action which is given something asks for its form; another one is done. The page stays the same.
        button = '<button type="submit" form="{}" name="{}" value="{}">'
        self.assertIn(button.format(ID_FORM, "event_name", TASKS_WITH_FORM[TASK_LOOK_UP]), bar)
        self.assertIn(button.format(ID_FORM, "event_name", TASK_HOMOPHONES), bar)

        # The actions of the domain of the one the user asked for stay shown.
        bar = swappActionBar(parent, list(), "verification", True).serialize()
        self.assertEqual(5, bar.count(" hidden>"))
        self.assertEqual(1, bar.count('aria-expanded="true"'))
        self.assertIn('aria-expanded="true" aria-controls="{}_verification"'.format(ID_ACTION_BAR), bar)
        self.assertIn('<section id="{}_verification" aria-label="Verification">'.format(ID_ACTION_BAR), bar)

    # -----------------------------------------------------------------------

    def test_the_form_of_an_action(self):
        """What the action is given, and its button; every field belongs to the form."""
        parent = self.tree.body_main.identifier
        for task in (TASK_LOOK_UP, TASK_ORTHOGRAPHIC_NEIGHBORS, TASK_PRONUNCIATION_NEIGHBORS):
            form = swappActionForm(parent, task, dict()).serialize()
            self.assertTrue(form.strip().startswith('<fieldset id="{}">'.format(ID_ACTION_FORM)))
            self.assertIn('<label for="{}">'.format(FIELD_TOKEN), form)
            self.assertEqual({FIELD_TOKEN: "", "event_name": task},
                             swappPageFields(form).submitted("event_name", task))

        units = [UNIT_PHONEMES, UNIT_SYLLABLES]
        form = swappActionForm(parent, TASK_DISTRIBUTION,
                               {"units": units, "relevant_units": [UNIT_PHONEMES]}).serialize()
        self.assertEqual({FIELD_N: "2", FIELD_UNIT: UNIT_PHONEMES, "event_name": TASK_DISTRIBUTION},
                         swappPageFields(form).submitted("event_name", TASK_DISTRIBUTION))
        self.assertIn('<option value="phonemes">', form)
        self.assertIn('<option value="syllables" disabled>', form)

        form = swappActionForm(parent, TASK_SUSPICIOUS, {"thresholds": DEFAULT_THRESHOLDS}).serialize()
        self.assertEqual({FIELD_THRESHOLDS[FEWER]: "0.5", FIELD_THRESHOLDS[MORE]: "1.4",
                          FIELD_THRESHOLDS[FAR_MORE]: "1.8", "event_name": TASK_SUSPICIOUS},
                         swappPageFields(form).submitted("event_name", TASK_SUSPICIOUS))

    # -----------------------------------------------------------------------

    def test_the_form_to_syllabify(self):
        """The languages, in the given order, the one which is chosen, and the button."""
        parent = self.tree.body_main.identifier
        form = swappActionForm(parent, TASK_SYLLABIFY, {"languages": ["fra", "eng"], "language": "eng"}).serialize()
        self.assertIn('<label for="{}">'.format(FIELD_RULES_LANGUAGE), form)
        self.assertLess(form.index('<option value="fra">'), form.index('<option value="eng" selected>'))
        self.assertIn('name="event_name" value="{}"'.format(TASK_SYLLABIFY), form)
        self.assertNotIn("event_bake", form)

    # -----------------------------------------------------------------------

    def test_the_form_of_a_change(self):
        """What the user wrote, one key per phoneme, and the pronunciations of the token."""
        parent = self.tree.body_main.identifier
        proposed = {"token": 'l"a', "pronunciation": "b-{", "new": "p", "pronunciations": ["a-b", ""],
                    "variants": ["a", "b-{"], "phonemes": ["a", '"', "{"]}
        form = swappActionForm(parent, TASK_ADD_TOKEN, proposed).serialize()
        self.assertEqual({FIELD_TOKEN: 'l"a', FIELD_PRONUNCIATIONS.format(1): "a-b",
                          FIELD_PRONUNCIATIONS.format(2): "", "event_name": TASK_ADD_TOKEN},
                         swappPageFields(form).submitted("event_name", TASK_ADD_TOKEN))
        self.assertEqual(2, form.count('class="wexa-key-piano"'))
        self.assertEqual(6, form.count('class="wexa-key-piano-key"'))
        self.assertIn('data-target="{}" data-key-sep="-"'.format(FIELD_PRONUNCIATIONS.format(2)), form)
        self.assertIn('class="wexa-key-piano-key" value="&quot;"', form)
        self.assertIn('type="button" data-asks="{}"'.format(TASKS_WITH_NEXT_FORM[TASK_ADD_TOKEN]), form)

        form = swappActionForm(parent, TASK_ADD_PRONUNCIATION, proposed).serialize()
        self.assertEqual({FIELD_TOKEN: 'l"a', FIELD_PRONUNCIATION: "b-{", "event_name": TASK_ADD_PRONUNCIATION},
                         swappPageFields(form).submitted("event_name", TASK_ADD_PRONUNCIATION))
        self.assertNotIn("data-asks", form)

        form = swappActionForm(parent, TASK_CHANGE_PRONUNCIATION, proposed).serialize()
        self.assertEqual({FIELD_TOKEN: 'l"a', FIELD_PRONUNCIATION: "b-{", FIELD_NEW_PRONUNCIATION: "p",
                          "event_name": TASK_CHANGE_PRONUNCIATION},
                         swappPageFields(form).submitted("event_name", TASK_CHANGE_PRONUNCIATION))
        self.assertIn('data-asks="{}"'.format(TASKS_WITH_NEXT_FORM[TASK_CHANGE_PRONUNCIATION]), form)

        form = swappActionForm(parent, TASK_REMOVE_PRONUNCIATION, proposed).serialize()
        self.assertEqual(2, form.count("<option"))
        self.assertNotIn("wexa-key-piano", form)

        removed = [("vil", ["v-i-l"]), ("petit", ["p-@-t-i", "p-t-i"])]
        form = swappActionForm(parent, TASK_RESTORE, {"removed": removed}).serialize()
        self.assertEqual({FIELD_RANK: "1", "event_name": TASK_RESTORE},
                         swappPageFields(form).submitted("event_name", TASK_RESTORE))
        self.assertIn('<tr><th scope="row">petit</th><td>p-t-i</td><td>2</td></tr>', form)
        self.assertIn("petit (rank 2)", form)
        self.assertNotIn(" disabled", form)

        # There is nothing to restore: the button is disabled.
        form = swappActionForm(parent, TASK_RESTORE, {"removed": list()}).serialize()
        button = form[form.index("<button"):]
        self.assertTrue(button[:button.index(">")].endswith(" disabled"))

        # There is no key while the dictionary has no phoneme.
        field = swappPronunciationField(parent, "name", "Pronunciation", "", list()).serialize()
        self.assertNotIn("wexa-key-piano", field)

    # -----------------------------------------------------------------------

    def test_the_dialog_of_a_result(self):
        """The summary names it; then the table, or that nothing was found, or how many are too many."""
        parent = self.tree.body_main.identifier
        columns = ("Token", "Pronunciation")
        dialog = swappResultDialog(parent, TASK_LOOK_UP, {"token": "<b>"}, columns, [("<b>", "b-e")], 1,
                                    True, True).serialize()
        self.assertTrue(dialog.strip().startswith('<dialog id="{}" class="hidden-alert"'.format(ID_RESULT_DIALOG)))
        self.assertIn('aria-labelledby="{}_h"'.format(ID_RESULT_DIALOG), dialog)
        self.assertIn('<h2 id="{}_h">'.format(ID_RESULT_DIALOG), dialog)
        self.assertIn("Look up a token: &lt;b&gt;", dialog)
        self.assertIn('<tr><th scope="row">&lt;b&gt;</th><td>b-e</td></tr>', dialog)

        dialog = swappResultDialog(parent, TASK_LOOK_UP, {"token": "<b>"}, columns, list(), 0, True, True).serialize()
        self.assertIn("The dictionary does not contain &quot;&lt;b&gt;&quot;.", dialog)
        self.assertNotIn("<table", dialog)

        dialog = swappResultDialog(parent, TASK_DISTRIBUTION, {"n": 3, "unit": UNIT_PHONEMES}, columns, list(),
                                   0, True, True).serialize()
        self.assertIn("Compute a distribution: n = 3, phonemes", dialog)
        self.assertIn("Nothing was found.", dialog)

        dialog = swappResultDialog(parent, TASK_MINIMAL_PAIRS, {"limit": 300}, columns, list(), 301, True,
                                   True).serialize()
        self.assertIn("Find the minimal pairs", dialog)
        self.assertIn("301 minimal pairs were found.", dialog)
        self.assertNotIn("<table", dialog)
        self.assertNotIn(MSG_TOO_LARGE, dialog)

    # -----------------------------------------------------------------------

    def test_the_dialog_of_a_result_saves_it(self):
        """It transmits what found it, the path if the user gives one, and the name; too large, it says why not."""
        parent = self.tree.body_main.identifier
        columns = ("Token", "Pronunciation")
        for task, given, expected in ((TASK_LOOK_UP, {"token": '"b'}, {"tailorphon_result_token": '"b'}),
                                      (TASK_DISTRIBUTION, {"n": 3, "unit": UNIT_PHONEMES},
                                       {"tailorphon_result_n": "3", "tailorphon_result_unit": UNIT_PHONEMES}),
                                      (TASK_MINIMAL_PAIRS, {"limit": 1}, dict()),
                                      (TASK_SUSPICIOUS, {FEWER: 0.5, MORE: 1.4, FAR_MORE: 1.8},
                                       {"tailorphon_result_fewer": "0.5", "tailorphon_result_more": "1.4",
                                        "tailorphon_result_far_more": "1.8"})):
            dialog = swappResultDialog(parent, task, given, columns, list(), 0, True, True).serialize()
            transmitted = swappPageFields(dialog).submitted("event_name", TASK_SAVE_RESULT)
            expected.update({FIELD_RESULT_TASK: task, FIELD_PATH: "", FIELD_NAME: "", "event_name": TASK_SAVE_RESULT})
            self.assertEqual(expected, transmitted)
            record = swappTailorphonRecord()
            record.parse(transmitted)
            self.assertEqual(task, record.get_result_task())
            self.assertEqual(given.get("token", ""), record.get_token())
            self.assertEqual(given.get("n", 0), record.get_n())
            self.assertEqual(given.get("unit", ""), record.get_unit())

        dialog = swappResultDialog(parent, TASK_MINIMAL_PAIRS, {"limit": 1}, columns, list(), 2, False,
                                   False).serialize()
        self.assertNotIn(FIELD_PATH, dialog)
        self.assertIn(MSG_TOO_LARGE, dialog)
        self.assertIn('value="{}" disabled'.format(TASK_SAVE_RESULT), dialog)

    # -----------------------------------------------------------------------

    def test_the_table(self):
        """A caption, the names of the columns, and one row per pronunciation whose token is the header."""
        rows = [("petit", "p-@-t-i"), ("petit", "p-t-i"), ("<&>", "&")]
        table = swappResultTable(self.tree.body_main.identifier, "What it shows", ("Token", "Pronunciation"),
                                 rows).serialize()
        self.assertEqual(2, table.count('<th scope="col">'))
        self.assertIn("What it shows", table)
        self.assertEqual(3, table.count('<th scope="row">'))
        self.assertIn('<tr><th scope="row">petit</th><td>p-@-t-i</td></tr>', table)
        self.assertIn('<tr><th scope="row">petit</th><td>p-t-i</td></tr>', table)
        self.assertIn('<tr><th scope="row">&lt;&amp;&gt;</th><td>&amp;</td></tr>', table)

    # -----------------------------------------------------------------------

    def test_the_menu(self):
        """Five buttons with their icon: import, open, create, save and export; one not relevant is disabled."""
        button = '<button class="action-button" type="submit" name="event_bake" value="{}" data-icon="{}"{}>'
        alone = '<button class="action-button" type="submit" name="event_name" value="{}" data-icon="{}"{}>'
        disclosure = ' aria-controls="{}" aria-expanded="{}"'
        relevant = [TASK_IMPORT, TASK_OPEN, TASK_CREATE]
        menu = swappTailorphonMenu(self.tree.body_main.identifier, relevant, "", False).serialize()
        menu_start = '<form id="{}" method="post" class="wrap-panel" aria-label="Menu of Tailorphon" novalidate>'
        menu_start = menu_start.format(ID_FORM)
        self.assertTrue(menu.strip().startswith(menu_start))
        self.assertEqual(5, menu.count("<button"))
        import_parts = ID_FILES + " " + ID_IMPORT_PANEL
        positions = (
            menu.find(button.format(TASK_IMPORT, "import", disclosure.format(import_parts, "false"))),
            menu.find(alone.format(TASK_OPEN, "open", disclosure.format(ID_OPEN_PANEL, "false"))),
            menu.find(alone.format(TASK_CREATE, "add", disclosure.format(ID_CREATE_PANEL, "false"))),
            menu.find(alone.format(TASK_SAVE, "save", " disabled")),
            menu.find(button.format(TASK_EXPORT, "export", " disabled"))
        )
        for position in positions:
            self.assertGreaterEqual(position, 0)
        self.assertEqual(sorted(positions), list(positions))

        # The button of the part the user asked for says that it is shown.
        menu = swappTailorphonMenu(self.tree.body_main.identifier, relevant, TASK_OPEN, False).serialize()
        self.assertIn(alone.format(TASK_OPEN, "open", disclosure.format(ID_OPEN_PANEL, "true")), menu)
        self.assertEqual(1, menu.count('aria-expanded="true"'))

        menu = swappTailorphonMenu(self.tree.body_main.identifier, relevant, TASK_IMPORT, False).serialize()
        self.assertIn(button.format(TASK_IMPORT, "import", disclosure.format(import_parts, "true")), menu)
        self.assertEqual(1, menu.count('aria-expanded="true"'))

        menu = swappTailorphonMenu(self.tree.body_main.identifier, [TASK_SAVE, TASK_EXPORT], "", False).serialize()
        self.assertIn(alone.format(TASK_SAVE, "save", ""), menu)
        self.assertIn(button.format(TASK_EXPORT, "export", ""), menu)

    # -----------------------------------------------------------------------

    def test_the_question_before_a_replacement(self):
        """The question names the dialog; its fields and its two buttons belong to the form."""
        dialog = swappConfirmationDialog(self.tree.body_main.identifier, "Is <it> replaced?", TASK_TAILOR,
                                         {FIELD_CARRIED_LANGUAGE: 'f"ra'}).serialize()
        self.assertTrue(dialog.strip().startswith('<dialog id="{}"'.format(ID_CONFIRMATION_DIALOG)))
        self.assertIn('aria-labelledby="{}_p"'.format(ID_CONFIRMATION_DIALOG), dialog)
        self.assertIn('<p id="{}_p">'.format(ID_CONFIRMATION_DIALOG), dialog)
        self.assertIn("Is &lt;it&gt; replaced?", dialog)
        self.assertEqual(2, dialog.count("<button"))
        for answer in (ANSWER_YES, ANSWER_NO):
            self.assertEqual({FIELD_ASKING_TASK: TASK_TAILOR, FIELD_CARRIED_LANGUAGE: 'f"ra', FIELD_ANSWER: answer},
                             swappPageFields(dialog).submitted(FIELD_ANSWER, answer))

    # -----------------------------------------------------------------------

    def test_the_action_to_import_a_dictionary(self):
        """The choice, the languages, none being chosen, the code and the button; all belong to the form."""
        parent = self.tree.body_main.identifier
        panel = swappImportDictionaryPanel(parent, ["eng", "fra"], True, dict(), True).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}">'.format(ID_IMPORT_PANEL)))
        self.assertIn("Import a dictionary", panel)
        self.assertIn('class="toggle-group" role="radiogroup" aria-label=', panel)
        self.assertEqual(2, panel.count('type="radio"'))
        for identifier in (ID_IMPORT_LANGUAGE, FIELD_IMPORT_CODE):
            self.assertIn('<label for="{}">'.format(identifier), panel)
        self.assertEqual(1, panel.count('type="text"'))
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(ID_IMPORT_LANGUAGE, ID_FORM), panel)
        self.assertIn('<option value="">', panel)
        self.assertIn('<option value="eng">', panel)
        self.assertIn('<option value="fra">', panel)
        self.assertNotIn("selected", panel)

        # The button, disabled until a language is given, and why.
        self.assertIn('<p id="{}"> {} </p>'.format(ID_IMPORT_STATE, MSG_NO_LANGUAGE), " ".join(panel.split()))
        button = '<button id="{}" type="submit" form="{}" name="event_name" value="{}"'.format(
            ID_IMPORT_BUTTON, ID_FORM, TASK_TAILOR_FILE)
        disabled = button + ' disabled aria-describedby="{}">'.format(ID_IMPORT_STATE)
        self.assertEqual(MSG_BROWSE, panel.split(disabled)[1].split("</button>")[0].strip())

        # Without a window to choose the file, it is given in the section of the files.
        panel = swappImportDictionaryPanel(parent, ["eng", "fra"], True, dict(), False).serialize()
        self.assertEqual(MSG_IMPORT, panel.split(disabled)[1].split("</button>")[0].strip())

        # What does not belong to the choice is disabled, and is not sent.
        self.assertEqual({FIELD_IMPORT_CHOICE: LANGUAGE_OF_SPPAS, FIELD_IMPORT_LANGUAGE: ""},
                         swappPageFields(panel).fields_of(ID_FORM))

        # Hidden until the user asks for it with the menu.
        panel = swappImportDictionaryPanel(parent, list(), False, dict(), True).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}" hidden>'.format(ID_IMPORT_PANEL)))

    # -----------------------------------------------------------------------

    def test_the_action_to_import_a_dictionary_with_what_was_given(self):
        """The language of SPPAS is chosen, or the code of the new one is written."""
        parent = self.tree.body_main.identifier
        given = {"new": False, "language": "fra", "code": ""}
        panel = swappImportDictionaryPanel(parent, ["eng", "fra"], True, given, True).serialize()
        self.assertIn('<option value="fra" selected>', panel)
        self.assertEqual(1, panel.count("selected"))
        self.assertIn('value="{}">'.format(TASK_TAILOR_FILE), panel)
        self.assertIn('<p id="{}" hidden>'.format(ID_IMPORT_STATE), panel)

        given = {"new": True, "language": "", "code": 'G"<al'}
        panel = swappImportDictionaryPanel(parent, ["eng", "fra"], True, given, True).serialize()
        self.assertNotIn("selected", panel)
        self.assertEqual({FIELD_IMPORT_CHOICE: LANGUAGE_NEW, FIELD_IMPORT_CODE: 'G"<al'},
                         swappPageFields(panel).fields_of(ID_FORM))
        self.assertIn('value="{}">'.format(TASK_TAILOR_FILE), panel)

        # A new language has a code.
        given["code"] = ""
        panel = swappImportDictionaryPanel(parent, ["eng", "fra"], True, given, True).serialize()
        self.assertIn('value="{}" disabled'.format(TASK_TAILOR_FILE), panel)

    # -----------------------------------------------------------------------

    def test_the_action_to_open_a_dictionary(self):
        """The languages given, and the button; every field belongs to the form."""
        panel = swappOpenDictionaryPanel(self.tree.body_main.identifier, ["eng", "fra"], True).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}">'.format(ID_OPEN_PANEL)))
        self.assertIn('<label for="{}">'.format(ID_OPEN_LANGUAGE), panel)
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(ID_OPEN_LANGUAGE, ID_FORM), panel)
        self.assertIn('<option value="eng">', panel)
        self.assertIn('<option value="fra">', panel)
        self.assertIn('<button type="submit" form="{}" name="event_name" value="{}">'.format(ID_FORM, TASK_TAILOR),
                      panel)

        # No language at all, until the Setup app of SPPAS has been run.
        panel = swappOpenDictionaryPanel(self.tree.body_main.identifier, list(), True).serialize()
        self.assertNotIn("<option value=", panel)

        # Hidden until the user asks for it with the menu.
        panel = swappOpenDictionaryPanel(self.tree.body_main.identifier, list(), False).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}" hidden>'.format(ID_OPEN_PANEL)))

    # -----------------------------------------------------------------------

    def test_the_action_to_create_a_dictionary(self):
        """What the new dictionary is created from, and the button; its field belongs to the form."""
        panel = swappCreateDictionaryPanel(self.tree.body_main.identifier, True).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}">'.format(ID_CREATE_PANEL)))
        self.assertIn("Create a dictionary", panel)
        self.assertIn('<label for="{}">'.format(ID_CREATE_CHOICE), panel)
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(ID_CREATE_CHOICE, ID_FORM), panel)
        self.assertEqual(7, panel.count("<option>"))
        self.assertIn("empty", panel)
        self.assertIn("from a phonetized corpus", panel)
        self.assertIn('<button type="submit" form="{}">'.format(ID_FORM), panel)

        # Hidden until the user asks for it with the menu.
        panel = swappCreateDictionaryPanel(self.tree.body_main.identifier, False).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}" hidden>'.format(ID_CREATE_PANEL)))

    # -----------------------------------------------------------------------

    def test_the_criteria_and_the_footer(self):
        """The section of the criteria is hidden and empty; the footer says the file, and whether it is saved."""
        section = swappCriteriaSection(self.tree.body_main.identifier)
        self.assertEqual(0, section.children_size())
        self.assertIn('<section id="{}" hidden>'.format(ID_CRITERIA), section.serialize())

        footer = swappDictionaryFooter(self.tree.body_footer.identifier)
        self.assertEqual('<pid="{}"></p>'.format(ID_FOOTER), "".join(footer.serialize().split()))
        footer.set_state("/a/<fra>.dict", True)
        self.assertIn("/a/&lt;fra&gt;.dict — what you see is saved", footer.serialize())
        footer.set_state("/a/fra.dict", False)
        self.assertIn("/a/fra.dict — what you see is not saved", footer.serialize())
        footer.set_state("", False)
        self.assertEqual('<pid="{}"></p>'.format(ID_FOOTER), "".join(footer.serialize().split()))

    # -----------------------------------------------------------------------

    @mock.patch.object(swappTailorphonModel, "get_langlist", new=lambda model: ["fra"])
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
            self.assertEqual([TASK_IMPORT, TASK_OPEN, TASK_CREATE], controller.get_relevant_actions())
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.assertEqual([TASK_OPEN, TASK_CREATE], controller.get_relevant_actions())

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
        if task in (TASK_OPEN, TASK_CREATE):
            return self.show_form(page, task)
        if task in (TASK_TAILOR, TASK_TAILOR_FILE):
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
        for identifier in (ID_OPEN_PANEL, ID_CREATE_PANEL):
            if form.startswith('<fieldset id="{}">'.format(identifier)):
                start = page.index('<fieldset id="{}"'.format(identifier))
                end = page.index("</fieldset>", start) + len("</fieldset>")
                return page[:start] + form + page[end:]

        self.assertTrue(form.startswith('<fieldset id="{}">'.format(ID_ACTION_FORM)))
        start = page.index('<section id="{}"'.format(ID_ACTION_BAR))
        return page[:start] + form + page[start:]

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
                ID_FORM, name, html.escape(value, quote=True)) + page[end:]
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
        fields = swappPageFields(page).fields_of(ID_FORM)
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
        page = self.press(self.recipe.bake(dict()), TASK_OPEN)

        return self.open_from(page, language)

    # -----------------------------------------------------------------------

    def open_from(self, page: str, language: str) -> str:
        """Open the dictionary of a language from a page which shows the form, and return the page which shows it."""
        events = swappPageFields(page).submitted("event_name", TASK_TAILOR)
        self.assertIn(FIELD_OPEN_LANGUAGE, events)
        events[FIELD_OPEN_LANGUAGE] = language

        return self.loaded(self.show(page, events))

    # -----------------------------------------------------------------------

    def import_file(self, page: str, language: str) -> str:
        """Import the file the test chose, and return the page which shows its progress, or why there is none."""
        page = self.press(page, TASK_IMPORT)
        events = swappPageFields(page).submitted("event_name", TASK_TAILOR_FILE)
        self.assertIn(FIELD_IMPORT_LANGUAGE, events)
        events[FIELD_IMPORT_LANGUAGE] = language

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def import_new(self, page: str, code: str) -> str:
        """Import the file the test chose for a new language, and return the page as it is then.

        :param page: (str) The page the menu is in
        :param code: (str) The code of the language

        """
        page = self.press(page, TASK_IMPORT)
        events = swappPageFields(page).submitted("event_name", TASK_TAILOR_FILE)
        TestTailorphonRequests.give_new_language(events, code)

        return self.show(page, events)

    # -----------------------------------------------------------------------

    @staticmethod
    def give_new_language(events: dict, code: str) -> None:
        """Write a new language in the fields of the action to import a dictionary, as TailorphonManager has them sent.

        :param events: (dict) What the form sends, which is changed
        :param code: (str) The code of the language

        """
        events[FIELD_IMPORT_CHOICE] = LANGUAGE_NEW
        events.pop(FIELD_IMPORT_LANGUAGE, None)
        events[FIELD_IMPORT_CODE] = code

    # -----------------------------------------------------------------------

    def changed(self) -> tuple:
        """Return the page and the folder of a dictionary which has changes that are not saved."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        filename, saved, language, code = folder.read_state()
        dictionary = folder.read_dictionary()
        dictionary.add_pron("vil", "v-i-l")
        folder.write_dictionary(dictionary, filename, False, language, code)

        return self.recipe.bake(swappPageFields(page).fields_of(ID_FORM)), folder

    # -----------------------------------------------------------------------

    @staticmethod
    def said(page: str, dialog: str = "error_dialog") -> str:
        """Return what a dialog of the page holds, the one of the errors by default."""
        start = page.index(">", page.index('<dialog id="{}"'.format(dialog))) + 1
        return page[start:page.index("</dialog>", start)].strip()

    # -----------------------------------------------------------------------

    def test_open(self):
        """Its progress, over the page, then its table and its file; the dictionary of SPPAS is never written."""
        page = self.press(self.recipe.bake(dict()), TASK_OPEN)
        events = swappPageFields(page).submitted("event_name", TASK_TAILOR)
        self.assertIn(events[FIELD_OPEN_LANGUAGE], ("eng", "fra"))
        events[FIELD_OPEN_LANGUAGE] = "fra"

        # The progress is answered alone, with the folder of the session, which the page transmits from then on.
        answered = self.send(events)
        self.assertEqual(["progress", "record"], sorted(answered))
        self.assertTrue(answered["progress"].strip().startswith('<dialog id="progress_dialog"'))
        self.assertIn("Loading fra.dict", answered["progress"])
        self.assertEqual([FIELD_DEPOSIT_FOLDER], list(answered["record"]))

        # The page is the one which is asked for at the end.
        page = TestTailorphonRequests.place(page, answered)
        self.assertEqual(TASK_TAILOR, swappPageFields(page).fields_of(ID_FORM)["event_bake"])
        page = self.loaded(page)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertNotIn('<dialog id="progress_dialog"', page)
        self.assertIn('<fieldset id="{}" hidden>'.format(ID_OPEN_PANEL), page)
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
        page = self.press(page, TASK_OPEN)
        self.assertEqual(3, page.count('<th scope="row">'))
        page = self.open_from(page, "eng")
        self.assertEqual(1, page.count('<th scope="row">'))
        self.assertIn("eng.dict — what you see is saved", page)

        # One deposit folder was asked for, and the record of Tailorphon names it.
        self.assertEqual([swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER]], os.listdir(self.space))

    # -----------------------------------------------------------------------

    def ask(self, page: str, task: str, given: dict) -> dict:
        """Press the button of an action which leaves the page the same, and return what the server answers.

        :param page: (str) The page which shows the dictionary
        :param task: (str) The task of the action
        :param given: (dict) What the user writes in its form

        """
        if task in TASKS_WITH_FORM:
            page = self.show_form(page, TASKS_WITH_FORM[task])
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
        hidden = '<section id="{}" aria-label="Actions on the dictionary" hidden>'.format(ID_ACTION_BAR)
        shown = '<section id="{}" aria-label="Actions on the dictionary">'.format(ID_ACTION_BAR)
        page = self.press(self.recipe.bake(dict()), TASK_OPEN)
        self.assertIn(hidden, page)
        page = self.show(page, swappPageFields(page).submitted("event_name", TASK_TAILOR))
        self.assertIn('<dialog id="progress_dialog"', page)
        self.assertIn(hidden, page)
        page = self.loaded(page)
        self.assertIn(shown, page)
        self.assertNotIn('<fieldset id="{}">'.format(ID_ACTION_FORM), page)

        button = page[page.index('value="{}"'.format(TASK_EXTRACT)):]
        self.assertTrue(button[:button.index(">")].endswith(" disabled"))

    # -----------------------------------------------------------------------

    def test_a_form_is_answered_alone(self):
        """The one of the menu or of an action on the dictionary, without the page nor the dictionary."""
        page = self.recipe.bake(dict())
        for task, identifier in ((TASK_OPEN, ID_OPEN_PANEL), (TASK_CREATE, ID_CREATE_PANEL)):
            answered = self.send(swappPageFields(page).submitted("event_name", task))
            self.assertEqual(["form"], list(answered))
            self.assertTrue(answered["form"].strip().startswith('<fieldset id="{}">'.format(identifier)))
        asked = self.send(swappPageFields(page).submitted("event_name", TASK_OPEN))
        for language in ("eng", "fra"):
            self.assertIn('<option value="{}">'.format(language), asked["form"])

        # The form of an action on the dictionary requires one.
        for task in TASKS_WITH_FORM:
            events = swappPageFields(page).fields_of(ID_FORM)
            events["event_name"] = TASKS_WITH_FORM[task]
            self.assertEqual(dict(), self.send(events))

        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        history = swappHistory()
        history.put("vil", ["v-i-l"])
        folder.write_removal(folder.read_dictionary(), history)
        page = self.recipe.bake(swappPageFields(page).fields_of(ID_FORM))

        # Only the one which offers the phonemes of the dictionary reads it.
        read_dictionary = swappModelFolder.read_dictionary
        for task in TASKS_WITH_FORM:
            read = mock.Mock(side_effect=AssertionError)
            if task in (TASK_ADD_TOKEN, TASK_ADD_PRONUNCIATION, TASK_CHANGE_PRONUNCIATION):
                read = read_dictionary
            with mock.patch.object(swappModelFolder, "read_dictionary", read):
                answered = self.send(swappPageFields(page).submitted("event_name", TASKS_WITH_FORM[task]))
                self.assertEqual(["form"], list(answered))
                self.assertTrue(answered["form"].strip().startswith('<fieldset id="{}">'.format(ID_ACTION_FORM)))
                self.assertIn(' value="{}"'.format(task), answered["form"])
                self.assertNotIn(ID_DICTIONARY, answered["form"])

    # -----------------------------------------------------------------------

    def test_the_form_of_an_action_in_the_page(self):
        """It stands between the criteria and the actions on the dictionary, whose domain stays shown."""
        page = self.open("fra")
        events = swappPageFields(page).fields_of(ID_FORM)
        for task in TASKS_WITH_FORM:
            if task == TASK_RESTORE:
                continue
            events["event_bake"] = task
            asked = self.recipe.bake(events)
            positions = (
                asked.index('<section id="{}" hidden>'.format(ID_CRITERIA)),
                asked.index('<fieldset id="{}">'.format(ID_ACTION_FORM)),
                asked.index('<section id="{}" aria-label="Actions on the dictionary">'.format(ID_ACTION_BAR)),
                asked.index("<table")
            )
            self.assertEqual(sorted(positions), list(positions))
            self.assertEqual(1, main_of(asked).count('aria-expanded="true"'))

    # -----------------------------------------------------------------------

    def test_what_an_action_finds(self):
        """The dialog of the result is answered alone, and the dictionary stays as it was."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        state = folder.read_state()

        answered = self.ask(page, TASK_LOOK_UP, {FIELD_TOKEN: "petit"})
        self.assertEqual(["dialog"], list(answered))
        self.assertIn("Look up a token: petit", answered["dialog"])
        self.assertEqual(2, answered["dialog"].count('<th scope="row">'))

        answered = self.ask(page, TASK_LOOK_UP, {FIELD_TOKEN: "petiit"})
        self.assertIn("The dictionary does not contain &quot;petiit&quot;.", answered["dialog"])

        answered = self.ask(page, TASK_HOMOPHONES, dict())
        self.assertIn("Nothing was found.", answered["dialog"])

        answered = self.ask(page, TASK_DISTRIBUTION, {FIELD_N: "2"})
        self.assertIn('<tr><th scope="row">t-i</th><td>2</td></tr>', answered["dialog"])

        answered = self.ask(page, TASK_ORTHOGRAPHIC_NEIGHBORS, {FIELD_TOKEN: "petis"})
        self.assertEqual(2, answered["dialog"].count('<th scope="row">petit</th>'))

        answered = self.ask(page, TASK_PRONUNCIATION_NEIGHBORS, {FIELD_TOKEN: "petit"})
        self.assertIn("Nothing was found.", answered["dialog"])

        answered = self.ask(page, TASK_SUSPICIOUS, {FIELD_THRESHOLDS[FEWER]: "0.7"})
        self.assertIn("2 phonemes for 3 characters: fewer than 0.7 times as many", answered["dialog"])
        self.assertIn("3 phonemes for 5 characters: fewer than 0.7 times as many", answered["dialog"])
        self.assertEqual(2, answered["dialog"].count('<th scope="row">'))

        self.assertEqual(state, folder.read_state())
        self.assertEqual(3, self.recipe.bake(swappPageFields(page).fields_of(ID_FORM)).count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def test_the_progress_of_an_action(self):
        """A search, a syllabification: its progress alone, named by what the user asked for; not a token."""
        page = self.open("fra")
        for task, given, said in ((TASK_HOMOPHONES, dict(), "Find the homophones"),
                                  (TASK_MINIMAL_PAIRS, dict(), "Find the minimal pairs"),
                                  (TASK_DISTRIBUTION, {FIELD_N: "3"}, "Compute a distribution: n = 3, phonemes"),
                                  (TASK_ORTHOGRAPHIC_NEIGHBORS, {FIELD_TOKEN: "<a>"}, ": &lt;a&gt;"),
                                  (TASK_PRONUNCIATION_NEIGHBORS, {FIELD_TOKEN: "petit"}, ": petit"),
                                  (TASK_SUSPICIOUS, dict(), "Find the suspicious pronunciations"),
                                  (TASK_SYLLABIFY, dict(), MSG_SYLLABIFYING)):
            shown = page
            if task in TASKS_WITH_FORM:
                shown = self.show_form(page, TASKS_WITH_FORM[task])
            events = swappPageFields(shown).submitted("event_name", task)
            events.update(given)
            answered = self.send(events)
            self.assertEqual(["progress", "record"], sorted(answered))
            label = answered["progress"].split('aria-label="')[1].split('"')[0]
            self.assertIn(said, label)
            self.ended(TestTailorphonRequests.place(shown, answered))

        self.assertEqual(["dialog"], list(self.send(dict(swappPageFields(page).fields_of(ID_FORM),
                                                         event_name=TASK_LOOK_UP))))

    # -----------------------------------------------------------------------

    def test_the_result_is_the_one_which_was_asked_for(self):
        """The page is not shown the result of another action, nor what was found with something else."""
        page = self.open("fra")
        events = swappPageFields(self.show_form(page, TASKS_WITH_FORM[TASK_DISTRIBUTION])).submitted(
            "event_name", TASK_DISTRIBUTION)
        fields = dict(events)
        fields.update(self.ended(TestTailorphonRequests.place(page, self.send(events))))
        self.assertIn("dialog", self.send(fields))

        fields[FIELD_N] = "3"
        self.assertEqual({"error": MSG_NOT_PERFORMED}, self.send(fields))
        fields[FIELD_N] = "2"
        fields["event_name"] = TASK_HOMOPHONES
        self.assertEqual({"error": MSG_NOT_PERFORMED}, self.send(fields))

        # Another dictionary takes the place of the one it was found in.
        self.open_from(self.press(page, TASK_OPEN), "eng")
        fields["event_name"] = TASK_DISTRIBUTION
        self.assertEqual({"error": MSG_NOT_PERFORMED}, self.send(fields))

    # -----------------------------------------------------------------------

    def test_a_process_which_cannot_be_started(self):
        """It is said, and nothing is done."""
        page = self.open("fra")
        with mock.patch.object(swappProcess, "start", side_effect=OSError):
            self.assertEqual({"error": MSG_NOT_PERFORMED}, self.ask(page, TASK_HOMOPHONES, dict()))
            shown = self.press(page, TASK_OPEN)
            self.assertEqual({"error": MSG_NOT_PERFORMED},
                             self.send(swappPageFields(shown).submitted("event_name", TASK_TAILOR)))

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
        page = self.show_form(page, TASKS_WITH_FORM[TASK_SYLLABIFY])
        events = swappPageFields(page).submitted("event_name", TASK_SYLLABIFY)
        self.assertIn(FIELD_RULES_LANGUAGE, events)
        events[FIELD_RULES_LANGUAGE] = language

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def test_syllabify(self):
        """The page shows the syllables, their classes and their structures, and still does at the next request."""
        row = '<tr><th scope="row">petit</th><td>p-@-t-i</td><td>p-@.t-i</td><td>P-V.P-V</td><td>C-V.C-V</td></tr>'
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        state = folder.read_state()
        self.assertEqual(2, page.count('<th scope="col">'))
        self.assertIn('<option value="syllables" disabled>', self.show_form(page, TASKS_WITH_FORM[TASK_DISTRIBUTION]))

        # The table is answered alone, with what the page transmits from then on.
        progress = self.ask_to_syllabify(page, "fra")
        self.assertIn("<table", progress)
        answered = self.send(self.ended(progress))
        self.assertEqual(["record", "table"], sorted(answered))
        self.assertEqual(TASK_SYLLABIFY, answered["record"][FIELD_SHOWN_TASK])

        page = self.syllabify(page, "fra")
        self.assertEqual("", TestTailorphonRequests.said(page))
        for shown in (page, self.recipe.bake(swappPageFields(page).fields_of(ID_FORM))):
            self.assertIn("The tokens and their pronunciations, syllabified", shown)
            self.assertEqual(5, shown.count('<th scope="col">'))
            for column in ("Syllables", "Syllable classes", "Syllable structures"):
                self.assertIn(column, shown)
            self.assertIn(row, TestTailorphonRequests.rows_of(shown))
            self.assertEqual(3, len(TestTailorphonRequests.rows_of(shown)))
        self.assertEqual("fra", folder.read_syllables()[1])
        self.assertEqual(state, folder.read_state())

        # A distribution can be computed over the syllables.
        answered = self.ask(page, TASK_DISTRIBUTION, {FIELD_N: "1", FIELD_UNIT: UNIT_SYLLABLE_CLASSES})
        self.assertIn('<tr><th scope="row">P-V</th><td>2</td></tr>', answered["dialog"])

        # The syllables of another language take their place.
        page = self.syllabify(page, "eng")
        self.assertEqual(5, page.count('<th scope="col">'))
        self.assertEqual("eng", folder.read_syllables()[1])

    # -----------------------------------------------------------------------

    def test_nothing_else_is_done_while_the_dictionary_is_syllabified(self):
        """The progress is shown again, over the dictionary, and what would ask an action is not answered."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        goes_on = threading.Event()
        annotate = Syllabifier.annotate

        def wait_for_it(syllabifier, phonemes):
            goes_on.wait(10)
            return annotate(syllabifier, phonemes)

        with mock.patch.object(Syllabifier, "annotate", wait_for_it):
            page = self.ask_to_syllabify(page, "fra")
            process = swappPageFields(page).fields_of(ID_FORM)[PROCESS_FIELD]
            while len(swappProcess(process).read()[1]) == 0:
                time.sleep(0.01)

            # An action which is answered alone.
            for task in (TASK_HOMOPHONES, TASK_SAVE, TASK_TAILOR, TASK_REMOVE_TOKEN):
                events = swappPageFields(page).fields_of(ID_FORM)
                events["event_name"] = task
                events[FIELD_TOKEN] = "petit"
                answered = self.send(events)
                self.assertEqual(["progress", "record"], sorted(answered))
                self.assertEqual(process, swappPageFields(answered["progress"]).fields_of(ID_FORM)[PROCESS_FIELD])
            self.assertEqual(2, len(folder.read_dictionary()))

            # The page: the dictionary, and over it the progress.
            for task in ("", TASK_IMPORT, TASK_SYLLABIFY):
                events = swappPageFields(page).fields_of(ID_FORM)
                self.assertEqual(process, events[PROCESS_FIELD])
                events.pop("event_name")
                events["event_bake"] = task
                shown = self.recipe.bake(events)
                self.assertIn('<dialog id="progress_dialog"', shown)
                self.assertIn('aria-label="{}"'.format(MSG_SYLLABIFYING), shown)
                self.assertEqual(3, shown.count('<th scope="row">'))
                self.assertIn('<fieldset id="{}" hidden>'.format(ID_IMPORT_PANEL), shown)
                self.assertNotIn('<fieldset id="{}">'.format(ID_ACTION_FORM), shown)
            self.assertEqual(0, self.asked)
            self.assertEqual("", folder.read_syllables()[1])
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
        answered = self.change(page, TASK_ADD_TOKEN, {FIELD_TOKEN: "pot", FIELD_PRONUNCIATIONS.format(1): "p O"})
        self.assertEqual('<tr><th scope="row">pot</th><td>p-O</td><td></td><td></td><td></td></tr>',
                         answered["rows"][0]["rows"])
        page = self.assert_changed(page, answered)

        answered = self.change(page, TASK_REMOVE_PRONUNCIATION, {FIELD_TOKEN: "petit", FIELD_PRONUNCIATION: "p-t-i"})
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

        page = self.open_from(self.press(page, TASK_OPEN), "eng")
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(['<tr><th scope="row">small</th><td>s-m-O:-l</td></tr>'],
                         TestTailorphonRequests.rows_of(page))
        self.assertEqual(2, page.count('<th scope="col">'))

    # -----------------------------------------------------------------------

    def test_the_language_which_is_proposed_first(self):
        """It is the one of the dictionary, by its code when it is a new one, if SPPAS syllabifies it."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        for language, code, first in (("fra", "", "fra"), ("eng", "", "eng"), ("", "eng", "eng"),
                                      ("", "fra", "fra")):
            folder.write_dictionary(folder.read_dictionary(), "/a/a.dict", True, language, code)
            form = self.show_form(page, TASKS_WITH_FORM[TASK_SYLLABIFY])
            events = swappPageFields(form).submitted("event_name", TASK_SYLLABIFY)
            self.assertEqual(first, events[FIELD_RULES_LANGUAGE])
            form = form[form.index('<select id="{}"'.format(FIELD_RULES_LANGUAGE)):]
            form = form[:form.index("</select>")]
            self.assertEqual(2, form.count("<option"))
            self.assertLess(form.index('value="{}"'.format(first)),
                            form.index('value="{}"'.format({"fra": "eng", "eng": "fra"}[first])))

        # A new language SPPAS does not syllabify: one of the others is proposed.
        folder.write_dictionary(folder.read_dictionary(), "/a/a.dict", True, "", "xyz")
        form = self.show_form(page, TASKS_WITH_FORM[TASK_SYLLABIFY])
        self.assertIn(swappPageFields(form).submitted("event_name", TASK_SYLLABIFY)[FIELD_RULES_LANGUAGE],
                      ("eng", "fra"))

    # -----------------------------------------------------------------------

    def test_a_syllabification_which_is_refused_or_fails(self):
        """It is said in the dialog of the errors, and the dictionary stays as it was."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        for language in ("xxx", ""):
            answered = self.ask_to_syllabify(page, language)
            self.assertNotIn('<dialog id="progress_dialog"', answered)
            self.assertIn(MSG_NO_SYLLABIFICATION, TestTailorphonRequests.said(answered))
            self.assertEqual(2, answered.count('<th scope="col">'))
        self.assertEqual((dict(), ""), folder.read_syllables())

        with mock.patch.object(swappModelFolder, "write_syllables", side_effect=OSError):
            answered = self.syllabify(page, "fra")
        self.assertIn(html.escape(MSG_NOT_SYLLABIFIED), TestTailorphonRequests.said(answered))
        self.assertEqual(2, answered.count('<th scope="col">'))

        # The former syllables are still shown when the ones of another language can't be written.
        syllabified = self.syllabify(page, "fra")
        with mock.patch.object(swappModelFolder, "write_syllables", side_effect=OSError):
            answered = self.syllabify(syllabified, "eng")
        self.assertIn(html.escape(MSG_NOT_SYLLABIFIED), TestTailorphonRequests.said(answered))
        self.assertEqual(5, answered.count('<th scope="col">'))
        self.assertEqual("fra", folder.read_syllables()[1])

        # The rules are no longer there: the action is not relevant, and the page shows the dictionary alone.
        page = self.syllabify(page, "fra")
        self.assertEqual(5, page.count('<th scope="col">'))
        shutil.rmtree(self.syll)
        os.makedirs(self.syll)
        page = self.recipe.bake(swappPageFields(page).fields_of(ID_FORM))
        self.assertIn(MSG_NO_RULES, TestTailorphonRequests.said(page))
        self.assertEqual(2, page.count('<th scope="col">'))
        button = page[page.index('value="{}"'.format(TASKS_WITH_FORM[TASK_SYLLABIFY])):]
        self.assertTrue(button[:button.index(">")].endswith(" disabled"))
        events = swappPageFields(page).fields_of(ID_FORM)
        events["event_name"] = TASK_SYLLABIFY
        events[FIELD_RULES_LANGUAGE] = "fra"
        self.assertEqual(dict(), self.send(events))

    # -----------------------------------------------------------------------

    def change(self, page: str, task: str, given: dict) -> dict:
        """Do an action which changes the dictionary, and return what the page receives.

        :param page: (str) The page which shows the dictionary
        :param task: (str) The task of the action
        :param given: (dict) What the user writes in its form

        """
        events = swappPageFields(page).fields_of(ID_FORM)
        events["event_name"] = task
        events.update(given)

        return self.send(events)

    # -----------------------------------------------------------------------

    @staticmethod
    def rows_of(page: str) -> list:
        """Return the rows of the dictionary a page shows, one string each."""
        start = page.index("<tbody>", page.index('<table id="{}">'.format(ID_DICTIONARY))) + len("<tbody>")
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

        written = self.recipe.bake(swappPageFields(page).fields_of(ID_FORM))
        self.assertEqual(TestTailorphonRequests.rows_of(written), rows)
        self.assertIn("fra.dict — what you see is not saved", answered["footer"])
        self.assertTrue(answered["footer"].strip().startswith('<p id="{}">'.format(ID_FOOTER)))
        for button in (TASK_OPEN, TASK_SAVE, TASK_HOMOPHONES, TASKS_WITH_FORM[TASK_CHANGE_PRONUNCIATION]):
            self.assertIn(button, answered["relevant"])

        return written

    # -----------------------------------------------------------------------

    def test_the_dictionary_is_changed(self):
        """The rows of the token are answered, and neither the page, nor the rows of the other tokens."""
        page = self.open("fra")
        restore = TASKS_WITH_FORM[TASK_RESTORE]
        row = '<tr><th scope="row">{:s}</th><td>{:s}</td></tr>'

        given = {FIELD_TOKEN: "Pot", FIELD_PRONUNCIATIONS.format(1): "p i"}
        answered = self.change(page, TASK_ADD_TOKEN, given)
        self.assertEqual(["rows", "relevant", "footer"], list(answered))
        self.assertEqual(1, len(answered["rows"]))
        self.assertEqual("pot", answered["rows"][0]["token"])
        self.assertEqual(row.format("pot", "p-i"), answered["rows"][0]["rows"])
        self.assertNotIn(restore, answered["relevant"])
        page = self.assert_changed(page, answered)

        # The keys of the form are the phonemes of the dictionary: it has one more.
        answered = self.change(page, TASK_ADD_PRONUNCIATION, {FIELD_TOKEN: "pot", FIELD_PRONUNCIATION: "p-O"})
        self.assertEqual(["rows", "relevant", "footer", "form"], list(answered))
        self.assertIn('class="wexa-key-piano-key" value="O"', answered["form"])
        self.assertEqual({FIELD_TOKEN: "pot", FIELD_PRONUNCIATION: "p-O", "event_name": TASK_ADD_PRONUNCIATION},
                         swappPageFields(answered["form"]).submitted("event_name", TASK_ADD_PRONUNCIATION))
        self.assertEqual(row.format("pot", "p-i") + "\n" + row.format("pot", "p-O"), answered["rows"][0]["rows"])
        page = self.assert_changed(page, answered)

        answered = self.change(page, TASK_REMOVE_TOKEN, {FIELD_TOKEN: "Petit"})
        self.assertEqual([{"token": "petit", "after": "", "rows": ""}], answered["rows"])
        self.assertNotIn("form", answered)
        self.assertIn(restore, answered["relevant"])
        page = self.assert_changed(page, answered)

        # The form shows the removed tokens the history has then.
        self.change(page, TASK_REMOVE_TOKEN, {FIELD_TOKEN: "r&b"})
        page = self.recipe.bake(swappPageFields(page).fields_of(ID_FORM))
        answered = self.change(page, TASK_RESTORE, {FIELD_RANK: "1"})
        self.assertEqual(2, answered["rows"][0]["rows"].count("<tr>"))
        self.assertEqual(1, answered["form"].count("<option"))
        self.assertNotIn(" disabled", answered["form"])
        self.assertIn(restore, answered["relevant"])
        page = self.assert_changed(page, answered)
        answered = self.change(page, TASK_RESTORE, {FIELD_RANK: "1"})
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
        given = {FIELD_TOKEN: "petit", FIELD_PRONUNCIATION: "p-@-t-i"}
        answered = self.change(page, TASK_REMOVE_PRONUNCIATION, given)
        self.assertEqual('<tr><th scope="row">petit</th><td>p-t-i</td></tr>', answered["rows"][0]["rows"])
        self.assertEqual({FIELD_TOKEN: "petit", FIELD_PRONUNCIATION: "p-t-i", "event_name": TASK_REMOVE_PRONUNCIATION},
                         swappPageFields(answered["form"]).submitted("event_name", TASK_REMOVE_PRONUNCIATION))
        page = self.assert_changed(page, answered)

        given[FIELD_PRONUNCIATION] = "p-t-i"
        answered = self.change(page, TASK_REMOVE_PRONUNCIATION, given)
        self.assertEqual([{"token": "petit", "after": "", "rows": ""}], answered["rows"])
        self.assertNotIn("<option", answered["form"])
        self.assert_changed(page, answered)

    # -----------------------------------------------------------------------

    def test_a_pronunciation_which_is_ignored(self):
        """The token is added, and what was ignored is said in the dialog of the information, only then."""
        page = self.open("fra")
        empty = "An empty pronunciation was ignored."
        twice = 'The pronunciation "p-i" was given more than once: it was added only once.'
        for number, (written, said) in enumerate((
                (["p-i"], ""),
                (["p-i", ""], empty),
                (["p-i", "p i"], twice),
                (["", "p-i", "p-i", "p-i", ""], empty + " " + twice))):
            given = {FIELD_TOKEN: "pot{}".format(number)}
            for rank, pronunciation in enumerate(written, 1):
                given[FIELD_PRONUNCIATIONS.format(rank)] = pronunciation
            answered = self.change(page, TASK_ADD_TOKEN, given)
            self.assertEqual(said, answered.get("info", ""))
            page = self.assert_changed(page, answered)

        # An addition which is refused says only why it is.
        given = {FIELD_TOKEN: "petit", FIELD_PRONUNCIATIONS.format(1): "p-i", FIELD_PRONUNCIATIONS.format(2): ""}
        self.assertEqual(["error"], list(self.change(page, TASK_ADD_TOKEN, given)))

    # -----------------------------------------------------------------------

    def test_a_filler_is_changed(self):
        """The page takes a filler as any other entry."""
        page = self.open("fra")
        given = {FIELD_TOKEN: "*", FIELD_PRONUNCIATIONS.format(1): "noise"}
        answered = self.change(page, TASK_ADD_TOKEN, given)
        self.assertEqual('<tr><th scope="row">*</th><td>noise</td></tr>', answered["rows"][0]["rows"])
        page = self.assert_changed(page, answered)

        events = swappPageFields(page).fields_of(ID_FORM)
        events[FIELD_TOKEN] = "*"
        events["event_name"] = TASKS_WITH_NEXT_FORM[TASK_REMOVE_PRONUNCIATION]
        self.assertIn('<option value="noise">', self.send(events)["form"])

        self.assert_changed(page, self.change(page, TASK_REMOVE_TOKEN, {FIELD_TOKEN: "*"}))

    # -----------------------------------------------------------------------

    def test_a_filler_is_found(self):
        """The page shows a filler among the homophones and the orthographic neighbors, as any other entry."""
        page = self.open("fra")
        for filler in ("#", "+"):
            given = {FIELD_TOKEN: filler, FIELD_PRONUNCIATIONS.format(1): "sil"}
            page = self.assert_changed(page, self.change(page, TASK_ADD_TOKEN, given))

        shown = self.ask(page, TASK_HOMOPHONES, dict())["dialog"]
        self.assertIn("<td>#</td>", shown)
        self.assertIn("<td>+</td>", shown)

        shown = self.ask(page, TASK_ORTHOGRAPHIC_NEIGHBORS, {FIELD_TOKEN: "#"})["dialog"]
        self.assertIn('<th scope="row">+</th><td>sil</td>', shown)

        shown = self.ask(page, TASK_PRONUNCIATION_NEIGHBORS, {FIELD_TOKEN: "#"})["dialog"]
        self.assertIn("Nothing was found.", shown)

    # -----------------------------------------------------------------------

    def test_a_form_is_asked_for_again(self):
        """With one more pronunciation to write, or with the pronunciations of the token the user wrote."""
        page = self.show_form(self.open("fra"), TASKS_WITH_FORM[TASK_ADD_TOKEN])
        events = swappPageFields(page).submitted("event_name", TASK_ADD_TOKEN)
        self.assertNotIn(FIELD_PRONUNCIATIONS.format(2), events)
        events["event_name"] = TASKS_WITH_NEXT_FORM[TASK_ADD_TOKEN]
        events[FIELD_TOKEN] = "pot"
        events[FIELD_PRONUNCIATIONS.format(1)] = "p-o"
        answered = self.send(events)
        self.assertEqual({FIELD_TOKEN: "pot", FIELD_PRONUNCIATIONS.format(1): "p-o",
                          FIELD_PRONUNCIATIONS.format(2): "", "event_name": TASK_ADD_TOKEN},
                         swappPageFields(answered["form"]).submitted("event_name", TASK_ADD_TOKEN))

        for task in (TASK_CHANGE_PRONUNCIATION, TASK_REMOVE_PRONUNCIATION):
            events["event_name"] = TASKS_WITH_NEXT_FORM[task]
            events[FIELD_TOKEN] = "Petit"
            answered = self.send(events)
            self.assertEqual(["form"], list(answered))
            self.assertIn('<option value="p-@-t-i">', answered["form"])
            self.assertIn('<option value="p-t-i">', answered["form"])

            events[FIELD_TOKEN] = "petiit"
            answered = self.send(events)
            self.assertEqual('The dictionary does not contain "petiit".', answered["error"])
            self.assertNotIn("<option", answered["form"])

        # The form of another action does not take what was written in this one.
        events["event_name"] = TASKS_WITH_FORM[TASK_ADD_PRONUNCIATION]
        self.assertNotIn("petiit", self.send(events)["form"])

    # -----------------------------------------------------------------------

    def test_a_pronunciation_is_changed(self):
        """The rows of the token are answered, with the form, where the new pronunciation is the chosen one."""
        page = self.open("fra")
        given = {FIELD_TOKEN: "Petit", FIELD_PRONUNCIATION: "p-t-i", FIELD_NEW_PRONUNCIATION: "p t i t"}
        answered = self.change(page, TASK_CHANGE_PRONUNCIATION, given)
        self.assertEqual("petit", answered["rows"][0]["token"])
        self.assertEqual(2, answered["rows"][0]["rows"].count("<tr>"))
        self.assertIn("<td>p-t-i-t</td>", answered["rows"][0]["rows"])
        self.assertEqual({FIELD_TOKEN: "Petit", FIELD_PRONUNCIATION: "p-t-i-t", FIELD_NEW_PRONUNCIATION: "p t i t",
                          "event_name": TASK_CHANGE_PRONUNCIATION},
                         swappPageFields(answered["form"]).submitted("event_name", TASK_CHANGE_PRONUNCIATION))
        self.assertNotIn(TASKS_WITH_FORM[TASK_RESTORE], answered["relevant"])
        page = self.assert_changed(page, answered)

        self.assertEqual({"error": '"petit" does not have the pronunciation "p-t-i".'},
                         self.change(page, TASK_CHANGE_PRONUNCIATION, given))

    # -----------------------------------------------------------------------

    def test_the_dictionary_is_read_once(self):
        """A request reads it when it needs it, and keeps it until the response; the next one reads it again."""
        page = self.open("fra")
        first = FIELD_PRONUNCIATIONS.format(1)
        load = sppasDictPron.load
        for task, given, expected in (
                (TASK_ADD_TOKEN, {FIELD_TOKEN: "pot", first: "p-O"}, 1),
                (TASK_ADD_PRONUNCIATION, {FIELD_TOKEN: "pot", FIELD_PRONUNCIATION: "p-o"}, 1),
                (TASK_CHANGE_PRONUNCIATION,
                 {FIELD_TOKEN: "pot", FIELD_PRONUNCIATION: "p-o", FIELD_NEW_PRONUNCIATION: "p-o-t"}, 1),
                (TASK_REMOVE_PRONUNCIATION, {FIELD_TOKEN: "pot", FIELD_PRONUNCIATION: "p-O"}, 1),
                (TASK_REMOVE_TOKEN, {FIELD_TOKEN: "pot"}, 1),
                (TASK_RESTORE, {FIELD_RANK: "1"}, 1),
                (TASKS_WITH_NEXT_FORM[TASK_CHANGE_PRONUNCIATION], {FIELD_TOKEN: "petit"}, 1),
                (TASK_LOOK_UP, {FIELD_TOKEN: "petit"}, 1),
                (TASKS_WITH_FORM[TASK_REMOVE_TOKEN], dict(), 0)):
            with mock.patch.object(sppasDictPron, "load", autospec=True, side_effect=load) as loaded:
                self.assertNotIn("error", self.change(page, task, given))
            self.assertEqual(expected, loaded.call_count, task)

    # -----------------------------------------------------------------------

    def test_a_change_which_is_refused_or_fails(self):
        """Only the cause is answered: the dictionary, the page and its form stay as they were."""
        page = self.open("fra")
        first = FIELD_PRONUNCIATIONS.format(1)
        for task, given, said in (
                (TASK_ADD_TOKEN, {FIELD_TOKEN: "petit", first: "p-o"}, 'The dictionary already contains "petit".'),
                (TASK_ADD_TOKEN, dict(), MSG_EMPTY_TOKEN),
                (TASK_ADD_TOKEN, {FIELD_TOKEN: "pot"}, MSG_EMPTY_PRONUNCIATION),
                (TASK_REMOVE_TOKEN, {FIELD_TOKEN: "pot"}, 'The dictionary does not contain "pot".'),
                (TASK_REMOVE_PRONUNCIATION, {FIELD_TOKEN: "pot"}, 'The dictionary does not contain "pot".'),
                (TASK_ADD_PRONUNCIATION, {FIELD_TOKEN: "petit", FIELD_PRONUNCIATION: "p-t-i"},
                 '"petit" already has the pronunciation "p-t-i".')):
            self.assertEqual({"error": said}, self.change(page, task, given))

        with mock.patch.object(swappModelFolder, "write_removal", side_effect=IOError):
            self.assertEqual({"error": MSG_NOT_WRITTEN}, self.change(page, TASK_REMOVE_TOKEN, {FIELD_TOKEN: "petit"}))
        written = self.recipe.bake(swappPageFields(page).fields_of(ID_FORM))
        self.assertEqual(TestTailorphonRequests.rows_of(page), TestTailorphonRequests.rows_of(written))
        self.assertIn("fra.dict — what you see is saved", written)

        # Nothing was removed: what is sent all the same is not done. Then the rank is not in the history.
        self.assertEqual(dict(), self.change(page, TASK_RESTORE, {FIELD_RANK: "1"}))
        self.change(page, TASK_REMOVE_TOKEN, {FIELD_TOKEN: "petit"})
        self.assertEqual({"error": MSG_NOT_IN_HISTORY}, self.change(page, TASK_RESTORE, {FIELD_RANK: "2"}))

    # -----------------------------------------------------------------------

    def test_too_many_minimal_pairs(self):
        """None is kept nor shown above the limit, which is not the same one online; how many were found is said."""
        page, folder = self.changed()
        filename, saved, language, code = folder.read_state()
        dictionary = folder.read_dictionary()
        dictionary.add_pron("vol", "v-O-l")
        dictionary.add_pron("vol", "v-o-l")
        dictionary.add_pron("bol", "b-O-l")
        dictionary.add_pron("bol", "b-o-l")
        folder.write_dictionary(dictionary, filename, saved, language, code)

        self.assertEqual((100, 1000), (MINIMAL_PAIRS_ONLINE, MINIMAL_PAIRS_LOCAL))
        limit = "sppas.ui.swapp.app_tailorphon.tailorphon_controller.MINIMAL_PAIRS_{:s}"
        with mock.patch(limit.format("LOCAL"), 2):
            answered = self.ask(page, TASK_MINIMAL_PAIRS, dict())
            self.assertEqual(2, answered["dialog"].count('<th scope="row">'))
            self.assertIn('<th scope="row">bol</th><td>b-O-l|b-o-l</td><td>vol</td><td>v-O-l|v-o-l</td>',
                          answered["dialog"])
        with mock.patch(limit.format("LOCAL"), 1):
            answered = self.ask(page, TASK_MINIMAL_PAIRS, dict())
            self.assertIn("2 minimal pairs were found.", answered["dialog"])
            self.assertNotIn("<table", answered["dialog"])
            self.assertEqual(["pairs", "size"], sorted(folder.read_result()[2]))
        with mock.patch.object(swapp_settings, "served_locally", False), mock.patch(limit.format("ONLINE"), 1):
            shutil.copytree(self.space, swappDepositSettings().space)
            answered = self.ask(page, TASK_MINIMAL_PAIRS, dict())
            self.assertIn("2 minimal pairs were found.", answered["dialog"])
            self.assertNotIn("<table", answered["dialog"])

    # -----------------------------------------------------------------------

    def test_the_pronunciation_neighbors_of_a_token(self):
        """They are sought only for a token the dictionary contains: no process is started for another one."""
        page = self.show_form(self.open("fra"), TASKS_WITH_FORM[TASK_PRONUNCIATION_NEIGHBORS])
        events = swappPageFields(page).submitted("event_name", TASK_PRONUNCIATION_NEIGHBORS)
        for token in ("vol", ""):
            events[FIELD_TOKEN] = token
            with mock.patch.object(swappProcess, "start", side_effect=AssertionError):
                self.assertEqual({"error": 'The dictionary does not contain "{}".'.format(token)}, self.send(events))

        with mock.patch.object(swappModelFolder, "read_dictionary", side_effect=IOError):
            self.assertEqual({"error": MSG_NOT_READ}, self.send(events))

        # The case of the token does not matter.
        answered = self.ask(page, TASK_PRONUNCIATION_NEIGHBORS, {FIELD_TOKEN: "Petit"})
        self.assertEqual(["dialog"], list(answered))

    # -----------------------------------------------------------------------

    def test_an_action_which_is_refused_or_fails(self):
        """The cause is said in the dialog of the errors, and no dialog is answered."""
        page = self.open("fra")
        for n in ("0", "", "1.5"):
            self.assertEqual({"error": MSG_WRONG_N}, self.ask(page, TASK_DISTRIBUTION, {FIELD_N: n}))
        self.assertEqual({"error": MSG_WRONG_THRESHOLDS},
                         self.ask(page, TASK_SUSPICIOUS, {FIELD_THRESHOLDS[MORE]: ""}))

        # The dictionary is not syllabified: the unit is disabled, and nothing is done when it is sent all the same.
        self.assertEqual(dict(), self.ask(page, TASK_DISTRIBUTION, {FIELD_UNIT: UNIT_SYLLABLES}))

        events = swappPageFields(page).submitted("event_name", TASK_HOMOPHONES)
        shutil.rmtree(os.path.join(self.space, events[FIELD_DEPOSIT_FOLDER]))
        fields = self.ended(TestTailorphonRequests.place(page, self.send(events)))
        self.assertEqual({"error": MSG_NOT_READ}, self.send(fields))

        # No dictionary is open: no action is relevant.
        self.recipe.bake({"event_name": TASK_HOMOPHONES}, {"Accept": "application/json"})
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
            fields = swappPageFields(page).fields_of(ID_FORM)
            self.assertEqual([fields[FIELD_DEPOSIT_FOLDER]], os.listdir(swappDepositSettings().space))

            # The provision of files was given the same one, and transmits it too.
            self.assertEqual(fields[FIELD_DEPOSIT_FOLDER], swappPageFields(page).hidden()["deposit_folder"])
            button = page[page.index('value="{}" data-icon="import"'.format(TASK_IMPORT)):]
            self.assertTrue(button[:button.index(">")].endswith(" disabled"))

            for task in (TASK_IMPORT, TASK_TAILOR_FILE):
                answered = self.press(page, task)
                self.assertEqual(0, self.asked)
                self.assertNotIn('<dialog id="progress_dialog"', answered)
                self.assertIn('<fieldset id="{}" hidden>'.format(ID_IMPORT_PANEL), answered)
                self.assertIn('<section id="{}" hidden>'.format(ID_FILES), answered)

    # -----------------------------------------------------------------------

    def test_another_dictionary_takes_the_place_of_the_one_which_was_open(self):
        """Its language is written with it, and nothing is left of the syllables."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        self.assertEqual("fra", folder.read_state()[2])
        folder.write_syllables({"petit": [[[0, 1], [2, 3]], [[0, 2]]]}, "fra")

        self.open_from(self.press(page, TASK_OPEN), "eng")
        self.assertEqual("eng", folder.read_state()[2])
        self.assertEqual("s-m-O:-l", folder.read_dictionary().get("small"))
        self.assertEqual(1, len(folder.read_dictionary()))
        self.assertEqual((dict(), ""), folder.read_syllables())

    # -----------------------------------------------------------------------

    def test_a_dictionary_the_deposit_refuses(self):
        """It is said, and the dictionary which was open still is."""
        page = self.open("fra")
        with mock.patch.object(swappDepositSettings, "get_file_size", return_value=10):
            with mock.patch.object(swappDepositSettings, "file_size", 10):
                page = self.open_from(self.press(page, TASK_OPEN), "eng")
        self.assertIn("The dictionary eng.dict could not be loaded.", TestTailorphonRequests.said(page))
        self.assertEqual(3, page.count('<th scope="row">'))
        self.assertIn("fra.dict — what you see is saved", page)

    # -----------------------------------------------------------------------

    def test_open_a_language_without_dictionary(self):
        """It is refused in the dialog of the errors, and the page stays the same."""
        page = self.press(self.recipe.bake(dict()), TASK_OPEN)
        events = swappPageFields(page).submitted("event_name", TASK_TAILOR)
        for language in ("xxx", "../eng", ""):
            events[FIELD_OPEN_LANGUAGE] = language
            self.assertEqual({"error": MSG_NO_REFERENCE}, self.send(events))

    # -----------------------------------------------------------------------

    def test_import(self):
        """The menu shows the form; its button opens the window, and the file is loaded at once, and never written."""
        self.chosen = self.imported
        before = sorted(os.listdir(self.root))
        page = self.press(self.recipe.bake(dict()), TASK_IMPORT)
        self.assertEqual(0, self.asked)
        self.assertIn('<fieldset id="{}">'.format(ID_IMPORT_PANEL), page)
        self.assertIn('<section id="{}" hidden>'.format(ID_FILES), page)
        self.assertNotIn('<dialog id="progress_dialog"', page)
        events = swappPageFields(page).submitted("event_name", TASK_TAILOR_FILE)
        self.assertEqual("", events[FIELD_IMPORT_LANGUAGE])
        events[FIELD_IMPORT_LANGUAGE] = "fra"
        page = self.show(page, events)
        self.assertEqual(1, self.asked)
        self.assertIn("Loading mine.dict", page)

        page = self.loaded(page)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn('<tr><th scope="row">chat</th><td>S-a</td></tr>', page)
        self.assertIn(self.imported + " — what you see is saved", page)
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        self.assertEqual("fra", folder.read_state()[2])
        with open(self.imported, encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())
        self.assertEqual(sorted(before + ["mine.dump", os.path.basename(self.space)]), sorted(os.listdir(self.root)))

        # Neither a section of files is shown, nor its title.
        self.assertIn('<section id="{}" hidden>'.format(ID_FILES), page)
        self.assertNotIn("Add files", main_of(page))

        # Another file takes its place, and the window closed without any file changes nothing.
        self.chosen = os.path.join(self.dict, "eng.dict")
        page = self.loaded(self.import_file(page, "eng"))
        self.assertIn('<th scope="row">small</th>', page)
        self.assertEqual("eng", folder.read_state()[2])
        self.chosen = ""
        page = self.press(page, TASK_IMPORT)
        self.assertEqual(2, self.asked)
        events = swappPageFields(page).submitted("event_name", TASK_TAILOR_FILE)
        events[FIELD_IMPORT_LANGUAGE] = "fra"
        self.assertEqual(dict(), self.send(events))
        self.assertEqual(3, self.asked)
        self.assertEqual("eng", folder.read_state()[2])

    # -----------------------------------------------------------------------

    def test_import_without_any_window(self):
        """The machine can't open the window: the section of the files is shown, and gives the file."""
        with mock.patch.object(cfg, "feature_installed", return_value=False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.press(self.recipe.bake(dict()), TASK_IMPORT)
            self.assertIn('<section id="{}">'.format(ID_FILES), page)
            self.assertIn('id="files_input" type="file"', page)
            self.assertIn('<fieldset id="{}">'.format(ID_IMPORT_PANEL), page)
            events = swappPageFields(page).submitted("event_name", TASK_TAILOR_FILE)
            events[FIELD_IMPORT_LANGUAGE] = "fra"
            self.assertEqual({"error": MSG_ONE_EXPECTED}, self.send(events))
            with mock.patch.object(swappTailorphonModel, "get_given_files", return_value=[self.imported]):
                page = self.show(page, events)
            self.assertIn('<th scope="row">chat</th>', self.loaded(page))
        self.assertEqual(0, self.asked)

    # -----------------------------------------------------------------------

    def test_import_for_a_new_language(self):
        """Its code is written with the dictionary, and stays when it is changed."""
        self.chosen = self.imported
        page = self.loaded(self.import_new(self.recipe.bake(dict()), "gal"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn('<th scope="row">chat</th>', page)
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        self.assertEqual((self.imported, True, "", "gal"), folder.read_state())

        # The code can have uppercase letters, digits and underscores, and 8 characters.
        page = self.loaded(self.import_new(page, "Gal_2026"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual((self.imported, True, "", "Gal_2026"), folder.read_state())
        page = self.loaded(self.import_new(page, "gal"))

        self.ask(page, TASK_ADD_TOKEN, {FIELD_TOKEN: "vil", FIELD_PRONUNCIATIONS.format(1): "v i l"})
        self.assertEqual((self.imported, False, "", "gal"), folder.read_state())

        # Nothing is left of it in the form, the next time it is asked for.
        fields = swappPageFields(self.press(page, TASK_IMPORT)).submitted("event_name", TASK_TAILOR_FILE)
        self.assertEqual((LANGUAGE_OF_SPPAS, ""), (fields[FIELD_IMPORT_CHOICE], fields[FIELD_IMPORT_LANGUAGE]))
        self.assertNotIn(FIELD_IMPORT_CODE, fields)

    # -----------------------------------------------------------------------

    def test_import_without_a_language(self):
        """It is refused, and nothing is written."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), TASK_IMPORT)
        for language in ("", "xxx"):
            events = swappPageFields(page).submitted("event_name", TASK_TAILOR_FILE)
            events[FIELD_IMPORT_LANGUAGE] = language
            self.assertEqual({"error": MSG_NO_LANGUAGE}, self.send(events))
        self.assertEqual(0, self.asked)
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_import_for_a_new_language_which_is_refused(self):
        """A code is required; it is well written, and is not the one of a language of SPPAS."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), TASK_IMPORT)
        for code, expected in (("", MSG_NO_CODE), ("  ", MSG_NO_CODE), ("../gal", MSG_WRONG_CODE),
                               ("gal-bzh", MSG_WRONG_CODE), ("gal bzh", MSG_WRONG_CODE), ("gàl", MSG_WRONG_CODE),
                               ("gal.", MSG_WRONG_CODE), ("gal\u0663", MSG_WRONG_CODE),
                               ("gal_20261", MSG_WRONG_CODE), ("fra", MSG_LANGUAGE_EXISTS.format("fra")),
                               (" FRA ", MSG_LANGUAGE_EXISTS.format("fra"))):
            events = swappPageFields(page).submitted("event_name", TASK_TAILOR_FILE)
            TestTailorphonRequests.give_new_language(events, code)
            self.assertEqual({"error": expected}, self.send(events))
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_the_question_carries_a_new_language(self):
        """The dictionary which replaces the one which is not saved is written for it."""
        self.chosen = self.imported
        page, folder = self.changed()
        asked = self.import_new(page, "gal")
        self.assertIn(MSG_REPLACE, asked)
        self.assertEqual("fra", folder.read_state()[2])
        page = self.loaded(self.reply(asked, ANSWER_YES))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual((self.imported, True, "", "gal"), folder.read_state())

    # -----------------------------------------------------------------------

    def test_import_a_file_which_is_not_a_dictionary(self):
        """The failure is said, and the dictionary which was open still is."""
        with open(self.imported, "wb") as fd:
            fd.write(bytes(range(128, 256)))
        self.chosen = self.imported
        page = self.import_file(self.recipe.bake(dict()), "fra")
        fields = self.ended(page)
        fields[FIELD_IMPORT_LANGUAGE] = "fra"
        page = self.recipe.bake(fields)
        self.assertIn("The dictionary mine.dict could not be loaded.", TestTailorphonRequests.said(page))

        # The form stays, with the language which was given.
        self.assertIn('<fieldset id="{}">'.format(ID_IMPORT_PANEL), page)
        self.assertEqual("fra", swappPageFields(page).fields_of(ID_FORM)[FIELD_IMPORT_LANGUAGE])
        self.assertIn("Tailorphon shows a pronunciation dictionary", page)
        self.assertNotIn("<table", page)
        self.assertIn('data-icon="save" disabled>', page)
        self.assertIn('data-icon="export" disabled>', page)

        page = self.loaded(self.import_file(self.open("fra"), "fra"))
        self.assertIn("The dictionary mine.dict could not be loaded.", TestTailorphonRequests.said(page))
        self.assertEqual(3, page.count('<th scope="row">'))
        self.assertIn("fra.dict — what you see is saved", page)

    # -----------------------------------------------------------------------

    def test_the_question_when_the_dictionary_is_not_saved(self):
        """Nothing is replaced until the user answers yes, whether another one is opened or imported."""
        self.chosen = self.imported
        for task, field, expected in ((TASK_TAILOR, FIELD_OPEN_LANGUAGE, "small"),
                                      (TASK_TAILOR_FILE, FIELD_IMPORT_LANGUAGE, "chat")):
            page, folder = self.changed()
            self.assertIn("fra.dict — what you see is not saved", page)
            self.assertNotIn('<dialog id="{}"'.format(ID_CONFIRMATION_DIALOG), page)
            if task == TASK_TAILOR:
                page = self.press(page, TASK_OPEN)
            else:
                page = self.press(page, TASK_IMPORT)
            events = swappPageFields(page).submitted("event_name", task)
            events[field] = "eng"
            asked = self.show(page, events)
            self.assertIn('<dialog id="{}"'.format(ID_CONFIRMATION_DIALOG), asked)
            self.assertIn(MSG_REPLACE, asked)
            self.assertNotIn('<dialog id="progress_dialog"', asked)
            self.assertEqual(4, asked.count('<th scope="row">'))

            # The answer is no: nothing is replaced, and nothing is asked again.
            page = self.reply(asked, ANSWER_NO)
            self.assertNotIn(MSG_REPLACE, page)
            self.assertNotIn('<dialog id="progress_dialog"', page)
            self.assertIn("fra.dict — what you see is not saved", page)
            self.assertEqual(3, len(folder.read_dictionary()))

            # The dialog is closed without an answer: another action is done, and not the one which asked.
            page = self.press(asked, TASK_CREATE)
            self.assertIn('<fieldset id="{}">'.format(ID_CREATE_PANEL), page)
            self.assertEqual(4, page.count('<th scope="row">'))

            # The answer is yes: the task is done, with the language it carried.
            page = self.loaded(self.reply(asked, ANSWER_YES))
            self.assertEqual("", TestTailorphonRequests.said(page))
            self.assertIn('<th scope="row">{}</th>'.format(expected), page)
            self.assertEqual("eng", folder.read_state()[2])
            self.assertIn("what you see is saved", page)

    # -----------------------------------------------------------------------

    def test_nothing_else_is_done_while_a_dictionary_is_loading(self):
        """Its progress is shown again, and what would ask an action is not answered."""
        goes_on = threading.Event()

        def read_it(filename):
            goes_on.wait(10)
            return sppasDictPron(filename)

        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_tailoring.sppasDictPron", read_it):
            self.chosen = self.imported
            page = self.import_file(self.recipe.bake(dict()), "fra")
            process = swappPageFields(page).fields_of(ID_FORM)[PROCESS_FIELD]
            while len(swappProcess(process).read()[1]) == 0:
                time.sleep(0.01)
            for task in ("", TASK_IMPORT, TASK_TAILOR_FILE, TASK_OPEN):
                events = swappPageFields(page).fields_of(ID_FORM)
                events["event_bake"] = task
                shown = self.recipe.bake(events)
                self.assertEqual(process, swappPageFields(shown).fields_of(ID_FORM)[PROCESS_FIELD])
                self.assertIn("Loading mine.dict", shown)
                self.assertNotIn("<table", shown)
            for task in (TASK_TAILOR_FILE, TASK_OPEN):
                events = swappPageFields(page).fields_of(ID_FORM)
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
        page = self.recipe.bake(swappPageFields(page).fields_of(ID_FORM))
        self.assertIn(MSG_NOT_READ, TestTailorphonRequests.said(page))
        self.assertIn("Tailorphon shows a pronunciation dictionary", page)
        self.assertNotIn(FIELD_DICTIONARY, swappPageFields(page).fields_of(ID_FORM))

        # It is said once, and another dictionary can be opened.
        page = self.recipe.bake(swappPageFields(page).fields_of(ID_FORM))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(3, self.open("fra").count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def test_another_dictionary_when_the_folder_of_the_session_is_gone(self):
        """There is nothing left to replace: the dictionary is opened or imported, and no question is asked."""
        self.chosen = self.imported
        for task, form, field, expected in ((TASK_TAILOR, TASK_OPEN, FIELD_OPEN_LANGUAGE, "small"),
                                            (TASK_TAILOR_FILE, TASK_IMPORT, FIELD_IMPORT_LANGUAGE, "chat")):
            page, folder = self.changed()
            page = self.press(page, form)
            shutil.rmtree(self.space)
            events = swappPageFields(page).submitted("event_name", task)
            events[field] = "eng"
            page = self.show(page, events)
            self.assertNotIn(MSG_REPLACE, page)
            page = self.loaded(page)
            self.assertEqual("", TestTailorphonRequests.said(page))
            self.assertIn('<th scope="row">{}</th>'.format(expected), page)
            self.assertEqual(1, page.count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def test_another_dictionary_when_the_open_one_cannot_be_read(self):
        """It is said, and nothing is replaced, since its changes may not be saved."""
        self.chosen = self.imported
        for task, form, field in ((TASK_TAILOR, TASK_OPEN, FIELD_OPEN_LANGUAGE),
                                  (TASK_TAILOR_FILE, TASK_IMPORT, FIELD_IMPORT_LANGUAGE)):
            page, folder = self.changed()
            events = swappPageFields(self.press(page, form)).submitted("event_name", task)
            events[field] = "eng"
            with mock.patch.object(swappModelFolder, "read_state", side_effect=IOError):
                self.assertEqual({"error": MSG_NOT_READ}, self.send(events))
            self.assertEqual(0, self.asked)
            self.assertEqual(3, len(folder.read_dictionary()))

    # -----------------------------------------------------------------------

    def save(self, page: str) -> dict:
        """Press the button to save the dictionary, and return what the page receives."""
        return self.send(swappPageFields(page).submitted("event_name", TASK_SAVE))

    # -----------------------------------------------------------------------

    def answer(self, page: str, answered: dict, answer: str) -> dict:
        """Answer the question a page received, as TailorphonManager does, and return what the page receives.

        :param page: (str) The page the dialog of the question is put in
        :param answered: (dict) What the page received, among it the dialog
        :param answer: (str) Yes or no

        """
        events = swappPageFields(page + answered["dialog"]).submitted(FIELD_ANSWER, answer)
        events["event_name"] = events[FIELD_ASKING_TASK]

        return self.send(events)

    # -----------------------------------------------------------------------

    def reply(self, page: str, answer: str) -> str:
        """Answer the question a page shows, as TailorphonManager does, and return the page as it is then.

        :param page: (str) The page which holds the dialog of the question
        :param answer: (str) Yes or no

        """
        events = swappPageFields(page).submitted(FIELD_ANSWER, answer)
        events["event_name"] = events[FIELD_ASKING_TASK]

        return self.show(TestTailorphonRequests.without(page, ID_CONFIRMATION_DIALOG), events)

    # -----------------------------------------------------------------------

    def save_result(self, page: str, path: str, name: str) -> dict:
        """Press the button of the dialog of a result which saves it, and return what the server answers.

        :param page: (str) The page which holds the dialog
        :param path: (str) What the user writes as path, nothing when there is no field for it
        :param name: (str) What the user writes as name

        """
        events = swappPageFields(page).submitted("event_name", TASK_SAVE_RESULT)
        self.assertEqual(len(path) > 0, FIELD_PATH in events)
        if len(path) > 0:
            events[FIELD_PATH] = path
        events[FIELD_NAME] = name
        answered = self.send(events)
        if ("progress" in answered) is False:
            return answered

        self.assertEqual(["progress", "record"], sorted(answered))
        fields = dict(events)
        fields.update(self.ended(TestTailorphonRequests.place(page, answered)))
        fields[FIELD_NAME] = name
        if len(path) > 0:
            fields[FIELD_PATH] = path

        return self.send(fields)

    # -----------------------------------------------------------------------

    def test_save_a_result(self):
        """It is written with what the dialog shows, in the file the user gives; nothing is searched again."""
        page = self.open("fra")
        for task, given, expected in (
                (TASK_LOOK_UP, {FIELD_TOKEN: "petit"}, "Token;Pronunciation\npetit;p-@-t-i\npetit;p-t-i\n"),
                (TASK_DISTRIBUTION, {FIELD_N: "4"}, "N-gram;Occurrences\np-@-t-i;1\n"),
                (TASK_HOMOPHONES, dict(), "Pronunciation;Token\n"),
                (TASK_MINIMAL_PAIRS, dict(), PAIRS_CSV.split("\n")[0] + "\n"),
                (TASK_SUSPICIOUS, {"tailorphon_threshold_fewer": "0.7"},
                 "Token;Pronunciation;Why\n"
                 "petit;p-t-i;3 phonemes for 5 characters: fewer than 0.7 times as many\n"
                 "r&b;E-R;2 phonemes for 3 characters: fewer than 0.7 times as many\n")):
            shown = TestTailorphonRequests.place(page, self.ask(page, task, given))
            with mock.patch.object(swappTailorphonModel, "perform", side_effect=AssertionError):
                answered = self.save_result(shown, self.root, task + ".csv")
            self.assertEqual(["dialog"], list(answered))
            self.assertIn(os.path.join(self.root, task + ".csv"), answered["dialog"])
            with open(os.path.join(self.root, task + ".csv"), "r", encoding="utf-8") as fd:
                self.assertEqual(expected, fd.read())

            # The file which stands there is not replaced.
            self.assertEqual({"error": MSG_FILE_EXISTS.format(task + ".csv")},
                             self.save_result(shown, self.root, task + ".csv"))

        # Another action found something since then: it is not saved in place of this one.
        self.ask(page, TASK_HOMOPHONES, dict())
        self.assertEqual({"error": MSG_RESULT_NOT_SAVED}, self.save_result(shown, self.root, "other.csv"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "other.csv")))

    # -----------------------------------------------------------------------

    def test_open_without_any_language(self):
        """SPPAS provides no dictionary: the action to open one is disabled, it is said why, and no form is shown."""
        why = '<p id="{}"> {} </p>'.format(ID_OPEN_STATE, MSG_NO_DICTIONARY)
        with mock.patch.object(swappTailorphonModel, "get_langlist", return_value=list()):
            page = self.recipe.bake(dict())
            button = page.split('value="{}"'.format(TASK_OPEN))[1].split(">")[0]
            self.assertIn(' disabled aria-describedby="{}"'.format(ID_OPEN_STATE), button)
            self.assertIn("</form> " + why, " ".join(page.split()))
            self.assertEqual(dict(), self.send({"event_name": TASK_OPEN}))
            page = self.recipe.bake({"event_bake": TASK_OPEN})
            self.assertTrue(" hidden" in page.split('id="{}"'.format(ID_OPEN_PANEL))[1].split(">")[0])

        page = self.recipe.bake(dict())
        self.assertNotIn(" disabled", page.split('value="{}"'.format(TASK_OPEN))[1].split(">")[0])
        self.assertNotIn(ID_OPEN_STATE, page)

    # -----------------------------------------------------------------------

    def test_a_result_which_cannot_be_saved(self):
        """Without a name, with the name of something else than a file, or in a folder which is not there."""
        page = self.open("fra")
        shown = TestTailorphonRequests.place(page, self.ask(page, TASK_HOMOPHONES, dict()))
        for name in ("", " ", ".", "..", "a/b.csv", "../b.csv"):
            self.assertEqual({"error": MSG_WRONG_FILE_NAME}, self.save_result(shown, self.root, name))
        nowhere = os.path.join(self.root, "nowhere")
        self.assertEqual({"error": MSG_NO_PATH}, self.save_result(shown, nowhere, "a.csv"))
        events = swappPageFields(shown).submitted("event_name", TASK_SAVE_RESULT)
        events[FIELD_NAME] = "a.csv"
        self.assertEqual({"error": MSG_NO_PATH}, self.send(events))
        with mock.patch.object(swappModelConsultation, "export_result", side_effect=OSError):
            self.assertEqual({"error": MSG_RESULT_NOT_SAVED}, self.save_result(shown, self.root, "a.csv"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "a.csv")))

    # -----------------------------------------------------------------------

    def give_minimal_pairs(self) -> str:
        """Open a dictionary, give it the entries of the mockup, and return the page."""
        page, folder = self.changed()
        filename, saved, language, code = folder.read_state()
        dictionary = sppasDictPron()
        for token, pronunciation in TestTailorphonConsultation.ENTRIES:
            dictionary.add_pron(token, pronunciation)
        folder.write_dictionary(dictionary, filename, saved, language, code)

        return page

    # -----------------------------------------------------------------------

    def test_save_minimal_pairs_which_were_counted(self):
        """They are found again in a process, whose progress is shown; the file has them all."""
        page = self.give_minimal_pairs()
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_controller.MINIMAL_PAIRS_LOCAL", 1):
            shown = TestTailorphonRequests.place(page, self.ask(page, TASK_MINIMAL_PAIRS, dict()))
            events = swappPageFields(shown).submitted("event_name", TASK_SAVE_RESULT)
            events.update({FIELD_PATH: self.root, FIELD_NAME: "first.csv"})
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

            self.assertEqual({"error": MSG_FILE_EXISTS.format("third.csv")},
                             self.save_result(shown, self.root, "third.csv"))
            with mock.patch.object(swappModelConsultation, "export_minimal_pairs", side_effect=OSError):
                self.assertEqual({"error": MSG_RESULT_NOT_SAVED}, self.save_result(shown, self.root, "fourth.csv"))

    # -----------------------------------------------------------------------

    def ask_for_page(self, page: str, answered: dict) -> str:
        """Ask for the whole page the server says to, as TailorphonManager does, and return it, signed by WhakerPy.

        :param page: (str) The page the action is in
        :param answered: (dict) What the server answered, among it what is sent to ask for the page

        """
        self.assertEqual(["page"], list(answered))
        events = swappPageFields(page).fields_of(ID_FORM)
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
            shown = TestTailorphonRequests.place(page, self.ask(page, TASK_MINIMAL_PAIRS, dict()))
            saved = [self.ask_for_page(shown, self.save_result(shown, "", "kept.csv"))]
            with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_controller.MINIMAL_PAIRS_ONLINE", 1):
                shown = TestTailorphonRequests.place(page, self.ask(page, TASK_MINIMAL_PAIRS, dict()))
                saved.append(self.ask_for_page(shown, self.save_result(shown, "", "counted.csv")))
                for one, name, table in zip(saved, ("kept.csv", "counted.csv"), (True, False)):
                    said = TestTailorphonRequests.said(one, "info_dialog")
                    self.assertNotIn(self.root, said)
                    self.assertIn(' download="{}"'.format(name), said)
                    self.assertEqual(PAIRS_CSV.encode("utf-8"), self.download(one))
                    self.assertEqual("", TestTailorphonRequests.said(one))

                    # The dialog of the result stays, and the result can be saved again.
                    result = TestTailorphonRequests.said(one, ID_RESULT_DIALOG)
                    self.assertEqual(table, "<table" in result)
                    self.assertEqual(TASK_MINIMAL_PAIRS, swappPageFields(one).hidden()[FIELD_RESULT_TASK])
                    self.assertNotIn(FIELD_WRITTEN_FILE, swappPageFields(one).hidden())
                again = self.save_result(one, "", "again.csv")
                self.assertEqual(PAIRS_CSV.encode("utf-8"), self.download(self.ask_for_page(one, again)))

                # Another action found something since then: the page which is asked for again does not show it.
                events = swappPageFields(shown).fields_of(ID_FORM)
                events.update(again["page"])
                self.ask(page, TASK_HOMOPHONES, dict())
                asked = self.recipe.bake(events)
                self.assertEqual("", TestTailorphonRequests.said(asked))
                self.assertNotIn('<dialog id="{}"'.format(ID_RESULT_DIALOG), asked)
                shown = TestTailorphonRequests.place(page, self.ask(page, TASK_MINIMAL_PAIRS, dict()))

                # The name of a file of the session is refused.
                self.assertEqual({"error": MSG_RESULT_NOT_SAVED}, self.save_result(shown, "", "result.json"))

                with mock.patch.object(swappModelFolder, "accepts_size", return_value=False):
                    answered = self.ask(page, TASK_MINIMAL_PAIRS, dict())
                    self.assertIn(MSG_TOO_LARGE, answered["dialog"])
                    self.assertIn('value="{}" disabled'.format(TASK_SAVE_RESULT), answered["dialog"])
                    self.assertEqual({"error": MSG_TOO_LARGE}, self.save_result(shown, "", "large.csv"))

            size = swappDepositSettings().file_size
            self.assertTrue(swappModelFolder("").accepts_size(size))
            self.assertFalse(swappModelFolder("").accepts_size(size + 1))
        self.assertTrue(swappModelFolder("").accepts_size(size + 1))

    # -----------------------------------------------------------------------

    def test_save_an_imported_dictionary(self):
        """It is written in its file, whose path is said, and what the user sees is saved."""
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        self.change(page, TASK_ADD_TOKEN, {FIELD_TOKEN: "pot", FIELD_PRONUNCIATIONS.format(1): "p O"})
        self.assertIn("mine.dict — what you see is not saved",
                      self.recipe.bake(swappPageFields(page).fields_of(ID_FORM)))

        answered = self.save(page)
        self.assertEqual(["dialog", "footer"], sorted(answered))
        self.assertTrue(answered["dialog"].strip().startswith('<dialog id="info_dialog"'))
        self.assertIn(html.escape(self.imported), answered["dialog"])
        self.assertNotIn("<a ", answered["dialog"])
        self.assertIn("mine.dict — what you see is saved", answered["footer"])
        with open(self.imported, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\npot [pot] p O\n", fd.read())
        page = self.recipe.bake(swappPageFields(page).fields_of(ID_FORM))
        self.assertIn("mine.dict — what you see is saved", page)

        # Locally, there is no link: a page which names a written file says nothing of it.
        events = swappPageFields(page).fields_of(ID_FORM)
        events[FIELD_WRITTEN_FILE] = "mine.dict"
        self.assertEqual("", TestTailorphonRequests.said(self.recipe.bake(events), "info_dialog"))

        # Nothing is asked before another dictionary takes its place.
        self.assertIn('<th scope="row">small</th>', self.open_from(self.press(page, TASK_OPEN), "eng"))

    # -----------------------------------------------------------------------

    def test_save_a_dictionary_of_sppas(self):
        """The user is asked first; it is replaced once they answered yes, and only then."""
        reference = os.path.join(self.dict, "fra.dict")
        with open(reference, "r", encoding="utf-8") as fd:
            former = fd.read()
        page = self.open("fra")
        self.change(page, TASK_REMOVE_TOKEN, {FIELD_TOKEN: "petit"})

        asked = self.save(page)
        self.assertEqual(["dialog"], list(asked))
        self.assertIn(html.escape(MSG_REPLACE_REFERENCE.format("fra.dict")), asked["dialog"])
        self.assertEqual(dict(), self.answer(page, asked, ANSWER_NO))
        with open(reference, "r", encoding="utf-8") as fd:
            self.assertEqual(former, fd.read())
        self.assertIn("fra.dict — what you see is not saved",
                      self.recipe.bake(swappPageFields(page).fields_of(ID_FORM)))

        answered = self.answer(page, self.save(page), ANSWER_YES)
        self.assertEqual(["dialog", "footer"], sorted(answered))
        self.assertIn(html.escape(reference), answered["dialog"])
        self.assertIn("fra.dict — what you see is saved", answered["footer"])
        with open(reference, "r", encoding="utf-8") as fd:
            self.assertEqual("r&b [r&b] E R\n", fd.read())

        # It is the one which is opened then, and saving it again asks again.
        self.assertEqual(1, self.open("fra").count('<th scope="row">'))
        self.assertIn(html.escape(MSG_REPLACE_REFERENCE.format("fra.dict")), self.save(page)["dialog"])

        # An imported file can be the one of a dictionary of SPPAS, whatever the language it is given.
        self.chosen = os.path.join(self.dict, "eng.dict")
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        self.assertIn(html.escape(MSG_REPLACE_REFERENCE.format("eng.dict")), self.save(page)["dialog"])

    # -----------------------------------------------------------------------

    def test_save_online(self):
        """It is a download: the dictionaries of SPPAS stay what they are, and nothing is asked."""
        reference = os.path.join(self.dict, "fra.dict")
        with open(reference, "r", encoding="utf-8") as fd:
            former = fd.read()
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.open("fra")
            folder = swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER]
            for task, given, expected in (
                    (TASK_REMOVE_TOKEN, {FIELD_TOKEN: "petit"}, "r&b [r&b] E R\n"),
                    (TASK_ADD_PRONUNCIATION, {FIELD_TOKEN: "r&b", FIELD_PRONUNCIATION: "E-r"},
                     "r&b [r&b] E R\nr&b(2) [r&b] E r\n")):
                self.change(page, task, given)
                shown = self.ask_for_page(page, self.save(page))
                said = TestTailorphonRequests.said(shown, "info_dialog")
                self.assertNotIn(self.root, said)
                self.assertIn(' download="fra.dict"', said)
                self.assertIn("fra.dict — what you see is saved", shown)
                self.assertNotIn('<dialog id="{}"'.format(ID_RESULT_DIALOG), shown)
                self.assertEqual(expected.encode("utf-8"), self.download(shown))

                # It is said once.
                shown = self.recipe.bake(swappPageFields(shown).fields_of(ID_FORM))
                self.assertEqual("", TestTailorphonRequests.said(shown, "info_dialog"))

            # The syllables the table shows are still there.
            shown = self.syllabify(page, "fra")
            shown = self.ask_for_page(shown, self.save(shown))
            self.assertEqual(5, shown.count('<th scope="col">'))

            # The dictionary of the session is another file.
            self.assertTrue(swappModelFolder(folder).has_dictionary())
            self.assertIn("fra.dict — what you see is saved",
                          self.recipe.bake(swappPageFields(page).fields_of(ID_FORM)))
        with open(reference, "r", encoding="utf-8") as fd:
            self.assertEqual(former, fd.read())

    # -----------------------------------------------------------------------

    def test_a_dictionary_which_is_not_saved(self):
        """It is said, and what the user sees is still not saved; without a dictionary, nothing is done."""
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        self.change(page, TASK_ADD_TOKEN, {FIELD_TOKEN: "pot", FIELD_PRONUNCIATIONS.format(1): "p O"})
        with mock.patch.object(sppasDictPron, "save_as_ascii", return_value=False):
            self.assertEqual({"error": MSG_NOT_SAVED}, self.save(page))
        with open(self.imported, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())
        self.assertIn("mine.dict — what you see is not saved",
                      self.recipe.bake(swappPageFields(page).fields_of(ID_FORM)))

        events = swappPageFields(self.recipe.bake(dict())).fields_of(ID_FORM)
        events["event_name"] = TASK_SAVE
        self.assertEqual(dict(), self.send(events))

    # -----------------------------------------------------------------------

    def test_a_file_for_the_user(self):
        """It is put in the folder of the session under its name, unless it is the one of a file of the session."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        stands = folder.put_file(self.imported)
        self.assertEqual("mine.dict", os.path.basename(stands))
        with open(stands, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())

        for name in ("dictionary.dict", "dictionary.json", "syllables.json", "history.json", "result.json"):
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
            page = self.press(page, TASK_IMPORT)
        self.assertIn(MSG_NO_DEPOSIT_FOLDER, TestTailorphonRequests.said(page))
        self.assertNotIn('<dialog id="progress_dialog"', page)
        self.assertEqual(0, self.asked)

    # -----------------------------------------------------------------------

    def test_the_script_of_the_page(self):
        """It starts the two managers."""
        page = self.recipe.bake(dict())
        self.assertIn("new TailorphonManager()", page)
        self.assertIn("new SwappFiles()", page)


if __name__ == "__main__":
    unittest.main()
