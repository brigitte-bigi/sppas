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

from sppas.core.config import paths
from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis.dictpronstats import DEFAULT_THRESHOLDS
from sppas.src.analysis.dictpronstats import FAR_MORE
from sppas.src.analysis.dictpronstats import FEWER
from sppas.src.analysis.dictpronstats import MORE
from sppas.src.resources import sppasDictPron
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.swapp_core.swapps import WEB_APPLICATIONS
from sppas.ui.swapp.swapp_base.swapp_head import swappHeadNode
from sppas.ui.swapp.swapp_base.swapp_process import PROCESS_FIELD
from sppas.ui.swapp.swapp_base.swapp_process import swappProcess
from sppas.ui.swapp.swapp_base.swapp_provision import swappBaseProvision
from sppas.ui.swapp.services.deposit import swappDepositSettings
from sppas.ui.swapp.services.deposit import swappDepositSpace
from sppas.ui.swapp.services.files import swappFilesManager
from sppas.ui.swapp.services.files.files_provision import MSG_NO_DEPOSIT_FOLDER
from sppas.ui.swapp.services.files.files_view import MSG_ONE_EXPECTED
from sppas.ui.swapp.app_tailorphon import swappTailorphonWebData
from sppas.ui.swapp.app_tailorphon import swappTailorphonResponseRecipe
from sppas.ui.swapp.app_tailorphon.tailorphon_record import swappTailorphonRecord
from sppas.ui.swapp.app_tailorphon.tailorphon_view import INTERVAL_DISTANT_MS
from sppas.ui.swapp.app_tailorphon.tailorphon_view import INTERVAL_LOCAL_MS
from sppas.ui.swapp.app_tailorphon.tailorphon_view import swappTailorphonView
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_LANGUAGE_EXISTS
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_LANGUAGE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_NAME_OR_CODE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_REFERENCE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NOT_IN_HISTORY
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NOT_READ
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NOT_WRITTEN
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_REPLACE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_WRONG_CODE
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_WRONG_N
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_WRONG_THRESHOLDS
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import swappTailorphonController
from sppas.ui.swapp.app_tailorphon.tailorphon_model import swappTailorphonModel
from sppas.ui.swapp.app_tailorphon.tailorphon_provision import swappModelProvision
from sppas.ui.swapp.app_tailorphon.tailorphon_folder import swappModelFolder
from sppas.ui.swapp.app_tailorphon.tailorphon_tailoring import swappModelTailoring
from sppas.ui.swapp.app_tailorphon.tailorphon_creation import swappModelCreation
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
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappTailorphonMenu
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappConfirmationDialog
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappImportDictionaryPanel
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappOpenDictionaryPanel
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappCreateDictionaryPanel
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappLoadingPanel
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
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_IMPORT_PANEL
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_OPEN_PANEL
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
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_IMPORT_NAME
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
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_THRESHOLDS
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_TOKEN
from sppas.ui.swapp.app_tailorphon.tailorphon_record import FIELD_UNIT
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_ADD_PRONUNCIATION
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_ADD_TOKEN
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_CHANGE_PRONUNCIATION
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_DISTRIBUTION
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
        saving = swappModelSaving()
        operations = (
            (creation.create, ("fra", None, None)),
            (consultation.extract, (None,)),
            (consultation.export_tokens, (None,)),
            (consultation.export_distribution, (None,)),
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
            (saving.save, (True, True)),
            (saving.to_ipa, ()),
            (saving.create_lexicon, ())
        )
        for operation, arguments in operations:
            with self.assertRaises(NotImplementedError):
                operation(*arguments)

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
            (model.export_distribution, (None,)),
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
            (model.save, (True, True)),
            (model.to_ipa, ()),
            (model.create_lexicon, ())
        )
        for operation, arguments in operations:
            with self.assertRaises(NotImplementedError):
                operation(*arguments)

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
        """They are grouped by pronunciation; the fillers which share one are not homophones."""
        self.assertEqual(list(), self.consultation.get_homophones())
        self.assertEqual(9, len(self.folder.entries()))

        folder = FolderInMemory(self.FILLERS + (("ver", "v-E-R"), ("vers", "v-E-R-s"), ("verre", "v-E-R"),
                                                ("vers", "v-E-R"), ("os", "O-s"), ("eau", "o"), ("os", "o")))
        homophones = swappModelConsultation(folder).get_homophones()
        self.assertEqual([("o", "eau"), ("o", "os"), ("v-E-R", "ver"), ("v-E-R", "verre"), ("v-E-R", "vers")],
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

    # -----------------------------------------------------------------------

    def test_orthographic_neighbors(self):
        """Those of the mockup, with all their pronunciations; the dictionary may not contain the token."""
        self.assertEqual([("bol", "b-O-l"), ("vil", "v-i-l")], self.consultation.get_orthographic_neighbors("Vol"))
        self.assertEqual([("petit", "p-@-t-i"), ("petit", "p-t-i")],
                         self.consultation.get_orthographic_neighbors("petiz"))
        self.assertEqual(list(), self.consultation.get_orthographic_neighbors("vols"))
        self.assertEqual(9, len(self.folder.entries()))

    # -----------------------------------------------------------------------

    def test_pronunciation_neighbors(self):
        """Those of the mockup, with all their pronunciations; the dictionary has to contain the token."""
        with self.assertRaises(sppasKeyError):
            self.consultation.get_pronunciation_neighbors("val")
        self.assertEqual([("bol", "b-O-l"), ("vil", "v-i-l")], self.consultation.get_pronunciation_neighbors("Vol"))
        self.assertEqual(9, len(self.folder.entries()))

        folder = FolderInMemory((("les", "l-e"), ("les", "l-E"), ("des", "d-e"), ("des", "d-E"), ("des", "d-e-z")))
        self.assertEqual([("des", "d-e"), ("des", "d-E"), ("des", "d-e-z")],
                         swappModelConsultation(folder).get_pronunciation_neighbors("les"))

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
        self.assertEqual(expected, self.consultation.syllabify("fra"))
        syllables, language = self.folder.read_syllables()
        self.assertEqual([[0, 1], [2, 3]], syllables["petit"]["p-@-t-i"])
        self.assertEqual("fra", language)
        self.assertEqual(5, len(self.folder.entries()))

    # -----------------------------------------------------------------------

    def test_the_rules_of_the_language_are_applied(self):
        """The ones of the file, and no vowel makes no syllable."""
        folder = FolderInMemory((("patrie", "p-a-t-R-i"), ("partie", "p-a-R-t-i"), ("pst", "p-s-t")))
        rows = swappModelConsultation(folder).syllabify("fra")
        self.assertEqual(["p-a-R.t-i", "p-a.t-R-i", ""], [row[2] for row in rows])

    # -----------------------------------------------------------------------

    def test_a_language_without_rules(self):
        """It is refused, and the syllables of the dictionary stay what they were."""
        with self.assertRaises(sppasValueError):
            self.consultation.syllabify("xxx")
        self.assertEqual((dict(), ""), self.folder.read_syllables())

        self.consultation.syllabify("fra")
        with self.assertRaises(sppasValueError):
            self.consultation.syllabify("xxx")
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
        consultation = swappModelConsultation(FolderInMemory((("bol", "b-O-l"),)))
        consultation.syllabify("fra")
        self.assertEqual([("P-V-L", 1)], consultation.get_distribution(1, UNIT_SYLLABLE_CLASSES))
        self.assertEqual([("bol", "b-O-l", "b-O-l", "P-V-N", "C-V-C")], consultation.syllabify("eng"))
        self.assertEqual([("P-V-N", 1)], consultation.get_distribution(1, UNIT_SYLLABLE_CLASSES))

    # -----------------------------------------------------------------------

    def test_the_distributions(self):
        """The n-grams of syllables, of their classes and of their structures."""
        self.consultation.syllabify("fra")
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

        self.consultation.syllabify("fra")
        self.assertEqual(6, len(self.consultation.get_distribution(1, UNIT_SYLLABLES)))
        syllables, language = self.folder.read_syllables()
        syllables["petit"].pop("p-t-i")
        self.folder.write_syllables(syllables, language)
        with self.assertRaises(sppasKeyError):
            self.consultation.get_distribution(1, UNIT_SYLLABLES)

    # -----------------------------------------------------------------------

    def test_the_facade(self):
        """It gives what the domain gives."""
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_model.swappModelFolder", return_value=self.folder):
            model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        self.assertTrue(model.can_syllabify())
        self.assertEqual(2, len(model.get_syll_langlist()))
        self.assertEqual(6, len(model.syllabify("fra")))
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

    # -----------------------------------------------------------------------

    def test_a_new_language(self):
        """Its name and its code are read when it is the choice, and the language of SPPAS otherwise."""
        record = swappTailorphonRecord()
        transmitted = {FIELD_IMPORT_CHOICE: LANGUAGE_NEW, FIELD_IMPORT_LANGUAGE: "fra", FIELD_IMPORT_NAME: " Gallo ",
                       FIELD_IMPORT_CODE: " gal ", "event_bake": TASK_TAILOR_FILE}
        record.parse(transmitted)
        self.assertEqual((True, "Gallo", "gal"), (record.is_new_language(), record.get_language(), record.get_code()))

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
        """Its name and its code are given again with the answer, even if one of them is missing."""
        for name, code in (("Gallo", "gal"), ("fra", ""), ("", "")):
            record = swappTailorphonRecord()
            record.parse({FIELD_IMPORT_CHOICE: LANGUAGE_NEW, FIELD_IMPORT_NAME: name, FIELD_IMPORT_CODE: code,
                          "event_bake": TASK_TAILOR_FILE})
            record.show("question", "Is it replaced?")
            carried = record.serialize()
            self.assertEqual({FIELD_ASKING_TASK: TASK_TAILOR_FILE, FIELD_CARRIED_LANGUAGE: name,
                              FIELD_CARRIED_CODE: code}, carried)
            carried[FIELD_ANSWER] = ANSWER_YES
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual((True, name, code), (record.is_new_language(), record.get_language(), record.get_code()))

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
            swappActionForm(parent, TASK_SYLLABIFY, dict())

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

        # There is no key while the dictionary has no phoneme.
        field = swappPronunciationField(parent, "name", "Pronunciation", "", list()).serialize()
        self.assertNotIn("wexa-key-piano", field)

    # -----------------------------------------------------------------------

    def test_the_dialog_of_a_result(self):
        """The summary names it; then the table, or that nothing was found, or how many are too many."""
        parent = self.tree.body_main.identifier
        columns = ("Token", "Pronunciation")
        dialog = swappResultDialog(parent, TASK_LOOK_UP, {"token": "<b>"}, columns, [("<b>", "b-e")], 1).serialize()
        self.assertTrue(dialog.strip().startswith('<dialog id="{}" class="hidden-alert"'.format(ID_RESULT_DIALOG)))
        self.assertIn('aria-labelledby="{}_h"'.format(ID_RESULT_DIALOG), dialog)
        self.assertIn('<h2 id="{}_h">'.format(ID_RESULT_DIALOG), dialog)
        self.assertIn("Look up a token: &lt;b&gt;", dialog)
        self.assertIn('<tr><th scope="row">&lt;b&gt;</th><td>b-e</td></tr>', dialog)

        dialog = swappResultDialog(parent, TASK_LOOK_UP, {"token": "<b>"}, columns, list(), 0).serialize()
        self.assertIn("The dictionary does not contain &quot;&lt;b&gt;&quot;.", dialog)
        self.assertNotIn("<table", dialog)

        dialog = swappResultDialog(parent, TASK_DISTRIBUTION, {"n": 3, "unit": UNIT_PHONEMES}, columns, list(),
                                   0).serialize()
        self.assertIn("Compute a distribution: n = 3, phonemes", dialog)
        self.assertIn("Nothing was found.", dialog)

        dialog = swappResultDialog(parent, TASK_MINIMAL_PAIRS, dict(), columns, list(), 301).serialize()
        self.assertIn("Find the minimal pairs", dialog)
        self.assertIn("301 minimal pairs were found.", dialog)
        self.assertNotIn("<table", dialog)

    # -----------------------------------------------------------------------

    def test_the_progress_of_a_loading(self):
        """What is loading, where it stands, and the process, whose name belongs to the form."""
        panel = swappLoadingPanel(self.tree.body_main.identifier, 'Loading "a".dict', "process.json").serialize()
        self.assertIn('id="progress_section"', panel)
        self.assertIn('aria-label="Loading &quot;a&quot;.dict"', panel)
        self.assertEqual({PROCESS_FIELD: "process.json"}, swappPageFields(panel).fields_of(ID_FORM))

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
        menu = swappTailorphonMenu(self.tree.body_main.identifier, relevant, "").serialize()
        menu_start = '<form id="{}" method="post" class="wrap-panel" aria-label="Menu of Tailorphon" novalidate>'
        menu_start = menu_start.format(ID_FORM)
        self.assertTrue(menu.strip().startswith(menu_start))
        self.assertEqual(5, menu.count("<button"))
        import_parts = ID_FILES + " " + ID_IMPORT_PANEL
        positions = (
            menu.find(button.format(TASK_IMPORT, "import", disclosure.format(import_parts, "false"))),
            menu.find(alone.format(TASK_OPEN, "open", disclosure.format(ID_OPEN_PANEL, "false"))),
            menu.find(alone.format(TASK_CREATE, "add", disclosure.format(ID_CREATE_PANEL, "false"))),
            menu.find(button.format(TASK_SAVE, "save", " disabled")),
            menu.find(button.format(TASK_EXPORT, "export", " disabled"))
        )
        for position in positions:
            self.assertGreaterEqual(position, 0)
        self.assertEqual(sorted(positions), list(positions))

        # The button of the part the user asked for says that it is shown.
        menu = swappTailorphonMenu(self.tree.body_main.identifier, relevant, TASK_OPEN).serialize()
        self.assertIn(alone.format(TASK_OPEN, "open", disclosure.format(ID_OPEN_PANEL, "true")), menu)
        self.assertEqual(1, menu.count('aria-expanded="true"'))

        menu = swappTailorphonMenu(self.tree.body_main.identifier, relevant, TASK_IMPORT).serialize()
        self.assertIn(button.format(TASK_IMPORT, "import", disclosure.format(import_parts, "true")), menu)
        self.assertEqual(1, menu.count('aria-expanded="true"'))

        menu = swappTailorphonMenu(self.tree.body_main.identifier, [TASK_SAVE, TASK_EXPORT], "").serialize()
        self.assertIn(button.format(TASK_SAVE, "save", ""), menu)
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
        """The choice, the languages, none being chosen, the name, the code and the button; all belong to the form."""
        parent = self.tree.body_main.identifier
        panel = swappImportDictionaryPanel(parent, ["eng", "fra"], True, dict()).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}">'.format(ID_IMPORT_PANEL)))
        self.assertIn("Import a dictionary", panel)
        self.assertIn('class="toggle-group" role="radiogroup" aria-label=', panel)
        self.assertEqual(2, panel.count('type="radio"'))
        for identifier in (ID_IMPORT_LANGUAGE, FIELD_IMPORT_NAME, FIELD_IMPORT_CODE):
            self.assertIn('<label for="{}">'.format(identifier), panel)
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(ID_IMPORT_LANGUAGE, ID_FORM), panel)
        self.assertIn('<option value="">', panel)
        self.assertIn('<option value="eng">', panel)
        self.assertIn('<option value="fra">', panel)
        self.assertNotIn("selected", panel)
        self.assertIn('<button type="submit" form="{}" name="event_bake" value="{}">'.format(ID_FORM,
                                                                                            TASK_TAILOR_FILE), panel)

        # What does not belong to the choice is disabled, and is not sent.
        self.assertEqual({FIELD_IMPORT_CHOICE: LANGUAGE_OF_SPPAS, FIELD_IMPORT_LANGUAGE: ""},
                         swappPageFields(panel).fields_of(ID_FORM))

        # Hidden until the user asks for it with the menu.
        panel = swappImportDictionaryPanel(parent, list(), False, dict()).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}" hidden>'.format(ID_IMPORT_PANEL)))

    # -----------------------------------------------------------------------

    def test_the_action_to_import_a_dictionary_with_what_was_given(self):
        """The language of SPPAS is chosen, or the name and the code of the new one are written."""
        parent = self.tree.body_main.identifier
        given = {"new": False, "language": "fra", "code": ""}
        panel = swappImportDictionaryPanel(parent, ["eng", "fra"], True, given).serialize()
        self.assertIn('<option value="fra" selected>', panel)
        self.assertEqual(1, panel.count("selected"))

        given = {"new": True, "language": 'G"<allo', "code": "FRA"}
        panel = swappImportDictionaryPanel(parent, ["eng", "fra"], True, given).serialize()
        self.assertNotIn("selected", panel)
        self.assertEqual({FIELD_IMPORT_CHOICE: LANGUAGE_NEW, FIELD_IMPORT_NAME: 'G"<allo', FIELD_IMPORT_CODE: "FRA"},
                         swappPageFields(panel).fields_of(ID_FORM))

    # -----------------------------------------------------------------------

    def test_the_action_to_open_a_dictionary(self):
        """The languages given, and the button; every field belongs to the form."""
        panel = swappOpenDictionaryPanel(self.tree.body_main.identifier, ["eng", "fra"], True).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}">'.format(ID_OPEN_PANEL)))
        self.assertIn('<label for="{}">'.format(ID_OPEN_LANGUAGE), panel)
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(ID_OPEN_LANGUAGE, ID_FORM), panel)
        self.assertIn('<option value="eng">', panel)
        self.assertIn('<option value="fra">', panel)
        self.assertIn('<button type="submit" form="{}" name="event_bake" value="{}">'.format(ID_FORM, TASK_TAILOR),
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

        The form of an action is answered alone: it is put in the page as
        TailorphonManager does.

        """
        if task in (TASK_OPEN, TASK_CREATE):
            return self.show_form(page, task)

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

    def loaded(self, page: str) -> str:
        """Wait for the end of the loading, then ask for the page as TailorphonManager does."""
        fields = swappPageFields(page).fields_of(ID_FORM)
        waited = 0
        while swappProcess(fields[PROCESS_FIELD]).read()[3] is False:
            self.assertLess(waited, 200)
            waited += 1
            time.sleep(0.05)

        return self.recipe.bake(fields)

    # -----------------------------------------------------------------------

    def open(self, language: str) -> str:
        """Open the dictionary of a language, and return the page which shows it."""
        page = self.press(self.recipe.bake(dict()), TASK_OPEN)
        events = swappPageFields(page).submitted("event_bake", TASK_TAILOR)
        self.assertIn(FIELD_OPEN_LANGUAGE, events)
        events[FIELD_OPEN_LANGUAGE] = language

        return self.loaded(self.recipe.bake(events))

    # -----------------------------------------------------------------------

    def import_file(self, page: str, language: str) -> str:
        """Import the file the test chose, and return the page which shows its progress, or why there is none."""
        events = swappPageFields(self.press(page, TASK_IMPORT)).submitted("event_bake", TASK_TAILOR_FILE)
        self.assertIn(FIELD_IMPORT_LANGUAGE, events)
        events[FIELD_IMPORT_LANGUAGE] = language

        return self.recipe.bake(events)

    # -----------------------------------------------------------------------

    @staticmethod
    def give_new_language(events: dict, name: str, code: str) -> None:
        """Write a new language in the fields of the action to import a dictionary, as TailorphonManager has them sent.

        :param events: (dict) What the form sends, which is changed
        :param name: (str) The name of the language
        :param code: (str) The code of the language

        """
        events[FIELD_IMPORT_CHOICE] = LANGUAGE_NEW
        events.pop(FIELD_IMPORT_LANGUAGE, None)
        events[FIELD_IMPORT_NAME] = name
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
        """Its progress, then its table and its file; the dictionary of SPPAS is read and never written."""
        page = self.press(self.recipe.bake(dict()), TASK_OPEN)
        fields = swappPageFields(page)
        events = fields.submitted("event_bake", TASK_TAILOR)
        self.assertIn(events[FIELD_OPEN_LANGUAGE], ("eng", "fra"))
        events[FIELD_OPEN_LANGUAGE] = "fra"

        page = self.recipe.bake(events)
        self.assertIn('id="progress_section"', page)
        self.assertIn("Loading fra.dict", page)
        self.assertNotIn("<table", page)

        page = self.loaded(page)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertNotIn('id="progress_section"', page)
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
        events = swappPageFields(page).submitted("event_bake", TASK_TAILOR)
        events[FIELD_OPEN_LANGUAGE] = "eng"
        page = self.loaded(self.recipe.bake(events))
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

        return self.send(events)

    # -----------------------------------------------------------------------

    def test_the_actions_are_shown_with_the_dictionary(self):
        """Hidden at first and while it is loading, then shown; a treatment which is not written is disabled."""
        hidden = '<section id="{}" aria-label="Actions on the dictionary" hidden>'.format(ID_ACTION_BAR)
        shown = '<section id="{}" aria-label="Actions on the dictionary">'.format(ID_ACTION_BAR)
        page = self.press(self.recipe.bake(dict()), TASK_OPEN)
        self.assertIn(hidden, page)
        page = self.recipe.bake(swappPageFields(page).submitted("event_bake", TASK_TAILOR))
        self.assertIn('id="progress_section"', page)
        self.assertIn(hidden, page)
        page = self.loaded(page)
        self.assertIn(shown, page)
        self.assertNotIn('<fieldset id="{}">'.format(ID_ACTION_FORM), page)

        button = page[page.index('value="{}"'.format(TASK_SYLLABIFY)):]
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
        self.assertIn(restore, answered["relevant"])
        page = self.assert_changed(page, answered)
        answered = self.change(page, TASK_RESTORE, {FIELD_RANK: "1"})
        self.assertEqual("r&b", answered["rows"][0]["token"])
        self.assertEqual(0, answered["form"].count("<option"))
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
        """None is shown above the limit, which is not the same one online; how many were found is said."""
        page, folder = self.changed()
        filename, saved, language, code = folder.read_state()
        dictionary = folder.read_dictionary()
        dictionary.add_pron("vol", "v-O-l")
        dictionary.add_pron("bol", "b-O-l")
        folder.write_dictionary(dictionary, filename, saved, language, code)

        limit = "sppas.ui.swapp.app_tailorphon.tailorphon_controller.MINIMAL_PAIRS_{:s}"
        with mock.patch(limit.format("LOCAL"), 2):
            answered = self.ask(page, TASK_MINIMAL_PAIRS, dict())
            self.assertEqual(2, answered["dialog"].count('<th scope="row">'))
        with mock.patch(limit.format("LOCAL"), 1):
            answered = self.ask(page, TASK_MINIMAL_PAIRS, dict())
            self.assertIn("2 minimal pairs were found.", answered["dialog"])
            self.assertNotIn("<table", answered["dialog"])
        with mock.patch.object(swapp_settings, "served_locally", False), mock.patch(limit.format("ONLINE"), 1):
            shutil.copytree(self.space, swappDepositSettings().space)
            self.assertNotIn("<table", self.ask(page, TASK_MINIMAL_PAIRS, dict())["dialog"])

    # -----------------------------------------------------------------------

    def test_an_action_which_is_refused_or_fails(self):
        """The cause is said in the dialog of the errors, and no dialog is answered."""
        page = self.open("fra")
        self.assertEqual({"error": 'The dictionary does not contain "vol".'},
                         self.ask(page, TASK_PRONUNCIATION_NEIGHBORS, {FIELD_TOKEN: "vol"}))
        for n in ("0", "", "1.5"):
            self.assertEqual({"error": MSG_WRONG_N}, self.ask(page, TASK_DISTRIBUTION, {FIELD_N: n}))
        self.assertEqual({"error": MSG_WRONG_THRESHOLDS},
                         self.ask(page, TASK_SUSPICIOUS, {FIELD_THRESHOLDS[MORE]: ""}))

        # The dictionary is not syllabified: the unit is disabled, and nothing is done when it is sent all the same.
        self.assertEqual(dict(), self.ask(page, TASK_DISTRIBUTION, {FIELD_UNIT: UNIT_SYLLABLES}))

        events = swappPageFields(page).submitted("event_name", TASK_HOMOPHONES)
        shutil.rmtree(os.path.join(self.space, events[FIELD_DEPOSIT_FOLDER]))
        self.recipe.bake(events, {"Accept": "application/json"})
        self.assertEqual({"error": MSG_NOT_READ}, json.loads(self.recipe.get_data()))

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
                self.assertNotIn('id="progress_section"', answered)
                self.assertIn('<fieldset id="{}" hidden>'.format(ID_IMPORT_PANEL), answered)
                self.assertIn('<section id="{}" hidden>'.format(ID_FILES), answered)

    # -----------------------------------------------------------------------

    def test_another_dictionary_takes_the_place_of_the_one_which_was_open(self):
        """Its language is written with it, and nothing is left of the syllables."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        self.assertEqual("fra", folder.read_state()[2])
        folder.write_syllables({"petit": [[[0, 1], [2, 3]], [[0, 2]]]}, "fra")

        events = swappPageFields(self.press(page, TASK_OPEN)).submitted("event_bake", TASK_TAILOR)
        events[FIELD_OPEN_LANGUAGE] = "eng"
        self.loaded(self.recipe.bake(events))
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
                events = swappPageFields(self.press(page, TASK_OPEN)).submitted("event_bake", TASK_TAILOR)
                events[FIELD_OPEN_LANGUAGE] = "eng"
                page = self.loaded(self.recipe.bake(events))
        self.assertIn("The dictionary eng.dict could not be loaded.", TestTailorphonRequests.said(page))
        self.assertEqual(3, page.count('<th scope="row">'))
        self.assertIn("fra.dict — what you see is saved", page)

    # -----------------------------------------------------------------------

    def test_open_a_language_without_dictionary(self):
        """It is refused in the dialog of the errors, and the form stays."""
        events = swappPageFields(self.press(self.recipe.bake(dict()), TASK_OPEN)).submitted("event_bake", TASK_TAILOR)
        for language in ("xxx", "../eng", ""):
            events[FIELD_OPEN_LANGUAGE] = language
            page = self.recipe.bake(events)
            self.assertIn(MSG_NO_REFERENCE, TestTailorphonRequests.said(page))
            self.assertIn('<fieldset id="{}">'.format(ID_OPEN_PANEL), page)
            self.assertNotIn('id="progress_section"', page)

    # -----------------------------------------------------------------------

    def test_import(self):
        """The menu opens the window, for one file; the button loads it, with its language; it is never written."""
        self.chosen = self.imported
        before = sorted(os.listdir(self.root))
        page = self.press(self.recipe.bake(dict()), TASK_IMPORT)
        self.assertEqual(1, self.asked)
        self.assertIn('<fieldset id="{}">'.format(ID_IMPORT_PANEL), page)
        self.assertNotIn('id="progress_section"', page)
        events = swappPageFields(page).submitted("event_bake", TASK_TAILOR_FILE)
        self.assertEqual("", events[FIELD_IMPORT_LANGUAGE])
        events[FIELD_IMPORT_LANGUAGE] = "fra"
        page = self.recipe.bake(events)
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
        self.assertEqual(3, self.asked)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn('<th scope="row">small</th>', page)
        self.assertIn('<section id="{}" hidden>'.format(ID_FILES), page)

        # No file was given: it is said, and the action stays.
        page = self.press(page, TASK_TAILOR_FILE)
        self.assertIn(MSG_ONE_EXPECTED, TestTailorphonRequests.said(page))
        self.assertIn('<fieldset id="{}">'.format(ID_IMPORT_PANEL), page)
        self.assertIn('<th scope="row">small</th>', page)

    # -----------------------------------------------------------------------

    def test_import_for_a_new_language(self):
        """Its name and its code are written with the dictionary, and stay when it is changed."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), TASK_IMPORT)
        events = swappPageFields(page).submitted("event_bake", TASK_TAILOR_FILE)
        TestTailorphonRequests.give_new_language(events, "Gallo", "gal")
        page = self.loaded(self.recipe.bake(events))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn('<th scope="row">chat</th>', page)
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        self.assertEqual((self.imported, True, "Gallo", "gal"), folder.read_state())

        # The code can have uppercase letters, digits and underscores, and 8 characters.
        events = swappPageFields(self.press(page, TASK_IMPORT)).submitted("event_bake", TASK_TAILOR_FILE)
        TestTailorphonRequests.give_new_language(events, "Gallo de l'est", "Gal_2026")
        page = self.loaded(self.recipe.bake(events))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual((self.imported, True, "Gallo de l'est", "Gal_2026"), folder.read_state())
        events = swappPageFields(self.press(page, TASK_IMPORT)).submitted("event_bake", TASK_TAILOR_FILE)
        TestTailorphonRequests.give_new_language(events, "Gallo", "gal")
        page = self.loaded(self.recipe.bake(events))

        self.ask(page, TASK_ADD_TOKEN, {FIELD_TOKEN: "vil", FIELD_PRONUNCIATIONS.format(1): "v i l"})
        self.assertEqual((self.imported, False, "Gallo", "gal"), folder.read_state())

        # Nothing is left of it in the form, the next time it is asked for.
        fields = swappPageFields(self.press(page, TASK_IMPORT)).submitted("event_bake", TASK_TAILOR_FILE)
        self.assertEqual((LANGUAGE_OF_SPPAS, ""), (fields[FIELD_IMPORT_CHOICE], fields[FIELD_IMPORT_LANGUAGE]))
        self.assertNotIn(FIELD_IMPORT_NAME, fields)

    # -----------------------------------------------------------------------

    def test_import_without_a_language(self):
        """It is refused, nothing is written, and the form stays."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), TASK_IMPORT)
        for language in ("", "xxx"):
            events = swappPageFields(page).submitted("event_bake", TASK_TAILOR_FILE)
            events[FIELD_IMPORT_LANGUAGE] = language
            page = self.recipe.bake(events)
            self.assertIn(MSG_NO_LANGUAGE, TestTailorphonRequests.said(page))
            self.assertIn('<fieldset id="{}">'.format(ID_IMPORT_PANEL), page)
            self.assertNotIn('id="progress_section"', page)
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_import_for_a_new_language_which_is_refused(self):
        """A name and a code are required; the code is well written, and is not the one of a language of SPPAS."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), TASK_IMPORT)
        for name, code, expected in (("", "gal", MSG_NO_NAME_OR_CODE), ("fra", "", MSG_NO_NAME_OR_CODE),
                                     ("Gallo", "  ", MSG_NO_NAME_OR_CODE),
                                     ("Gallo", "../gal", MSG_WRONG_CODE), ("Gallo", "gal-bzh", MSG_WRONG_CODE),
                                     ("Gallo", "gal bzh", MSG_WRONG_CODE), ("Gallo", "gàl", MSG_WRONG_CODE),
                                     ("Gallo", "gal.", MSG_WRONG_CODE), ("Gallo", "gal\u0663", MSG_WRONG_CODE),
                                     ("Gallo", "gal_20261", MSG_WRONG_CODE),
                                     ("Gallo", "fra", MSG_LANGUAGE_EXISTS.format("fra")),
                                     ("Gallo", " FRA ", MSG_LANGUAGE_EXISTS.format("fra"))):
            events = swappPageFields(page).submitted("event_bake", TASK_TAILOR_FILE)
            TestTailorphonRequests.give_new_language(events, name, code)
            page = self.recipe.bake(events)
            self.assertIn(html.escape(expected), TestTailorphonRequests.said(page))
            self.assertNotIn('id="progress_section"', page)

            # What the user wrote stays in the form.
            fields = swappPageFields(page).submitted("event_bake", TASK_TAILOR_FILE)
            self.assertEqual((LANGUAGE_NEW, name, code.strip()),
                             (fields[FIELD_IMPORT_CHOICE], fields[FIELD_IMPORT_NAME], fields[FIELD_IMPORT_CODE]))
        folder = swappModelFolder(swappPageFields(page).fields_of(ID_FORM)[FIELD_DEPOSIT_FOLDER])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_the_question_carries_a_new_language(self):
        """The dictionary which replaces the one which is not saved is written for it."""
        self.chosen = self.imported
        page, folder = self.changed()
        events = swappPageFields(self.press(page, TASK_IMPORT)).submitted("event_bake", TASK_TAILOR_FILE)
        TestTailorphonRequests.give_new_language(events, "Gallo", "gal")
        asked = self.recipe.bake(events)
        self.assertIn(MSG_REPLACE, asked)
        self.assertEqual("fra", folder.read_state()[2])
        page = self.loaded(self.recipe.bake(swappPageFields(asked).submitted(FIELD_ANSWER, ANSWER_YES)))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual((self.imported, True, "Gallo", "gal"), folder.read_state())

    # -----------------------------------------------------------------------

    def test_import_a_file_which_is_not_a_dictionary(self):
        """The failure is said, and the dictionary which was open still is."""
        with open(self.imported, "wb") as fd:
            fd.write(bytes(range(128, 256)))
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        self.assertIn("The dictionary mine.dict could not be loaded.", TestTailorphonRequests.said(page))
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
            events = swappPageFields(page).submitted("event_bake", task)
            events[field] = "eng"
            asked = self.recipe.bake(events)
            self.assertIn('<dialog id="{}"'.format(ID_CONFIRMATION_DIALOG), asked)
            self.assertIn(MSG_REPLACE, asked)
            self.assertNotIn('id="progress_section"', asked)
            self.assertEqual(4, asked.count('<th scope="row">'))

            # The answer is no: nothing is replaced, and nothing is asked again.
            page = self.recipe.bake(swappPageFields(asked).submitted(FIELD_ANSWER, ANSWER_NO))
            self.assertNotIn(MSG_REPLACE, page)
            self.assertNotIn('id="progress_section"', page)
            self.assertIn("fra.dict — what you see is not saved", page)
            self.assertEqual(3, len(folder.read_dictionary()))

            # The dialog is closed without an answer: another action is done, and not the one which asked.
            page = self.press(asked, TASK_CREATE)
            self.assertIn('<fieldset id="{}">'.format(ID_CREATE_PANEL), page)
            self.assertEqual(4, page.count('<th scope="row">'))

            # The answer is yes: the task is done, with the language it carried.
            page = self.loaded(self.recipe.bake(swappPageFields(asked).submitted(FIELD_ANSWER, ANSWER_YES)))
            self.assertEqual("", TestTailorphonRequests.said(page))
            self.assertIn('<th scope="row">{}</th>'.format(expected), page)
            self.assertEqual("eng", folder.read_state()[2])
            self.assertIn("what you see is saved", page)

    # -----------------------------------------------------------------------

    def test_nothing_else_is_done_while_a_dictionary_is_loading(self):
        """Every action is disabled, and what would ask one is not answered."""
        goes_on = threading.Event()

        def read_it(filename):
            goes_on.wait(10)
            return sppasDictPron(filename)

        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_tailoring.sppasDictPron", read_it):
            self.chosen = self.imported
            page = self.import_file(self.recipe.bake(dict()), "fra")
            for task in ("", TASK_IMPORT, TASK_TAILOR_FILE, TASK_OPEN):
                events = swappPageFields(page).fields_of(ID_FORM)
                events["event_bake"] = task
                page = self.recipe.bake(events)
                self.assertIn("Loading mine.dict", page)
                self.assertEqual(5, main_of(page).split("</form>")[0].count(" disabled>"))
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

    def test_no_deposit_folder_is_left(self):
        """It is said, and nothing is loaded."""
        self.chosen = self.imported
        page = self.recipe.bake(dict())
        with mock.patch.object(swappDepositSpace, "ask_for_deposit_folder", return_value=("", 60.)):
            page = self.press(page, TASK_IMPORT)
        self.assertIn(MSG_NO_DEPOSIT_FOLDER, TestTailorphonRequests.said(page))
        self.assertNotIn('id="progress_section"', page)
        self.assertEqual(0, self.asked)

    # -----------------------------------------------------------------------

    def test_the_script_of_the_page(self):
        """It starts the two managers, and the page asks more often when the server is the local one."""
        page = self.recipe.bake(dict())
        self.assertIn("new TailorphonManager({:d})".format(INTERVAL_LOCAL_MS), page)
        self.assertIn("new SwappFiles()", page)
        with mock.patch.object(swapp_settings, "served_locally", False):
            page = swappTailorphonResponseRecipe().bake(dict())
            self.assertIn("new TailorphonManager({:d})".format(INTERVAL_DISTANT_MS), page)


if __name__ == "__main__":
    unittest.main()
