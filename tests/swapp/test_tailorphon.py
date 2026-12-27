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
from sppas.src.filters import sppasStringComparator
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_distribution import MSG_WRONG_N
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_distribution import swappDistributionSearch
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_extraction import MSG_SYLLABLES_EXPECTED
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_extraction import swappExtractionSearch
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_homophones import swappHomophonesSearch
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_lookup import swappLookUpSearch
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_minimalpairs import swappMinimalPairsSearch
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_orthographic import swappOrthographicSearch
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_pronunciation import swappPronunciationSearch
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_searches import swappSearches
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_suspicious import MSG_WRONG_THRESHOLDS
from sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_suspicious import swappSuspiciousSearch
from sppas.ui.swapp.app_tailorphon.model.tailorphon_consultation import MSG_NOT_SYLLABIFIED
from sppas.ui.swapp.app_tailorphon.model.tailorphon_consultation import MSG_SYLLABIFYING
from sppas.ui.swapp.app_tailorphon.model.tailorphon_consultation import swappModelConsultation
from sppas.ui.swapp.app_tailorphon.model.tailorphon_corpus import swappModelCorpus
from sppas.ui.swapp.app_tailorphon.model.tailorphon_filters import swappPronunciationFilters
from sppas.ui.swapp.app_tailorphon.model.tailorphon_folder import swappModelFolder
from sppas.ui.swapp.app_tailorphon.model.tailorphon_loading import MSG_TOO_LARGE_DICTIONARY
from sppas.ui.swapp.app_tailorphon.model.tailorphon_modification import MSG_EMPTY_PRONUNCIATION
from sppas.ui.swapp.app_tailorphon.model.tailorphon_modification import MSG_EMPTY_TOKEN
from sppas.ui.swapp.app_tailorphon.model.tailorphon_modification import MSG_NOT_IN_HISTORY
from sppas.ui.swapp.app_tailorphon.model.tailorphon_modification import swappModelModification
from sppas.ui.swapp.app_tailorphon.model.tailorphon_provision import swappModelProvision
from sppas.ui.swapp.app_tailorphon.model.tailorphon_rule import swappPhonologicalRule
from sppas.ui.swapp.app_tailorphon.model.tailorphon_rules import swappModelRules
from sppas.ui.swapp.app_tailorphon.model.tailorphon_saving import swappModelSaving
from sppas.ui.swapp.app_tailorphon.model.tailorphon_suggestion import swappModelSuggestion
from sppas.ui.swapp.app_tailorphon.model.tailorphon_tailoring import swappModelTailoring
from sppas.ui.swapp.app_tailorphon.model.tailorphon_verification import swappModelVerification
from sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_actionform import swappActionForm
from sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_actionforms import swappActionForms
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_actionbar import swappActionBar
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_columnchooser import swappColumnChooser
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_confirmationdialog import swappConfirmationDialog
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_createpanel import swappCreateDictionaryPanel
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_criteriasection import swappCriteriaSection
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_dictionarytable import swappDictionaryTable
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_footer import swappDictionaryFooter
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_importpanel import MSG_NO_LANGUAGE
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_importpanel import MSG_NO_PHONEMES
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_importpanel import swappImportDictionaryPanel
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_menu import swappTailorphonMenu
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_openpanel import swappOpenDictionaryPanel
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_pronunciationfield import swappPronunciationField
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_resultdialog import swappResultDialog
from sppas.ui.swapp.app_tailorphon.nodes.tailorphon_resulttable import swappResultTable
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import MSG_NO_DICTIONARY
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import swappTailorphonController
from sppas.ui.swapp.app_tailorphon.tailorphon_model import swappTailorphonModel
from sppas.ui.swapp.app_tailorphon.tailorphon_record import swappTailorphonRecord
from sppas.ui.swapp.app_tailorphon.tailorphon_view import swappTailorphonView
from sppas.ui.swapp.app_tailorphon.tasks.tailorphon_loadingtask import MSG_LANGUAGE_EXISTS
from sppas.ui.swapp.app_tailorphon.tasks.tailorphon_loadingtask import MSG_NO_CODE
from sppas.ui.swapp.app_tailorphon.tasks.tailorphon_loadingtask import MSG_REPLACE
from sppas.ui.swapp.app_tailorphon.tasks.tailorphon_loadingtask import MSG_WRONG_CODE
from sppas.ui.swapp.app_tailorphon.tasks.tailorphon_savetask import MSG_REPLACE_REFERENCE
from sppas.ui.swapp.app_tailorphon.tasks.tailorphon_syllabifytask import MSG_NO_SYLLABIFICATION
from sppas.ui.swapp.app_tailorphon.tasks.tailorphon_writingtask import MSG_NO_PATH
from sppas.ui.swapp.app_tailorphon.tasks.tailorphon_writingtask import MSG_WRONG_FILE_NAME
from sppas.ui.swapp.app_tailorphon.types.tailorphon_actions import swappActions
from sppas.ui.swapp.app_tailorphon.types.tailorphon_answers import swappAnswers
from sppas.ui.swapp.app_tailorphon.types.tailorphon_columns import swappColumns
from sppas.ui.swapp.app_tailorphon.types.tailorphon_created import swappCreatedSources
from sppas.ui.swapp.app_tailorphon.types.tailorphon_criteria import swappCriteria
from sppas.ui.swapp.app_tailorphon.types.tailorphon_criterion import swappCriterion
from sppas.ui.swapp.app_tailorphon.types.tailorphon_existingfile import MSG_FILE_EXISTS
from sppas.ui.swapp.app_tailorphon.types.tailorphon_existingfile import swappExistingFile
from sppas.ui.swapp.app_tailorphon.types.tailorphon_failures import swappFailures
from sppas.ui.swapp.app_tailorphon.types.tailorphon_fields import swappFields
from sppas.ui.swapp.app_tailorphon.types.tailorphon_foundresult import swappFoundResult
from sppas.ui.swapp.app_tailorphon.types.tailorphon_functions import swappFunctions
from sppas.ui.swapp.app_tailorphon.types.tailorphon_history import swappHistory
from sppas.ui.swapp.app_tailorphon.types.tailorphon_identifiers import swappIdentifiers
from sppas.ui.swapp.app_tailorphon.types.tailorphon_imported import swappImportedSources
from sppas.ui.swapp.app_tailorphon.types.tailorphon_languagechoices import swappLanguageChoices
from sppas.ui.swapp.app_tailorphon.types.tailorphon_menuactions import swappMenuActions
from sppas.ui.swapp.app_tailorphon.types.tailorphon_origin import swappDictionaryOrigin
from sppas.ui.swapp.app_tailorphon.types.tailorphon_proposedchange import swappProposedChange
from sppas.ui.swapp.app_tailorphon.types.tailorphon_proposedcriteria import swappProposedCriteria
from sppas.ui.swapp.app_tailorphon.types.tailorphon_refusedaction import swappRefusedAction
from sppas.ui.swapp.app_tailorphon.types.tailorphon_resources import swappResources
from sppas.ui.swapp.app_tailorphon.types.tailorphon_result import swappResult
from sppas.ui.swapp.app_tailorphon.types.tailorphon_state import swappDictionaryState
from sppas.ui.swapp.app_tailorphon.types.tailorphon_syllables import swappSyllables
from sppas.ui.swapp.app_tailorphon.types.tailorphon_tasks import swappTasks
from sppas.ui.swapp.app_tailorphon.types.tailorphon_thresholds import swappThresholds
from sppas.ui.swapp.app_tailorphon.types.tailorphon_toolargefile import swappTooLargeFile
from sppas.ui.swapp.app_tailorphon.types.tailorphon_units import swappUnits
from sppas.ui.swapp.app_tailorphon.types.tailorphon_unknowntoken import swappUnknownToken
from sppas.ui.swapp.services.filters.filters_acceptance import MSG_EXPECTED_REGEXP

from tests.swapp.page_requests import main_of
from tests.swapp.page_requests import swappPageFields

# ---------------------------------------------------------------------------

# The actions on the dictionary, and the tasks of the ones which have a form.
ACTIONS = swappActions()
WITH_FORM = [action.get_name() for action in ACTIONS.get_all() if action.has_form() is True]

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
        created.append(swappCriterion.parse(column, predicate, value))

    return created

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
        menu_start = menu_start.format(swappIdentifiers.FORM)
        for events, opening, creating in ((dict(), False, False),
                                          ({"event_bake": swappTasks.OPEN}, True, False),
                                          ({"event_bake": swappTasks.CREATE}, False, True)):
            main = main_of(recipe.bake(events))
            import_panel = main.find('<fieldset id="{}" hidden>'.format(swappIdentifiers.IMPORT_PANEL))
            open_legend = main.find("Open a dictionary")
            create_legend = main.find("Create a dictionary")
            files = main.find('<section id="{}" hidden>'.format(swappIdentifiers.FILES))
            positions = (
                main.find(menu_start),
                files,
                main.find('<section id="files_deposit"'),
                import_panel,
                open_legend,
                create_legend,
                main.find('<section id="{}" hidden>'.format(swappCriteriaSection.ID)),
                main.find('<section id="{}" aria-label="Actions on the dictionary" hidden>'.format(swappActionBar.ID)),
                main.find("Tailorphon shows a pronunciation dictionary")
            )
            for position in positions:
                self.assertGreaterEqual(position, 0)
            self.assertEqual(sorted(positions), list(positions))

            # Each action is shown only when the user asked for it with the menu.
            open_fieldset = main.rfind("<fieldset", 0, open_legend)
            create_fieldset = main.rfind("<fieldset", 0, create_legend)
            hidden_open = '<fieldset id="{}" hidden>'.format(swappIdentifiers.OPEN_PANEL)
            hidden_create = '<fieldset id="{}" hidden>'.format(swappIdentifiers.CREATE_PANEL)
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
            folder.write_dictionary(sppasDictPron(), swappDictionaryState("a.dict", True, "", "", False))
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
        folder.write_dictionary(dictionary, swappDictionaryState("/a/fra.dict", True, "fra", "", False))
        folder = swappModelFolder(name)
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
        folder = swappModelFolder("")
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
        folder = swappModelFolder("")
        name = folder.make()
        self.assertEqual("", folder.read_result().get_name())
        self.assertEqual(0, folder.read_result().get_nb_rows())

        counted = swappResult(swappTasks.MINIMAL_PAIRS)
        counted.set_counted(2000, 45000)
        counted.set_filename("/a/pairs.csv")
        for result in (swappResult(swappTasks.LOOK_UP, {"token": "r&b"}, [("r&b", "E-R")]),
                       swappResult(swappTasks.DISTRIBUTION, {"n": "2", "unit": swappUnits.PHONEMES}, [("a-b", "3")]),
                       counted, swappResult(swappTasks.SUSPICIOUS, swappThresholds().serialize())):
            folder.write_result(result)
            self.assertEqual(result.serialize(), swappModelFolder(name).read_result().serialize())

        # What cannot be written leaves what was.
        with mock.patch.object(swappDepositSpace, "put", return_value=(False, "refused")):
            with self.assertRaises(IOError):
                folder.write_result(swappResult(swappTasks.HOMOPHONES))
        self.assertEqual(swappTasks.SUSPICIOUS, folder.read_result().get_name())

        folder.clear()
        self.assertEqual(swappResult().serialize(), folder.read_result().serialize())

    # -----------------------------------------------------------------------

    def test_the_history(self):
        """It is written with the dictionary, both or neither, and it goes with the dictionary it belongs to."""
        folder = swappModelFolder("")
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
        folder = swappModelFolder("")
        name = folder.make()
        dictionary = sppasDictPron()
        dictionary.add_pron("bol", "b-O-l")
        dictionary.add_pron("petit", "p-@-t-i")
        folder.write_dictionary(dictionary, swappDictionaryState("/a/fra.dict", True, "fra", "", False))
        where = os.path.join(swappDepositSettings().space, name)
        before = sorted(os.listdir(where))
        consultation = swappModelConsultation(folder)
        self.assertEqual([("petit", "p-@-t-i")], consultation.look_up("petit"))
        self.assertEqual(list(), consultation.get_homophones())
        self.assertEqual(list(), consultation.get_minimal_pairs())
        self.assertEqual(list(), consultation.get_orthographic_neighbors("petit"))
        self.assertEqual(list(), consultation.get_pronunciation_neighbors("petit"))
        self.assertEqual(5, len(consultation.get_distribution(2, swappUnits.PHONEMES)))
        self.assertEqual(list(), swappModelVerification(folder).get_suspicious_pronunciations(swappThresholds()))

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
        consultation = swappModelConsultation(None)
        modification = swappModelModification(None)
        verification = swappModelVerification(None)
        suggestion = swappModelSuggestion()
        rules = swappModelRules()
        corpus = swappModelCorpus()
        saving = swappModelSaving(None)
        operations = (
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
        columns = swappMinimalPairsSearch().get_columns()
        consultation = swappModelConsultation(FolderInMemory(TestTailorphonConsultation.ENTRIES))
        with tempfile.TemporaryDirectory() as path:
            stands = consultation.export_minimal_pairs(columns, path, "pairs.csv")
            self.assertEqual(os.path.join(path, "pairs.csv"), stands)
            with open(stands, "r", encoding="utf-8", newline="") as fd:
                self.assertEqual(PAIRS_CSV, fd.read())
            self.assertEqual(os.path.getsize(stands), consultation.get_minimal_pairs_size(columns))

            rows = [("a;b", 'say "a"'), ("été", "e-t-e|E-t-e")]
            stands = consultation.export_result(("Token", "Pronunciation"), rows, path, "result.csv")
            with open(stands, "r", encoding="utf-8", newline="") as fd:
                self.assertEqual('Token;Pronunciation\n"a;b";"say ""a"""\nété;e-t-e|E-t-e\n', fd.read())

            # A file which stands there is never replaced, and what cannot be entirely written is not there.
            with self.assertRaises(FileExistsError):
                consultation.export_result(("Token",), list(), path, "result.csv")
            with self.assertRaises(csv.Error):
                consultation.export_result(("Token",), [("a",), None], path, "half.csv")
            with self.assertRaises(OSError):
                consultation.export_result(("Token",), list(), os.path.join(path, "nowhere"), "result.csv")
            self.assertEqual(["pairs.csv", "result.csv"], sorted(os.listdir(path)))

        # The size is in bytes, and not in characters.
        folder = FolderInMemory((("été", "e"), ("os", "o")))
        written = PAIRS_CSV.split("\n")[0] + "\nos;o;été;e\n"
        self.assertEqual(len(written.encode("utf-8")), swappModelConsultation(folder).get_minimal_pairs_size(columns))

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

    It holds one dictionary, its syllables and the last result, which are read
    again as a file gives them.

    """

    def __init__(self, entries: tuple):
        """Create the folder of a dictionary.

        :param entries: (tuple) A token and one of its pronunciations each

        """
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
        self.consultation = swappModelConsultation(self.folder)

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
        self.assertEqual(expected, self.consultation.get_distribution(2, swappUnits.PHONEMES))
        self.assertEqual(4, len(self.folder.entries()))

        # A pronunciation shorter than n has no n-gram.
        self.assertEqual([("p-@-t-i", 1)], self.consultation.get_distribution(4, swappUnits.PHONEMES))
        self.assertEqual(list(), self.consultation.get_distribution(5, swappUnits.PHONEMES))
        self.assertEqual(("l", 3), self.consultation.get_distribution(1, swappUnits.PHONEMES)[0])

        # It is the one of the whole dictionary, whatever was looked up.
        self.consultation.look_up("vol")
        self.assertEqual(expected, self.consultation.get_distribution(2, swappUnits.PHONEMES))

        with self.assertRaises(sppasValueError):
            self.consultation.get_distribution(0, swappUnits.PHONEMES)
        with self.assertRaises(sppasValueError):
            self.consultation.get_distribution(2, "letters")

    # -----------------------------------------------------------------------

    def extract(self, logic_bool: str, *criteria) -> list:
        """Return the tokens which are extracted, without their pronunciations."""
        return sorted(set(row[0] for row in self.consultation.extract(criteria_of(logic_bool, criteria))))

    # -----------------------------------------------------------------------

    def test_extract(self):
        """The tokens of the mockup, with all their pronunciations; the dictionary does not change."""
        without = (swappColumns.PRONUNCIATION, "not_contains", "@")
        criteria = criteria_of(swappCriteria.ALL, ((swappColumns.PRONUNCIATION, "startswith", "p"), without))
        self.assertEqual([("petit", "p-t-i")],
                         swappPronunciationFilters(self.folder.read_dictionary()).match(criteria))
        self.assertEqual([("petit", "p-@-t-i"), ("petit", "p-t-i")], self.consultation.extract(criteria))

        # All of them have to be met by the same pronunciation, or one of them is enough.
        with_it = (swappColumns.PRONUNCIATION, "startswith", "p-@")
        self.assertEqual(list(), self.extract(swappCriteria.ALL, without, with_it))
        self.assertEqual(["bol", "petit", "vil", "vol"], self.extract(swappCriteria.ANY, without, with_it))
        self.assertEqual(["vil"], self.extract(swappCriteria.ALL, (swappColumns.TOKEN, "startswith", "v"),
                                               (swappColumns.PRONUNCIATION, "contains", "i")))
        self.assertEqual(4, len(self.folder.entries()))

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
            self.assertEqual(expected, self.extract(swappCriteria.ALL, (swappColumns.TOKEN, function, value)),
                             function)
        functions = swappFunctions()
        for function in functions.get_compared():
            self.assertIn(function, sppasStringComparator().get_function_names())
            self.assertIn(function, functions)

    # -----------------------------------------------------------------------

    def test_a_criterion_on_the_syllables(self):
        """At least one syllable matches; when the criterion is negated, no syllable matches."""
        syllables = {("bol", "b-O-l"): ["b-O-l"], ("petit", "p-@-t-i"): ["p-@", "t-i"],
                     ("petit", "p-t-i"): ["p-t-i"], ("vil", "v-i-l"): ["v-i-l"], ("vol", "v-O-l"): ["v-O-l"]}
        filters = swappPronunciationFilters(self.folder.read_dictionary(), syllables)
        others = [("bol", "b-O-l"), ("petit", "p-t-i"), ("vil", "v-i-l"), ("vol", "v-O-l")]
        for function, expected in (("exact", [("petit", "p-@-t-i")]), ("not_exact", others)):
            criteria = criteria_of(swappCriteria.ALL, ((swappColumns.SYLLABLES, function, "t-i"),))
            self.assertEqual(expected, filters.match(criteria))

    # -----------------------------------------------------------------------

    def test_the_criteria_which_can_not_be_compared(self):
        """Nothing is searched."""
        for criterion in (["frequency", "exact", "1"], [swappColumns.TOKEN, "aligned", "a"],
                          [swappColumns.TOKEN, "", "a"]):
            with self.assertRaises(sppasKeyError):
                self.extract(swappCriteria.ALL, criterion)
        with self.assertRaises(sppasKeyError):
            self.extract(swappCriteria.ALL)
        with self.assertRaises(sppasValueError):
            self.extract(swappCriteria.ALL, [swappColumns.TOKEN, "regexp", "("])
        with self.assertRaises(sppasValueError):
            self.extract("xor", [swappColumns.TOKEN, "exact", "a"])

        # The dictionary is not syllabified.
        with self.assertRaises(sppasKeyError):
            self.extract(swappCriteria.ALL, [swappColumns.SYLLABLES, "exact", "t-i"])

    # -----------------------------------------------------------------------

    def test_homophones(self):
        """They are grouped by pronunciation."""
        self.assertEqual(list(), self.consultation.get_homophones())
        self.assertEqual(4, len(self.folder.entries()))

        folder = FolderInMemory((("ver", "v-E-R"), ("vers", "v-E-R-s"), ("verre", "v-E-R"), ("vers", "v-E-R"),
                                 ("os", "O-s"), ("eau", "o"), ("os", "o")))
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
        self.assertEqual(4, len(self.folder.entries()))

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
        self.assertEqual(4, len(self.folder.entries()))

    # -----------------------------------------------------------------------

    def test_pronunciation_neighbors(self):
        """Those of the mockup, with all their pronunciations; the dictionary has to contain the token."""
        with self.assertRaises(swappUnknownToken):
            self.consultation.get_pronunciation_neighbors("val")
        self.assertEqual([("bol", "b-O-l"), ("vil", "v-i-l")], self.consultation.get_pronunciation_neighbors("Vol"))
        self.assertEqual(4, len(self.folder.entries()))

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
        self.folder = FolderInMemory((("pst", "p-s-t"),) + self.ENTRIES)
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
        self.assertEqual("fra", self.folder.read_syllables().get_language())

        progress = ProgressInMemory()
        with self.assertRaises(sppasValueError):
            self.consultation.syllabify("xxx", progress)
        self.assertEqual([MSG_NOT_SYLLABIFIED], progress.messages)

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
        rows = self.syllabify(swappModelConsultation(folder), folder, "fra")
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
            self.consultation.get_distribution(1, swappUnits.SYLLABLES)

    # -----------------------------------------------------------------------

    def test_another_language(self):
        """Its syllables take the place of the other ones, and its rules give the classes of the distribution."""
        folder = FolderInMemory((("bol", "b-O-l"),))
        consultation = swappModelConsultation(folder)
        consultation.syllabify("fra", ProgressInMemory())
        self.assertEqual([("P-V-L", 1)], consultation.get_distribution(1, swappUnits.CLASSES))
        self.assertEqual([("bol", "b-O-l", "b-O-l", "P-V-N", "C-V-C")],
                         self.syllabify(consultation, folder, "eng"))
        self.assertEqual([("P-V-N", 1)], consultation.get_distribution(1, swappUnits.CLASSES))

    # -----------------------------------------------------------------------

    def test_the_distributions(self):
        """The n-grams of syllables, of their classes and of their structures."""
        self.consultation.syllabify("fra", ProgressInMemory())
        self.assertEqual([("b-O-l", 1), ("p-@", 1), ("t-i", 1), ("p-t-i", 1), ("v-i-l", 1), ("v-O-l", 1)],
                         self.consultation.get_distribution(1, swappUnits.SYLLABLES))
        self.assertEqual([("P-V", 2), ("F-V-L", 2), ("P-V-L", 1), ("P-P-V", 1)],
                         self.consultation.get_distribution(1, swappUnits.CLASSES))
        self.assertEqual([("C-V-C", 3), ("C-V", 2), ("C-C-V", 1)],
                         self.consultation.get_distribution(1, swappUnits.STRUCTURES))

        self.assertEqual([("p-@.t-i", 1)], self.consultation.get_distribution(2, swappUnits.SYLLABLES))
        self.assertEqual([("P-V.P-V", 1)], self.consultation.get_distribution(2, swappUnits.CLASSES))
        self.assertEqual([("C-V.C-V", 1)], self.consultation.get_distribution(2, swappUnits.STRUCTURES))
        self.assertEqual(list(), self.consultation.get_distribution(3, swappUnits.SYLLABLES))

    # -----------------------------------------------------------------------

    def test_every_pronunciation_has_to_be_syllabified(self):
        """Neither before the syllabification, nor when a part only was: the number of occurrences would be wrong."""
        with self.assertRaises(sppasKeyError):
            self.consultation.get_distribution(1, swappUnits.SYLLABLES)

        self.consultation.syllabify("fra", ProgressInMemory())
        self.assertEqual(6, len(self.consultation.get_distribution(1, swappUnits.SYLLABLES)))
        self.folder.read_dictionary().add_pron("petit", "p-i")
        with self.assertRaises(sppasKeyError):
            self.consultation.get_distribution(1, swappUnits.SYLLABLES)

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
        self.assertEqual([("p-@.t-i", 1)], model.get_distribution(2, swappUnits.SYLLABLES))

# ---------------------------------------------------------------------------


class TestTailorphonVerification(unittest.TestCase):
    """The suspicious pronunciations."""

    def test_the_default_thresholds(self):
        """They are the ones of sppas, given as a copy; what is not a number has no value."""
        thresholds = swappModelVerification.get_default_thresholds()
        self.assertEqual({FEWER: 0.5, MORE: 1.4, FAR_MORE: 1.8}, thresholds.get_values())
        thresholds.get_values()[FEWER] = 0.1
        self.assertEqual(0.5, thresholds.get_value(FEWER))
        self.assertTrue(thresholds.is_complete())
        self.assertEqual(thresholds.get_values(), swappThresholds(thresholds.serialize()).get_values())

        thresholds = swappThresholds({FEWER: "0.7", MORE: "a"})
        self.assertEqual({FEWER: 0.7}, thresholds.get_values())
        self.assertFalse(thresholds.is_complete())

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
        verification = swappModelVerification(folder)
        self.assertEqual(expected, verification.get_suspicious_pronunciations(swappThresholds()))
        self.assertEqual(5, len(folder.entries()))

        # The user adjusts the thresholds.
        thresholds = swappThresholds({FEWER: "0.1", MORE: "2", FAR_MORE: "6"})
        self.assertEqual([("y", "i-g-R-E-k", 5, 1, MORE)], verification.get_suspicious_pronunciations(thresholds))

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
        self.assertEqual(6, len(model.get_distribution(3, swappUnits.PHONEMES)))
        self.assertEqual(2, len(model.get_orthographic_neighbors("vol")))
        self.assertEqual(list(), model.get_suspicious_pronunciations(swappThresholds()))
        self.assertEqual(swappThresholds().get_values(), model.get_default_thresholds().get_values())
        self.assertEqual([swappUnits.PHONEMES, swappUnits.SYLLABLES, swappUnits.CLASSES, swappUnits.STRUCTURES],
                         model.get_units())

    # -----------------------------------------------------------------------

    def test_a_long_process(self):
        """It says what it does, writes what it found, and says why it failed."""
        folder = FolderInMemory(TestTailorphonConsultation.ENTRIES)
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_model.swappModelFolder", return_value=folder):
            model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")

        for search, found in ((swappDistributionSearch(3, swappUnits.PHONEMES), 6), (swappHomophonesSearch(), 0),
                              (swappMinimalPairsSearch(), 2), (swappOrthographicSearch("vol"), 2),
                              (swappPronunciationSearch("vol"), 2), (swappSuspiciousSearch(swappThresholds()), 0)):
            progress = ProgressInMemory()
            model.perform(search, progress)
            self.assertEqual([search.MESSAGE], progress.headers)
            self.assertEqual(sorted(progress.percents), progress.percents)
            self.assertGreater(len(progress.percents), 1)
            self.assertEqual(list(), progress.messages)
            self.assertTrue(search.has_found(model.read_result()))
            self.assertEqual(found, model.read_result().get_nb_rows())
            self.assertFalse(model.read_result().is_counted())

        # Above the limit, the minimal pairs are only counted: they are not asked for.
        progress = ProgressInMemory()
        with mock.patch.object(swappModelConsultation, "get_minimal_pairs", side_effect=AssertionError):
            with mock.patch.object(swappMinimalPairsSearch, "LOCAL_LIMIT", 1):
                model.perform(swappMinimalPairsSearch(), progress)
        self.assertEqual(list(), progress.messages)
        result = model.read_result()
        self.assertTrue(result.is_counted())
        self.assertEqual((2, len(PAIRS_CSV), list()), (result.get_nb_rows(), result.get_size(), result.get_rows()))

        # A token which is looked up is a result too.
        self.assertEqual([("vol", "v-O-l")], model.find(swappLookUpSearch("vol")).get_rows())
        self.assertEqual([("vol", "v-O-l")], model.read_result().get_rows())

        # The former result stays when nothing is found, and why is said.
        texts = swappFailures()
        for error, expected in ((swappUnknownToken("xxx"), 'The dictionary does not contain "xxx".'),
                                (OSError, texts.get_text(swappFailures.NOT_READ)),
                                (sppasValueError("a", "b"), texts.get_text(swappFailures.NO_RULES))):
            progress = ProgressInMemory()
            with mock.patch.object(swappModelConsultation, "get_pronunciation_neighbors", side_effect=error):
                model.perform(swappPronunciationSearch("xxx"), progress)
            self.assertEqual([expected], progress.messages)
        progress = ProgressInMemory()
        with mock.patch.object(folder, "write_result", side_effect=OSError):
            model.perform(swappHomophonesSearch(), progress)
        self.assertEqual([texts.get_text(swappFailures.NOT_PERFORMED)], progress.messages)
        self.assertEqual(swappTasks.LOOK_UP, model.read_result().get_name())

    # -----------------------------------------------------------------------

    def test_a_search_is_created_again(self):
        """It is the same one, with what it was given as strings; one which nobody knows is refused."""
        criteria = criteria_of(swappCriteria.ANY, ((swappColumns.TOKEN, "not_exact", "a"),
                                                   (swappColumns.PRONUNCIATION, "contains", "b")))
        searches = (swappLookUpSearch("vol"), swappExtractionSearch(criteria),
                    swappDistributionSearch(3, swappUnits.PHONEMES), swappHomophonesSearch(),
                    swappMinimalPairsSearch(), swappOrthographicSearch("vol"), swappPronunciationSearch("vol"),
                    swappSuspiciousSearch(swappThresholds()))
        self.assertEqual([search.NAME for search in searches], swappSearches.get_names())
        for search in searches:
            for value in search.get_given().values():
                self.assertIsInstance(value, str)
            again = swappSearches.create(search.NAME, search.get_given())
            self.assertIs(type(search), type(again))
            self.assertEqual(search.get_given(), again.get_given())
            self.assertEqual(search.get_text(), again.get_text())
            self.assertTrue(again.has_found(swappResult(search.NAME, search.get_given())))
            self.assertFalse(again.has_found(swappResult()))
        with self.assertRaises(sppasKeyError):
            swappSearches.create("anything", dict())

    # -----------------------------------------------------------------------

    def test_whether_the_dictionary_is_syllabified(self):
        """Every pronunciation of every token has its syllables."""
        folder = FolderInMemory(TestTailorphonConsultation.ENTRIES)
        with mock.patch("sppas.ui.swapp.app_tailorphon.tailorphon_model.swappModelFolder", return_value=folder):
            model = swappTailorphonModel(swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier), "")
        self.assertFalse(model.is_syllabified())

        syllables = syllables_of("fra", (("bol", "b-O-l", [[0, 2]]), ("petit", "p-@-t-i", [[0, 1], [2, 3]]),
                                         ("vil", "v-i-l", [[0, 2]]), ("vol", "v-O-l", [[0, 2]])))
        folder.write_syllables(syllables)
        self.assertFalse(model.is_syllabified())
        syllables.add("petit", "p-t-i", [[0, 2]])
        folder.write_syllables(syllables)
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
        for token, pronunciation in TestTailorphonConsultation.ENTRIES:
            dictionary.add_pron(token, pronunciation)
        self.folder.write_dictionary(dictionary, swappDictionaryState("/a/fra.dict", True, "fra", "", False))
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
        self.assertEqual(history.serialize(), self.folder.read_history().serialize())
        self.assertEqual(state.serialize(), self.folder.read_state().serialize())

    # -----------------------------------------------------------------------

    def test_add_token(self):
        """The token with its pronunciations, whatever separates the phonemes; what is empty is ignored."""
        change = self.modification.add_token(" Pot ", ["p-o", "", " p  O t ", "p o", " - "])
        self.assertEqual(("pot", ("", "p-o", "")), (change.get_token(), change.get_ignored()))
        self.assertEqual("p-o|p-O-t", self.read().get("pot"))
        self.assertEqual(swappDictionaryState("/a/fra.dict", False, "fra", "", False).serialize(),
                         self.folder.read_state().serialize())
        self.assertEqual(0, len(self.folder.read_history()))

        # A phoneme the dictionary does not have, and a token of several words.
        change = self.modification.add_token("pomme de terre", ["p-O-m-d-@-t-E-R"])
        self.assertEqual("", change.get_text())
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

        self.assert_unchanged(self.modification.remove_token, ("petit",), swappUnknownToken)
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
        self.assert_unchanged(self.modification.add_pronunciation, ("pot", "p-o"), swappUnknownToken)

    # -----------------------------------------------------------------------

    def test_change_pronunciation(self):
        """The new one stands at the place of the former one, and nothing goes into the history."""
        change = self.modification.change_pronunciation("Petit", "p-@-t-i", "p @ t i t")
        self.assertEqual(("petit", "p-@-t-i-t"), (change.get_token(), change.get_pronunciation()))
        self.assertEqual("p-@-t-i-t|p-t-i", self.read().get("petit"))
        self.assertFalse(self.folder.read_state().is_saved())
        self.assertEqual(0, len(self.folder.read_history()))

        for given in (("petit", "p-@-t-i", "p"), ("petit", "p-t-i", "p-@-t-i-t"), ("petit", "p-t-i", "p-t-i"),
                      ("petit", "p-t-i", ""), ("petit", "p-t-i", "p-@.t-i"), ("petit", "p-t-i", "p-@|t-i"),
                      ("petit", "", "p")):
            self.assert_unchanged(self.modification.change_pronunciation, given, swappRefusedAction)
        self.assert_unchanged(self.modification.change_pronunciation, ("pot", "p-o", "p-O"), swappUnknownToken)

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
        self.assert_unchanged(self.modification.remove_pronunciation, ("petit", "p-t-i"), swappUnknownToken)

    # -----------------------------------------------------------------------

    def test_restore(self):
        """The token as it was, and with no other pronunciation; it is no more in the history."""
        self.modification.remove_token("petit")
        self.modification.remove_token("vil")
        self.modification.add_token("petit", ["p-e-t-i"])
        for rank in (0, 3):
            self.assert_unchanged(self.modification.restore, (rank,), swappRefusedAction)

        self.assertEqual("petit", self.modification.restore(1).get_token())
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
        written = [["petit", ["p-@-t-i", "p-t-i"]], ["vil", ["v-i-l"]], ["petit", ["p-@-t-i"]]]
        self.assertEqual(written, history.serialize())
        self.assertEqual(written, swappHistory.parse(written).serialize())
        for rank, expected in ((1, written[0]), (2, written[2]), (1, written[1])):
            removed = history.take(rank)
            self.assertEqual(expected, [removed.get_token(), removed.get_pronunciations()])
        with self.assertRaises(IndexRangeException):
            history.take(1)
        self.assertEqual(list(), history.get_removed())

    # -----------------------------------------------------------------------

    def test_its_size(self):
        """The oldest token is forgotten when it is full."""
        history = swappHistory()
        for i in range(swappHistory.SIZE + 1):
            history.put("token{:d}".format(i), ["t"])
        with self.assertRaises(IndexRangeException):
            history.take(swappHistory.SIZE + 1)
        self.assertEqual("token{:d}".format(swappHistory.SIZE), history.take(swappHistory.SIZE).get_token())
        self.assertEqual("token1", history.take(1).get_token())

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

        record.parse({swappFields.DICTIONARY: 1, PROCESS_FIELD: None, swappFields.OPEN_LANGUAGE: list()})
        self.assertEqual(dict(), record.serialize())
        self.assertEqual("", record.get_language())

        record.set_open(True)
        record.set_process("process")
        self.assertEqual({swappFields.DICTIONARY: "open", PROCESS_FIELD: "process"}, record.serialize())

        transmitted = record.serialize()
        transmitted[swappFields.OPEN_LANGUAGE] = "fra"
        record = swappTailorphonRecord()
        record.parse(transmitted)
        self.assertTrue(record.is_open())
        self.assertEqual("process", record.get_process())
        self.assertEqual("fra", record.get_language())

    # -----------------------------------------------------------------------

    def test_what_an_action_is_given(self):
        """The task is the value of event_name when there is no event_bake; what is not a number is refused."""
        threshold = swappFields.THRESHOLD
        record = swappTailorphonRecord()
        record.parse({"event_name": swappTasks.LOOK_UP, swappFields.TOKEN: "vol", swappFields.N: "3",
                      swappFields.UNIT: swappUnits.SYLLABLES, swappFields.of(threshold, FEWER): "0.5",
                      swappFields.of(threshold, MORE): "2", swappFields.of(threshold, FAR_MORE): "2.5"})
        self.assertEqual(swappTasks.LOOK_UP, record.get_task())
        self.assertEqual("vol", record.get_token())
        self.assertEqual(3, record.get_n())
        self.assertEqual(swappUnits.SYLLABLES, record.get_unit())
        self.assertEqual({FEWER: 0.5, MORE: 2., FAR_MORE: 2.5}, record.get_thresholds().get_values())

        record.parse({"event_name": swappTasks.LOOK_UP, swappFields.N: "1.5", swappFields.of(threshold, FEWER): "0.5",
                      swappFields.of(threshold, MORE): ""})
        self.assertEqual("", record.get_token())
        self.assertEqual(0, record.get_n())
        self.assertFalse(record.get_thresholds().is_complete())

    # -----------------------------------------------------------------------

    def test_what_a_change_is_given(self):
        """A token and its pronunciations, whose number ends the name of their field, or a rank."""
        record = swappTailorphonRecord()
        record.parse({"event_bake": swappTasks.ADD_TOKEN, swappFields.TOKEN: "pot",
                      swappFields.of(swappFields.PRONUNCIATIONS, 1): "p-o",
                      swappFields.of(swappFields.PRONUNCIATIONS, 2): "", swappFields.of(swappFields.PRONUNCIATIONS,
                                                                                        3): "p-O-t",
                      swappFields.of(swappFields.PRONUNCIATIONS, 5): "p"})
        self.assertEqual(["p-o", "", "p-O-t"], record.get_pronunciations())
        self.assertEqual("", record.get_pronunciation())
        self.assertEqual(0, record.get_rank())

        record.parse({"event_name": swappTasks.CHANGE_PRONUNCIATION, swappFields.PRONUNCIATION: "p-o",
                      swappFields.NEW_PRONUNCIATION: "p-O", swappFields.RANK: "2"})
        self.assertEqual(list(), record.get_pronunciations())
        self.assertEqual(("p-o", "p-O", 2),
                         (record.get_pronunciation(), record.get_new_pronunciation(), record.get_rank()))

    # -----------------------------------------------------------------------

    def test_the_language_is_the_one_of_the_task(self):
        """The page transmits the field of each action: the one of the task is read."""
        record = swappTailorphonRecord()
        transmitted = {swappFields.OPEN_LANGUAGE: "eng", swappFields.IMPORT_LANGUAGE: "fra",
                       "event_bake": swappTasks.TAILOR}
        record.parse(transmitted)
        self.assertEqual("eng", record.get_language())
        transmitted["event_bake"] = swappTasks.TAILOR_FILE
        record.parse(transmitted)
        self.assertEqual("fra", record.get_language())
        transmitted[swappFields.RULES_LANGUAGE] = "ita"
        transmitted["event_bake"] = swappTasks.SYLLABIFY
        record.parse(transmitted)
        self.assertEqual("ita", record.get_language())

    # -----------------------------------------------------------------------

    def test_what_the_table_shows(self):
        """The task which gave it is transmitted from a page to the next one, with the answer to a question too."""
        record = swappTailorphonRecord()
        self.assertEqual("", record.get_shown_task())
        self.assertNotIn(swappFields.SHOWN_TASK, record.serialize())
        record.set_shown_task(swappTasks.SYLLABIFY)
        carried = record.serialize()
        self.assertEqual({swappFields.SHOWN_TASK: swappTasks.SYLLABIFY}, carried)
        for answer in ("", swappAnswers.YES):
            carried[swappFields.ANSWER] = answer
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual(swappTasks.SYLLABIFY, record.get_shown_task())

    # -----------------------------------------------------------------------

    def test_a_new_language(self):
        """Its code is read when it is the choice, and the language of SPPAS otherwise."""
        record = swappTailorphonRecord()
        transmitted = {swappFields.IMPORT_CHOICE: swappLanguageChoices.NEW, swappFields.IMPORT_LANGUAGE: "fra",
                       swappFields.IMPORT_CODE: " gal ", "event_bake": swappTasks.TAILOR_FILE}
        record.parse(transmitted)
        self.assertEqual((True, "", "gal"),
                         (record.get_origin().is_new_language(), record.get_language(), record.get_code()))

        transmitted[swappFields.IMPORT_CHOICE] = swappLanguageChoices.SPPAS
        record.parse(transmitted)
        self.assertEqual((False, "fra", ""),
                         (record.get_origin().is_new_language(), record.get_language(), record.get_code()))

        # It is the choice of the action to import a dictionary only.
        transmitted[swappFields.IMPORT_CHOICE] = swappLanguageChoices.NEW
        transmitted[swappFields.OPEN_LANGUAGE] = "eng"
        transmitted["event_bake"] = swappTasks.TAILOR
        record.parse(transmitted)
        self.assertEqual((False, "eng", ""),
                         (record.get_origin().is_new_language(), record.get_language(), record.get_code()))

    # -----------------------------------------------------------------------

    def test_what_a_dictionary_is_created_from(self):
        """It is read with the code of its new language, and a question carries both."""
        record = swappTailorphonRecord()
        record.parse({swappFields.CREATE_CHOICE: swappCreatedSources.EMPTY, swappFields.CREATE_CODE: " gal ",
                      swappFields.OPEN_LANGUAGE: "fra",
                      "event_name": swappTasks.CREATE_DICTIONARY})
        self.assertEqual((True, "", "gal"),
                         (record.get_origin().is_new_language(), record.get_language(), record.get_code()))
        self.assertEqual(swappCreatedSources.EMPTY, record.get_source())

        record.show("question", "Is it replaced?")
        carried = record.serialize()
        self.assertEqual({swappFields.ASKING_TASK: swappTasks.CREATE_DICTIONARY, swappFields.CARRIED_LANGUAGE: "",
                          swappFields.CARRIED_CODE: "gal", swappFields.CARRIED_SOURCE: swappCreatedSources.EMPTY},
                          carried)
        carried[swappFields.ANSWER] = swappAnswers.YES
        record = swappTailorphonRecord()
        record.parse(carried)
        self.assertTrue(record.get_origin().is_new_language())
        self.assertEqual(("gal", swappCreatedSources.EMPTY), (record.get_code(), record.get_source()))

        # The language it is created from is read and carried only when the choice requires it.
        for source, expected in ((swappCreatedSources.EMPTY, ""), (swappCreatedSources.LANGUAGE, "fra")):
            record = swappTailorphonRecord()
            record.parse({swappFields.CREATE_CHOICE: source, swappFields.CREATE_CODE: "gal",
                          swappFields.CREATE_LANGUAGE: "fra",
                          "event_name": swappTasks.CREATE_DICTIONARY})
            self.assertEqual((True, expected, "gal"),
                             (record.get_origin().is_new_language(), record.get_language(), record.get_code()))
            record.show("question", "Is it replaced?")
            carried = record.serialize()
            carried[swappFields.ANSWER] = swappAnswers.YES
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual((source, expected, "gal"),
                             (record.get_source(), record.get_language(), record.get_code()))

        # Another task carries none.
        record.parse({swappFields.CREATE_CHOICE: swappCreatedSources.EMPTY, swappFields.OPEN_LANGUAGE: "fra",
                      "event_name": swappTasks.TAILOR})
        self.assertEqual(("", ""), (record.get_source(), record.get_code()))

    # -----------------------------------------------------------------------

    def test_what_is_imported(self):
        """It is read with the language of the dictionary, and a question carries both."""
        for source in (swappImportedSources.DICTIONARY, swappImportedSources.IPA, swappImportedSources.CORPUS):
            record = swappTailorphonRecord()
            record.parse({swappFields.IMPORT_SOURCE: source, swappFields.IMPORT_LANGUAGE: "fra",
                          "event_name": swappTasks.TAILOR_FILE})
            self.assertEqual((source, "fra"), (record.get_source(), record.get_language()))
            record.show("question", "Is it replaced?")
            carried = record.serialize()
            carried[swappFields.ANSWER] = swappAnswers.YES
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual((source, "fra"), (record.get_source(), record.get_language()))

    # -----------------------------------------------------------------------

    def test_the_file_of_the_dictionary(self):
        """Its path and its name are read when it is saved, and are not the ones of a result."""
        record = swappTailorphonRecord()
        transmitted = {swappFields.DICTIONARY_PATH: " /a ", swappFields.DICTIONARY_NAME: " b.dict ",
                       swappFields.PATH: "/c",
                       swappFields.NAME: "d.csv", "event_name": swappTasks.SAVE_AS}
        record.parse(transmitted)
        self.assertEqual(("/a", "b.dict"), (record.get_path(), record.get_name()))
        transmitted["event_name"] = swappTasks.SAVE_RESULT
        record.parse(transmitted)
        self.assertEqual(("/c", "d.csv"), (record.get_path(), record.get_name()))
        transmitted["event_name"] = swappTasks.SAVE
        record.parse(transmitted)
        self.assertEqual(("", ""), (record.get_path(), record.get_name()))

    # -----------------------------------------------------------------------

    def test_the_criteria(self):
        """Their number ends the names of their fields; the button says whether one of them is enough."""
        self.assertEqual(0, len(swappTailorphonRecord().get_criteria()))
        column = swappFields.CRITERION_COLUMN
        function = swappFields.CRITERION_FUNCTION
        value = swappFields.CRITERION_VALUE
        data = {swappFields.of(column, 1): swappColumns.TOKEN, swappFields.of(function, 1): "exact",
                swappFields.of(value, 1): " a", swappFields.of(column, 2): swappColumns.PRONUNCIATION,
                swappFields.of(function, 2): "contains", swappFields.of(swappFields.CRITERION_NEGATED, 2): "True",
                swappFields.of(value, 2): "@", swappFields.of(column, 4): swappColumns.TOKEN}
        expected = ((swappColumns.TOKEN, "exact", " a"), (swappColumns.PRONUNCIATION, "not_contains", "@"))
        any_of_them = ACTIONS.get_action(swappTasks.EXTRACT).get_any_task()
        for sent, logic_bool in ((swappTasks.EXTRACT, swappCriteria.ALL), (any_of_them, swappCriteria.ANY)):
            data["event_name"] = sent
            record = swappTailorphonRecord()
            record.parse(data)
            self.assertEqual(swappTasks.EXTRACT, record.get_task())
            self.assertEqual(sent, record.get_sent_task())
            self.assertEqual(criteria_of(logic_bool, expected).serialize(), record.get_criteria().serialize())

    # -----------------------------------------------------------------------

    def test_a_question_carries_a_new_language(self):
        """Its code is given again with the answer, even if it is missing."""
        for code in ("gal", ""):
            record = swappTailorphonRecord()
            record.parse({swappFields.IMPORT_CHOICE: swappLanguageChoices.NEW, swappFields.IMPORT_CODE: code,
                          "event_bake": swappTasks.TAILOR_FILE})
            record.show("question", "Is it replaced?")
            carried = record.serialize()
            self.assertEqual({swappFields.ASKING_TASK: swappTasks.TAILOR_FILE, swappFields.CARRIED_LANGUAGE: "",
                              swappFields.CARRIED_CODE: code}, carried)
            carried[swappFields.ANSWER] = swappAnswers.YES
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual((True, "", code),
                             (record.get_origin().is_new_language(), record.get_language(), record.get_code()))

    # -----------------------------------------------------------------------

    def test_the_answer_to_a_question(self):
        """The task which asked it is asked again, with what it carried; without an answer, it is not."""
        record = swappTailorphonRecord()
        record.parse({swappFields.IMPORT_LANGUAGE: "fra", "event_bake": swappTasks.TAILOR_FILE})
        self.assertEqual("", record.get_answer())
        self.assertEqual(dict(), record.serialize())
        record.show("question", "Is it replaced?")
        carried = record.serialize()
        self.assertEqual({swappFields.ASKING_TASK: swappTasks.TAILOR_FILE, swappFields.CARRIED_LANGUAGE: "fra"},
                         carried)

        carried[swappFields.IMPORT_LANGUAGE] = "eng"
        for answer in (swappAnswers.YES, swappAnswers.NO):
            carried[swappFields.ANSWER] = answer
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual(answer, record.get_answer())
            self.assertEqual(swappTasks.TAILOR_FILE, record.get_task())
            self.assertEqual("fra", record.get_language())

        for answer in ("", "anything"):
            carried[swappFields.ANSWER] = answer
            carried["event_bake"] = swappTasks.OPEN
            record = swappTailorphonRecord()
            record.parse(carried)
            self.assertEqual("", record.get_answer())
            self.assertEqual(swappTasks.OPEN, record.get_task())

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
        with self.assertRaises(NotImplementedError):
            swappColumnChooser(parent)

        # The criteria have their own section.
        for task in (swappTasks.REMOVE_TOKENS, swappTasks.EXTRACT):
            with self.assertRaises(NotImplementedError):
                swappActionForms.create(parent, task)

    # -----------------------------------------------------------------------

    def test_the_actions_on_the_dictionary(self):
        """One button per domain, which shows its actions; one which is not relevant is disabled."""
        parent = self.tree.body_main.identifier
        bar = swappActionBar(parent, [swappTasks.LOOK_UP, swappTasks.HOMOPHONES], "", False).serialize()
        self.assertTrue(bar.strip().startswith(
            '<section id="{}" aria-label="Actions on the dictionary" hidden>'.format(swappActionBar.ID)))
        self.assertEqual(6, len(ACTIONS.get_names()))
        actions = len(ACTIONS.get_all())
        for domain in ACTIONS:
            identifier = swappActionBar.ID + "_" + domain
            self.assertIn('<button type="button" aria-expanded="false" aria-controls="{}">'.format(identifier), bar)
            self.assertIn('<section id="{}" aria-label='.format(identifier), bar)
        self.assertEqual(7, bar.count(" hidden>"))
        self.assertEqual(actions + 6, bar.count("<button"))
        self.assertEqual(actions - 2, bar.count(" disabled>"))

        # An action which is given something asks for its form; another one is done. The page stays the same.
        button = '<button type="submit" form="{}" name="{}" value="{}">'
        for task in ("look_up_form", swappTasks.HOMOPHONES):
            self.assertIn(button.format(swappIdentifiers.FORM, "event_name", task), bar)

        # The actions of the domain of the one the user asked for stay shown.
        bar = swappActionBar(parent, list(), swappTasks.SUSPICIOUS, True).serialize()
        self.assertEqual(5, bar.count(" hidden>"))
        self.assertEqual(1, bar.count('aria-expanded="true"'))
        self.assertIn('aria-expanded="true" aria-controls="{}_verification"'.format(swappActionBar.ID), bar)
        self.assertIn('<section id="{}_verification" aria-label="Verification">'.format(swappActionBar.ID), bar)

    # -----------------------------------------------------------------------

    def test_the_form_of_an_action(self):
        """What the action is given, and its button; every field belongs to the form."""
        parent = self.tree.body_main.identifier
        for task in (swappTasks.LOOK_UP, swappTasks.ORTHOGRAPHIC_NEIGHBORS, swappTasks.PRONUNCIATION_NEIGHBORS):
            form = swappActionForms.create(parent, task).serialize()
            self.assertTrue(form.strip().startswith('<fieldset id="{}">'.format(swappActionForm.ID)))
            self.assertIn('<label for="{}">'.format(swappFields.TOKEN), form)
            self.assertEqual({swappFields.TOKEN: "", "event_name": task},
                             swappPageFields(form).submitted("event_name", task))

        form = swappActionForms.create(parent, swappTasks.DISTRIBUTION, [swappUnits.PHONEMES]).serialize()
        self.assertEqual({swappFields.N: "2", swappFields.UNIT: swappUnits.PHONEMES,
                          "event_name": swappTasks.DISTRIBUTION},
                         swappPageFields(form).submitted("event_name", swappTasks.DISTRIBUTION))
        self.assertIn('<option value="phonemes">', form)
        self.assertIn('<option value="syllables" disabled>', form)

        form = swappActionForms.create(parent, swappTasks.SUSPICIOUS, swappThresholds()).serialize()
        threshold = swappFields.THRESHOLD
        self.assertEqual({swappFields.of(threshold, FEWER): "0.5", swappFields.of(threshold, MORE): "1.4",
                          swappFields.of(threshold, FAR_MORE): "1.8", "event_name": swappTasks.SUSPICIOUS},
                         swappPageFields(form).submitted("event_name", swappTasks.SUSPICIOUS))

    # -----------------------------------------------------------------------

    def test_the_form_to_save_an_imported_dictionary(self):
        """The path and the name of its file, both empty, and the button."""
        form = swappActionForms.create(self.tree.body_main.identifier, swappTasks.SAVE_AS).serialize()
        self.assertEqual("Save the dictionary", form.split("<legend>")[1].split("</legend>")[0].strip())
        for field in (swappFields.DICTIONARY_PATH, swappFields.DICTIONARY_NAME):
            self.assertIn('<label for="{}">'.format(field), form)
        self.assertEqual({swappFields.DICTIONARY_PATH: "", swappFields.DICTIONARY_NAME: "",
                          "event_name": swappTasks.SAVE_AS},
                         swappPageFields(form).submitted("event_name", swappTasks.SAVE_AS))

    # -----------------------------------------------------------------------

    def test_the_form_to_syllabify(self):
        """The languages, in the given order, the first one being the one which is sent, and the button."""
        parent = self.tree.body_main.identifier
        form = swappActionForms.create(parent, swappTasks.SYLLABIFY, ["fra", "eng"]).serialize()
        self.assertIn('<label for="{}">'.format(swappFields.RULES_LANGUAGE), form)
        self.assertEqual({swappFields.RULES_LANGUAGE: "fra", "event_name": swappTasks.SYLLABIFY},
                         swappPageFields(form).submitted("event_name", swappTasks.SYLLABIFY))
        self.assertLess(form.index('value="fra"'), form.index('value="eng"'))
        self.assertNotIn("event_bake", form)

    # -----------------------------------------------------------------------

    def test_the_form_of_a_change(self):
        """What the user wrote, one key per phoneme, and the pronunciations of the token."""
        parent = self.tree.body_main.identifier
        proposed = swappProposedChange('l"a', "b-{", "p", pronunciations=("a-b", ""), variants=("a", "b-{"),
                                       phonemes=("a", '"', "{"))
        second = swappFields.of(swappFields.PRONUNCIATIONS, 2)
        form = swappActionForms.create(parent, swappTasks.ADD_TOKEN, proposed).serialize()
        self.assertEqual({swappFields.TOKEN: 'l"a', swappFields.of(swappFields.PRONUNCIATIONS, 1): "a-b", second: "",
                          "event_name": swappTasks.ADD_TOKEN},
                         swappPageFields(form).submitted("event_name", swappTasks.ADD_TOKEN))
        self.assertEqual(2, form.count('class="wexa-key-piano"'))
        self.assertEqual(6, form.count('class="wexa-key-piano-key"'))
        self.assertIn('data-target="{}" data-key-sep="-"'.format(second), form)
        self.assertIn('class="wexa-key-piano-key" value="&quot;"', form)
        self.assertIn('type="button" data-asks="add_token_next_form"', form)

        form = swappActionForms.create(parent, swappTasks.ADD_PRONUNCIATION, proposed).serialize()
        self.assertEqual({swappFields.TOKEN: 'l"a', swappFields.PRONUNCIATION: "b-{",
                          "event_name": swappTasks.ADD_PRONUNCIATION},
                         swappPageFields(form).submitted("event_name", swappTasks.ADD_PRONUNCIATION))
        self.assertNotIn("data-asks", form)

        form = swappActionForms.create(parent, swappTasks.CHANGE_PRONUNCIATION, proposed).serialize()
        self.assertEqual({swappFields.TOKEN: 'l"a', swappFields.PRONUNCIATION: "b-{",
                          swappFields.NEW_PRONUNCIATION: "p", "event_name": swappTasks.CHANGE_PRONUNCIATION},
                         swappPageFields(form).submitted("event_name", swappTasks.CHANGE_PRONUNCIATION))
        self.assertIn('data-asks="change_pronunciation_next_form"', form)

        form = swappActionForms.create(parent, swappTasks.REMOVE_PRONUNCIATION, proposed).serialize()
        self.assertEqual(2, form.count("<option"))
        self.assertNotIn("wexa-key-piano", form)

        history = swappHistory.parse([["vil", ["v-i-l"]], ["petit", ["p-@-t-i", "p-t-i"]]])
        form = swappActionForms.create(parent, swappTasks.RESTORE, history).serialize()
        self.assertEqual({swappFields.RANK: "1", "event_name": swappTasks.RESTORE},
                         swappPageFields(form).submitted("event_name", swappTasks.RESTORE))
        self.assertIn('<tr><th scope="row">petit</th><td>p-t-i</td><td>2</td></tr>', form)
        self.assertIn("petit (rank 2)", form)
        self.assertNotIn(" disabled", form)

        # There is nothing to restore: the button is disabled.
        form = swappActionForms.create(parent, swappTasks.RESTORE, swappHistory()).serialize()
        button = form[form.index("<button"):]
        self.assertTrue(button[:button.index(">")].endswith(" disabled"))

        # There is no key while the dictionary has no phoneme.
        field = swappPronunciationField(parent, "name", "Pronunciation", "", tuple()).serialize()
        self.assertNotIn("wexa-key-piano", field)

    # -----------------------------------------------------------------------

    def test_the_dialog_of_a_result(self):
        """The summary names it; then the table, or that nothing was found, or how many are too many."""
        parent = self.tree.body_main.identifier
        search = swappLookUpSearch("<b>")
        result = swappResult(search.NAME, search.get_given(), [("<b>", "b-e")])
        dialog = swappResultDialog(parent, swappFoundResult(search, result, True, True)).serialize()
        self.assertTrue(dialog.strip().startswith('<dialog id="{}" class="hidden-alert"'.format(swappResultDialog.ID)))
        self.assertIn('aria-labelledby="{}_h"'.format(swappResultDialog.ID), dialog)
        self.assertIn('<h2 id="{}_h">'.format(swappResultDialog.ID), dialog)
        self.assertIn("Look up a token: &lt;b&gt;", dialog)
        self.assertIn('<tr><th scope="row">&lt;b&gt;</th><td>b-e</td></tr>', dialog)

        dialog = swappResultDialog(parent, swappFoundResult(search, swappResult(search.NAME), True, True)).serialize()
        self.assertIn("The dictionary does not contain &quot;&lt;b&gt;&quot;.", dialog)
        self.assertNotIn("<table", dialog)

        search = swappDistributionSearch(3, swappUnits.PHONEMES)
        dialog = swappResultDialog(parent, swappFoundResult(search, swappResult(search.NAME), True, True)).serialize()
        self.assertIn("Compute a distribution: n = 3, phonemes", dialog)
        self.assertIn("Nothing was found.", dialog)

        search = swappMinimalPairsSearch()
        result = swappResult(search.NAME)
        result.set_counted(301, 5000)
        dialog = swappResultDialog(parent, swappFoundResult(search, result, True, True)).serialize()
        self.assertIn("Find the minimal pairs", dialog)
        self.assertIn("301 minimal pairs were found.", dialog)
        self.assertNotIn("<table", dialog)
        self.assertNotIn(swappFailures().get_text(swappFailures.TOO_MANY_PAIRS), dialog)

    # -----------------------------------------------------------------------

    def test_the_dialog_of_a_result_saves_it(self):
        """It transmits what found it, the path if the user gives one, and the name; too large, it says why not."""
        parent = self.tree.body_main.identifier
        criteria = criteria_of(swappCriteria.ANY, ((swappColumns.TOKEN, "not_exact", '"'),))
        for search, expected in ((swappLookUpSearch('"b'), {"tailorphon_result_token": '"b'}),
                                 (swappDistributionSearch(3, swappUnits.PHONEMES),
                                  {"tailorphon_result_n": "3", "tailorphon_result_unit": swappUnits.PHONEMES}),
                                 (swappMinimalPairsSearch(), dict()),
                                 (swappExtractionSearch(criteria),
                                  {"tailorphon_result_logic": "or", "tailorphon_result_column_1": "token",
                                   "tailorphon_result_function_1": "not_exact", "tailorphon_result_value_1": '"'}),
                                 (swappSuspiciousSearch(swappThresholds()),
                                  {"tailorphon_result_fewer": "0.5", "tailorphon_result_more": "1.4",
                                   "tailorphon_result_far_more": "1.8"})):
            dialog = swappResultDialog(parent, swappFoundResult(search, swappResult(search.NAME), True, True))
            transmitted = swappPageFields(dialog.serialize()).submitted("event_name", swappTasks.SAVE_RESULT)
            expected.update({swappFields.RESULT_TASK: search.NAME, swappFields.PATH: "", swappFields.NAME: "",
                             "event_name": swappTasks.SAVE_RESULT})
            self.assertEqual(expected, transmitted)
            record = swappTailorphonRecord()
            record.parse(transmitted)
            self.assertEqual(search.NAME, record.get_result_task())
            self.assertEqual(search.get_given(),
                             swappSearches.create(search.NAME, record.get_result_given()).get_given())

        search = swappMinimalPairsSearch()
        result = swappResult(search.NAME)
        result.set_counted(2, 50)
        dialog = swappResultDialog(parent, swappFoundResult(search, result, False, False)).serialize()
        self.assertNotIn(swappFields.PATH, dialog)
        self.assertIn(swappFailures().get_text(swappFailures.TOO_MANY_PAIRS), dialog)
        self.assertIn('value="{}" disabled'.format(swappTasks.SAVE_RESULT), dialog)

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
        relevant = [swappTasks.IMPORT, swappTasks.OPEN, swappTasks.CREATE]
        menu = swappTailorphonMenu(self.tree.body_main.identifier, relevant, "", False).serialize()
        menu_start = '<form id="{}" method="post" class="wrap-panel" aria-label="Menu of Tailorphon" novalidate>'
        menu_start = menu_start.format(swappIdentifiers.FORM)
        self.assertTrue(menu.strip().startswith(menu_start))
        self.assertEqual(5, menu.count("<button"))
        import_parts = swappIdentifiers.FILES + " " + swappIdentifiers.IMPORT_PANEL
        positions = (
            menu.find(button.format(swappTasks.IMPORT, "import", disclosure.format(import_parts, "false"))),
            menu.find(alone.format(swappTasks.OPEN, "open", disclosure.format(swappIdentifiers.OPEN_PANEL, "false"))),
            menu.find(alone.format(swappTasks.CREATE, "add",
                                   disclosure.format(swappIdentifiers.CREATE_PANEL, "false"))),
            menu.find(alone.format(swappTasks.SAVE, "save", " disabled")),
            menu.find(button.format(swappTasks.EXPORT, "export", " disabled"))
        )
        for position in positions:
            self.assertGreaterEqual(position, 0)
        self.assertEqual(sorted(positions), list(positions))

        # The button of the part the user asked for says that it is shown.
        menu = swappTailorphonMenu(self.tree.body_main.identifier, relevant, swappTasks.OPEN, False).serialize()
        self.assertIn(alone.format(swappTasks.OPEN, "open", disclosure.format(swappIdentifiers.OPEN_PANEL, "true")),
                      menu)
        self.assertEqual(1, menu.count('aria-expanded="true"'))

        menu = swappTailorphonMenu(self.tree.body_main.identifier, relevant, swappTasks.IMPORT, False).serialize()
        self.assertIn(button.format(swappTasks.IMPORT, "import", disclosure.format(import_parts, "true")), menu)
        self.assertEqual(1, menu.count('aria-expanded="true"'))

        menu = swappTailorphonMenu(self.tree.body_main.identifier, [swappTasks.SAVE, swappTasks.EXPORT], "",
                                   False).serialize()
        self.assertIn(alone.format(swappTasks.SAVE, "save", ""), menu)
        self.assertIn(button.format(swappTasks.EXPORT, "export", ""), menu)

    # -----------------------------------------------------------------------

    def test_the_question_before_a_replacement(self):
        """The question names the dialog; its fields and its two buttons belong to the form."""
        dialog = swappConfirmationDialog(self.tree.body_main.identifier, "Is <it> replaced?",
                                         {swappFields.ASKING_TASK: swappTasks.TAILOR,
                                          swappFields.CARRIED_LANGUAGE: 'f"ra'}).serialize()
        self.assertTrue(dialog.strip().startswith('<dialog id="{}"'.format(swappConfirmationDialog.ID)))
        self.assertIn('aria-labelledby="{}_p"'.format(swappConfirmationDialog.ID), dialog)
        self.assertIn('<p id="{}_p">'.format(swappConfirmationDialog.ID), dialog)
        self.assertIn("Is &lt;it&gt; replaced?", dialog)
        self.assertEqual(2, dialog.count("<button"))
        for answer in (swappAnswers.YES, swappAnswers.NO):
            self.assertEqual({swappFields.ASKING_TASK: swappTasks.TAILOR, swappFields.CARRIED_LANGUAGE: 'f"ra',
                              swappFields.ANSWER: answer},
                             swappPageFields(dialog).submitted(swappFields.ANSWER, answer))

    # -----------------------------------------------------------------------

    def test_the_action_to_import_a_dictionary(self):
        """The choice, the languages, none being chosen, the code and the button; all belong to the form."""
        parent = self.tree.body_main.identifier
        panel = swappImportDictionaryPanel(parent, swappResources(["eng", "fra"], True, True, True),
                                           swappDictionaryOrigin(), True).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}">'.format(swappIdentifiers.IMPORT_PANEL)))
        self.assertIn("Import a dictionary", panel)
        self.assertIn('class="toggle-group" role="radiogroup" aria-label=', panel)
        self.assertEqual(2, panel.count('type="radio"'))
        for identifier in (swappFields.IMPORT_SOURCE, swappFields.IMPORT_LANGUAGE, swappFields.IMPORT_CODE):
            self.assertIn('<label for="{}">'.format(identifier), panel)
        self.assertEqual(1, panel.count('type="text"'))
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(swappFields.IMPORT_LANGUAGE,
                                                                       swappIdentifiers.FORM), panel)
        self.assertIn('<option value="">', panel)
        self.assertIn('<option value="eng">', panel)
        self.assertIn('<option value="fra">', panel)
        self.assertNotIn("selected", panel)

        # What is imported comes first: a dictionary, unless the user says something else.
        choice = panel.split('<select id="{0}" name="{0}" form="{1}">'.format(swappFields.IMPORT_SOURCE,
                                                                              swappIdentifiers.FORM))[1]
        choice = choice.split("</select>")[0]
        self.assertEqual([swappImportedSources.DICTIONARY, swappImportedSources.IPA, swappImportedSources.CORPUS],
                         [option.split('"')[0] for option in choice.split('<option value="')[1:]])
        self.assertLess(panel.index('id="{}"'.format(swappFields.IMPORT_SOURCE)), panel.index('type="radio"'))

        # The button, disabled until a language is given, and why.
        self.assertIn('<p id="{}"> {} </p>'.format(swappImportDictionaryPanel.STATE_ID, MSG_NO_LANGUAGE),
                      " ".join(panel.split()))
        button = '<button id="{}" type="submit" form="{}" name="event_name" value="{}"'.format(
            swappImportDictionaryPanel.BUTTON_ID, swappIdentifiers.FORM, swappTasks.TAILOR_FILE)
        disabled = button + ' disabled aria-describedby="{}">'.format(swappImportDictionaryPanel.STATE_ID)
        self.assertEqual(MSG_BROWSE, panel.split(disabled)[1].split("</button>")[0].strip())

        # Without a window to choose the file, it is given in the section of the files.
        panel = swappImportDictionaryPanel(parent, swappResources(["eng", "fra"], True, True, False),
                                           swappDictionaryOrigin(), True).serialize()
        self.assertEqual(swappMenuActions().get_text(swappTasks.IMPORT),
                         panel.split(disabled)[1].split("</button>")[0].strip())

        # What does not belong to the choice is disabled, and is not sent.
        self.assertEqual({swappFields.IMPORT_SOURCE: swappImportedSources.DICTIONARY,
                          swappFields.IMPORT_CHOICE: swappLanguageChoices.SPPAS,
                          swappFields.IMPORT_LANGUAGE: ""},
                         swappPageFields(panel).fields_of(swappIdentifiers.FORM))

        # Hidden until the user asks for it with the menu.
        panel = swappImportDictionaryPanel(parent, swappResources(list(), True, True, True), swappDictionaryOrigin(),
                                           False).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}" hidden>'.format(swappIdentifiers.IMPORT_PANEL)))

    # -----------------------------------------------------------------------

    def test_a_dictionary_in_ipa_without_the_phonemes(self):
        """It can't be chosen, and it is said why."""
        parent = self.tree.body_main.identifier
        panel = swappImportDictionaryPanel(parent, swappResources(["fra"], True, True, True), swappDictionaryOrigin(),
                                           True).serialize()
        self.assertNotIn(MSG_NO_PHONEMES, panel)
        self.assertNotIn(" disabled>", panel.split('type="radio"')[0])

        panel = swappImportDictionaryPanel(parent, swappResources(["fra"], True, False, True), swappDictionaryOrigin(),
                                           True).serialize()
        self.assertIn('<option value="{}" disabled>'.format(swappImportedSources.IPA), panel)
        self.assertEqual(1, panel.split('type="radio"')[0].count(" disabled>"))
        self.assertIn(MSG_NO_PHONEMES, panel)
        self.assertIn('aria-describedby="{}"'.format(swappImportDictionaryPanel.SOURCE_STATE_ID), panel)

    # -----------------------------------------------------------------------

    def test_the_action_to_import_a_dictionary_with_what_was_given(self):
        """What is imported and the language of SPPAS are chosen, or the code of the new one is written."""
        parent = self.tree.body_main.identifier
        origin = swappDictionaryOrigin(language="fra")
        panel = swappImportDictionaryPanel(parent, swappResources(["eng", "fra"], True, True, True), origin,
                                           True).serialize()
        self.assertIn('<option value="fra" selected>', panel)
        self.assertEqual(1, panel.count("selected"))
        self.assertIn('value="{}">'.format(swappTasks.TAILOR_FILE), panel)
        self.assertIn('<p id="{}" hidden>'.format(swappImportDictionaryPanel.STATE_ID), panel)

        origin = swappDictionaryOrigin(code='G"<al', new_language=True)
        panel = swappImportDictionaryPanel(parent, swappResources(["eng", "fra"], True, True, True), origin,
                                           True).serialize()
        self.assertNotIn("selected", panel)
        self.assertEqual({swappFields.IMPORT_SOURCE: swappImportedSources.DICTIONARY,
                          swappFields.IMPORT_CHOICE: swappLanguageChoices.NEW,
                          swappFields.IMPORT_CODE: 'G"<al'},
                         swappPageFields(panel).fields_of(swappIdentifiers.FORM))
        self.assertIn('value="{}">'.format(swappTasks.TAILOR_FILE), panel)

        origin = swappDictionaryOrigin(swappImportedSources.IPA, code='G"<al', new_language=True)
        panel = swappImportDictionaryPanel(parent, swappResources(["eng", "fra"], True, True, True), origin,
                                           True).serialize()
        self.assertIn('<option value="{}" selected>'.format(swappImportedSources.IPA), panel)
        self.assertEqual(1, panel.count("selected"))

        # A new language has a code.
        origin = swappDictionaryOrigin(swappImportedSources.IPA, new_language=True)
        panel = swappImportDictionaryPanel(parent, swappResources(["eng", "fra"], True, True, True), origin,
                                           True).serialize()
        self.assertIn('value="{}" disabled'.format(swappTasks.TAILOR_FILE), panel)

    # -----------------------------------------------------------------------

    def test_the_action_to_open_a_dictionary(self):
        """The languages given, and the button; every field belongs to the form."""
        panel = swappOpenDictionaryPanel(self.tree.body_main.identifier, ["eng", "fra"], True).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}">'.format(swappIdentifiers.OPEN_PANEL)))
        self.assertIn('<label for="{}">'.format(swappFields.OPEN_LANGUAGE), panel)
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(swappFields.OPEN_LANGUAGE,
                                                                       swappIdentifiers.FORM), panel)
        self.assertIn('<option value="eng">', panel)
        self.assertIn('<option value="fra">', panel)
        self.assertIn('<button type="submit" form="{}" name="event_name" value="{}">'.format(swappIdentifiers.FORM,
                                                                                             swappTasks.TAILOR),
                      panel)

        # No language at all, until the Setup app of SPPAS has been run.
        panel = swappOpenDictionaryPanel(self.tree.body_main.identifier, list(), True).serialize()
        self.assertNotIn("<option value=", panel)

        # Hidden until the user asks for it with the menu.
        panel = swappOpenDictionaryPanel(self.tree.body_main.identifier, list(), False).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}" hidden>'.format(swappIdentifiers.OPEN_PANEL)))

    # -----------------------------------------------------------------------

    def test_the_action_to_create_a_dictionary(self):
        """What it is created from, its code, and the button: each field has a label which says what it is for."""
        panel = swappCreateDictionaryPanel(self.tree.body_main.identifier,
                                           swappResources(["eng", "fra"], True, True,
                                                          True), swappDictionaryOrigin(), True).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}">'.format(swappIdentifiers.CREATE_PANEL)))
        self.assertEqual("Create a dictionary", panel.split("<legend>")[1].split("</legend>")[0].strip())
        labels = [part.split("</label>")[0].split(">", 1) for part in panel.split("<label ")[1:]]
        self.assertEqual([('for="{}"'.format(swappFields.CREATE_CHOICE), "Initial content of the dictionary"),
                          ('for="{}"'.format(swappFields.CREATE_LANGUAGE),
                           "Copy the entries of the dictionary of this language"),
                          ('for="{}"'.format(swappFields.CREATE_CODE), "Code of the new dictionary")],
                         [(attribute, text.strip()) for attribute, text in labels])
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(swappFields.CREATE_CHOICE,
                                                                       swappIdentifiers.FORM), panel)
        self.assertEqual(6, panel.count("<option value="))
        self.assertIn('<option value="{}">'.format(swappCreatedSources.EMPTY), panel)
        self.assertNotIn(" selected", panel)
        for source in (swappImportedSources.IPA, swappImportedSources.CORPUS):
            self.assertNotIn('value="{}"'.format(source), panel)

        # What the code is for, and what it can be, is said with its field.
        self.assertIn('<input id="{0}" type="text" name="{0}" form="{1}" value="" aria-describedby="{2}" />'.format(
            swappFields.CREATE_CODE, swappIdentifiers.FORM, swappCreateDictionaryPanel.CODE_HELP_ID), panel)
        text = panel.split('<p id="{}">'.format(swappCreateDictionaryPanel.CODE_HELP_ID))[1].split("</p>")[0]
        self.assertIn("abc.dict", text)
        self.assertIn("At most 8 characters", text)

        # The fields are in the order of what the user is asked, then the button.
        button = '<button type="submit" form="{}" name="event_name" value="{}">'.format(
            swappIdentifiers.FORM, swappTasks.CREATE_DICTIONARY)
        positions = [panel.index(part) for part in ('<select id="{}"'.format(swappFields.CREATE_CHOICE),
                                                    '<select id="{}"'.format(swappFields.CREATE_LANGUAGE),
                                                    '<input id="{}" type="text"'.format(swappFields.CREATE_CODE),
                                                    '<p id="{}"'.format(swappCreateDictionaryPanel.CODE_HELP_ID),
                                                    button)]
        self.assertEqual(sorted(positions), positions)

        # The language it is created from is hidden with its label, until the choice requires it.
        field = panel.split('<div id="{}" hidden>'.format(swappCreateDictionaryPanel.LANGUAGE_FIELD_ID))[1]
        field = field.split("</div>")[0]
        self.assertIn('<label for="{}">'.format(swappFields.CREATE_LANGUAGE), field)
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(swappFields.CREATE_LANGUAGE,
                                                                       swappIdentifiers.FORM), field)
        self.assertNotIn(swappFields.CREATE_CODE, field)
        panel = swappCreateDictionaryPanel(self.tree.body_main.identifier,
                                           swappResources(["eng", "fra"], True, True,
                                                          True), swappDictionaryOrigin(swappCreatedSources.LANGUAGE,
                                                                                       "fra", "gal", True),
                                                                                       True).serialize()
        self.assertIn('<div id="{}">'.format(swappCreateDictionaryPanel.LANGUAGE_FIELD_ID), panel)
        self.assertIn('<option value="{}" selected>'.format(swappCreatedSources.LANGUAGE), panel)
        self.assertIn('<option value="fra" selected>', panel)
        self.assertEqual(2, panel.count(" selected"))

        # With what the user gave, when the dictionary could not be created.
        panel = swappCreateDictionaryPanel(self.tree.body_main.identifier, swappResources(list(), True, True, True),
                                           swappDictionaryOrigin(swappCreatedSources.FILLERS, "", '"g',
                                                                 True), True).serialize()
        self.assertIn(' value="&quot;g"', panel)
        self.assertIn('<option value="{}" selected>'.format(swappCreatedSources.FILLERS), panel)
        self.assertEqual(1, panel.count(" selected"))

        # Hidden until the user asks for it with the menu.
        panel = swappCreateDictionaryPanel(self.tree.body_main.identifier, swappResources(list(), True, True, True),
                                           swappDictionaryOrigin(), False).serialize()
        self.assertTrue(panel.strip().startswith('<fieldset id="{}" hidden>'.format(swappIdentifiers.CREATE_PANEL)))

    # -----------------------------------------------------------------------

    def test_what_a_dictionary_can_be_created_from(self):
        """What requires more dictionaries than SPPAS provides, or its fillers when they are missing, is disabled."""
        fillers = "the fillers of SPPAS"
        language = "the entries of the dictionary of a language"
        two = "by merging two languages"
        for languages, provided, expected in ((list(), True, [language, two]), (["fra"], True, [two]),
                                              (["eng", "fra"], True, list()), (["eng", "fra"], False, [fillers])):
            panel = swappCreateDictionaryPanel(self.tree.body_main.identifier,
                                               swappResources(languages, provided, True,
                                                              True), swappDictionaryOrigin(), True).serialize()
            disabled = [option.split("</option>")[0].strip() for option in panel.split(" disabled>")[1:]]
            self.assertEqual(expected, disabled)
            self.assertEqual(4 + len(languages), panel.count("</option>"))

    # -----------------------------------------------------------------------

    def test_the_criteria_and_the_footer(self):
        """The section of the criteria is hidden and empty; the footer says the file, and whether it is saved."""
        section = swappCriteriaSection(self.tree.body_main.identifier)
        self.assertEqual(0, section.children_size())
        self.assertIn('<section id="{}" hidden>'.format(swappCriteriaSection.ID), section.serialize())

        footer = swappDictionaryFooter(self.tree.body_footer.identifier)
        self.assertEqual('<pid="{}"></p>'.format(swappDictionaryFooter.ID), "".join(footer.serialize().split()))
        footer.set_state("/a/<fra>.dict", True)
        self.assertIn("/a/&lt;fra&gt;.dict — what you see is saved", footer.serialize())
        footer.set_state("/a/fra.dict", False)
        self.assertIn("/a/fra.dict — what you see is not saved", footer.serialize())
        footer.set_state("", False)
        self.assertEqual('<pid="{}"></p>'.format(swappDictionaryFooter.ID), "".join(footer.serialize().split()))

    # -----------------------------------------------------------------------

    def test_the_section_of_the_criteria(self):
        """The action it serves, one line per criterion, and its buttons; what is not relevant is disabled."""
        columns = [swappColumns.TOKEN, swappColumns.PRONUNCIATION]
        given = ((swappColumns.PRONUNCIATION, "startswith", "p"), (swappColumns.TOKEN, "not_contains", '"<'))
        proposed = swappProposedCriteria(criteria_of(swappCriteria.ALL, given), columns)
        section = swappCriteriaSection(self.tree.body_main.identifier, swappTasks.EXTRACT, proposed).serialize()
        self.assertIn('<section id="{}">'.format(swappCriteriaSection.ID), section)
        self.assertIn("Extract the tokens that meet criteria", section.split("<legend>")[1].split("</legend>")[0])
        column = swappFields.CRITERION_COLUMN
        function = swappFields.CRITERION_FUNCTION
        value = swappFields.CRITERION_VALUE
        self.assertEqual({swappFields.of(column, 1): swappColumns.PRONUNCIATION,
                          swappFields.of(function, 1): "startswith", swappFields.of(value, 1): "p",
                          swappFields.of(column, 2): swappColumns.TOKEN, swappFields.of(function, 2): "contains",
                          swappFields.of(swappFields.CRITERION_NEGATED, 2): "True", swappFields.of(value, 2): '"<',
                          "event_name": swappTasks.EXTRACT},
                         swappPageFields(section).submitted("event_name", swappTasks.EXTRACT))
        for name in swappColumns():
            expected = 2
            if name in columns:
                expected = 0
            self.assertEqual(expected, section.count('<option value="{}" disabled>'.format(name)), name)
        for name in ("equal", "gt", "lt"):
            self.assertEqual(2, section.count('<option value="{}" disabled>'.format(name)))
        for sent in (swappTasks.EXTRACT, "extract_any"):
            self.assertIn(' name="event_name" value="{}">'.format(sent), section)
        self.assertIn(' data-asks="extract_next_form"', section)

        self.assertEqual('Pronunciation starts with "p" and not (Token contains ""<")',
                         criteria_of(swappCriteria.ALL, given).get_text())
        self.assertEqual('Pronunciation starts with "p" or not (Token contains ""<")',
                         criteria_of(swappCriteria.ANY, given).get_text())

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
            self.assertEqual([swappTasks.IMPORT, swappTasks.OPEN, swappTasks.CREATE],
                             controller.get_relevant_actions())
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.assertEqual([swappTasks.OPEN, swappTasks.CREATE], controller.get_relevant_actions())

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
        if task in (swappTasks.OPEN, swappTasks.CREATE):
            return self.show_form(page, task)
        if task in (swappTasks.TAILOR, swappTasks.TAILOR_FILE):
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
        for identifier in (swappIdentifiers.OPEN_PANEL, swappIdentifiers.CREATE_PANEL):
            if form.startswith('<fieldset id="{}">'.format(identifier)):
                start = page.index('<fieldset id="{}"'.format(identifier))
                end = page.index("</fieldset>", start) + len("</fieldset>")
                return page[:start] + form + page[end:]

        if form.startswith('<section id="{}">'.format(swappCriteriaSection.ID)):
            return TestTailorphonRequests.place_criteria(page, form)

        self.assertTrue(form.startswith('<fieldset id="{}">'.format(swappActionForm.ID)))
        start = page.index('<section id="{}"'.format(swappActionBar.ID))
        return page[:start] + form + page[start:]

    # -----------------------------------------------------------------------

    @staticmethod
    def place_criteria(page: str, section: str) -> str:
        """Return a page with a section of the criteria in place of the former one, as TailorphonManager does.

        :param page: (str) The page
        :param section: (str) The section, in HTML

        """
        start = page.index('<section id="{}"'.format(swappCriteriaSection.ID))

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
                swappIdentifiers.FORM, name, html.escape(value, quote=True)) + page[end:]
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
        fields = swappPageFields(page).fields_of(swappIdentifiers.FORM)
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
        page = self.press(self.recipe.bake(dict()), swappTasks.OPEN)

        return self.open_from(page, language)

    # -----------------------------------------------------------------------

    def open_from(self, page: str, language: str) -> str:
        """Open the dictionary of a language from a page which shows the form, and return the page which shows it."""
        events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR)
        self.assertIn(swappFields.OPEN_LANGUAGE, events)
        events[swappFields.OPEN_LANGUAGE] = language

        return self.loaded(self.show(page, events))

    # -----------------------------------------------------------------------

    def import_file(self, page: str, language: str) -> str:
        """Import the file the test chose, and return the page which shows its progress, or why there is none."""
        page = self.press(page, swappTasks.IMPORT)
        events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR_FILE)
        self.assertIn(swappFields.IMPORT_LANGUAGE, events)
        events[swappFields.IMPORT_LANGUAGE] = language

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def import_new(self, page: str, code: str) -> str:
        """Import the file the test chose for a new language, and return the page as it is then.

        :param page: (str) The page the menu is in
        :param code: (str) The code of the language

        """
        page = self.press(page, swappTasks.IMPORT)
        events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR_FILE)
        TestTailorphonRequests.give_new_language(events, code)

        return self.show(page, events)

    # -----------------------------------------------------------------------

    @staticmethod
    def give_new_language(events: dict, code: str) -> None:
        """Write a new language in the fields of the action to import a dictionary, as TailorphonManager has them sent.

        :param events: (dict) What the form sends, which is changed
        :param code: (str) The code of the language

        """
        events[swappFields.IMPORT_CHOICE] = swappLanguageChoices.NEW
        events.pop(swappFields.IMPORT_LANGUAGE, None)
        events[swappFields.IMPORT_CODE] = code

    # -----------------------------------------------------------------------

    def changed(self) -> tuple:
        """Return the page and the folder of a dictionary which has changes that are not saved."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        state = folder.read_state()
        dictionary = folder.read_dictionary()
        dictionary.add_pron("vil", "v-i-l")
        folder.write_dictionary(dictionary, state.get_changed())

        return self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM)), folder

    # -----------------------------------------------------------------------

    @staticmethod
    def said(page: str, dialog: str = "error_dialog") -> str:
        """Return what a dialog of the page holds, the one of the errors by default."""
        start = page.index(">", page.index('<dialog id="{}"'.format(dialog))) + 1
        return page[start:page.index("</dialog>", start)].strip()

    # -----------------------------------------------------------------------

    def test_open(self):
        """Its progress, over the page, then its table and its file; the dictionary of SPPAS is never written."""
        page = self.press(self.recipe.bake(dict()), swappTasks.OPEN)
        events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR)
        self.assertIn(events[swappFields.OPEN_LANGUAGE], ("eng", "fra"))
        events[swappFields.OPEN_LANGUAGE] = "fra"

        # The progress is answered alone, with the folder of the session, which the page transmits from then on.
        answered = self.send(events)
        self.assertEqual(["progress", "record"], sorted(answered))
        self.assertTrue(answered["progress"].strip().startswith('<dialog id="progress_dialog"'))
        self.assertIn("Loading fra.dict", answered["progress"])
        self.assertEqual([swappFields.DEPOSIT_FOLDER], list(answered["record"]))

        # The page is the one which is asked for at the end.
        page = TestTailorphonRequests.place(page, answered)
        self.assertEqual(swappTasks.TAILOR, swappPageFields(page).fields_of(swappIdentifiers.FORM)["event_bake"])
        page = self.loaded(page)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertNotIn('<dialog id="progress_dialog"', page)
        self.assertIn('<fieldset id="{}" hidden>'.format(swappIdentifiers.OPEN_PANEL), page)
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
        page = self.press(page, swappTasks.OPEN)
        self.assertEqual(3, page.count('<th scope="row">'))
        page = self.open_from(page, "eng")
        self.assertEqual(1, page.count('<th scope="row">'))
        self.assertIn("eng.dict — what you see is saved", page)

        # One deposit folder was asked for, and the record of Tailorphon names it.
        self.assertEqual([swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER]],
                         os.listdir(self.space))

    # -----------------------------------------------------------------------

    def ask(self, page: str, task: str, given: dict) -> dict:
        """Press the button of an action which leaves the page the same, and return what the server answers.

        :param page: (str) The page which shows the dictionary
        :param task: (str) The task of the action
        :param given: (dict) What the user writes in its form

        """
        if ACTIONS.has_form(task) is True:
            page = self.show_form(page, ACTIONS.get_action(task).get_form_task())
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
        hidden = '<section id="{}" aria-label="Actions on the dictionary" hidden>'.format(swappActionBar.ID)
        shown = '<section id="{}" aria-label="Actions on the dictionary">'.format(swappActionBar.ID)
        page = self.press(self.recipe.bake(dict()), swappTasks.OPEN)
        self.assertIn(hidden, page)
        page = self.show(page, swappPageFields(page).submitted("event_name", swappTasks.TAILOR))
        self.assertIn('<dialog id="progress_dialog"', page)
        self.assertIn(hidden, page)
        page = self.loaded(page)
        self.assertIn(shown, page)
        self.assertNotIn('<fieldset id="{}">'.format(swappActionForm.ID), page)

        button = page[page.index('value="{}"'.format(swappTasks.REMOVE_TOKENS)):]
        self.assertTrue(button[:button.index(">")].endswith(" disabled"))

    # -----------------------------------------------------------------------

    def test_a_form_is_answered_alone(self):
        """The one of the menu or of an action on the dictionary, without the page nor the dictionary."""
        page = self.recipe.bake(dict())
        for task, identifier in ((swappTasks.OPEN, swappIdentifiers.OPEN_PANEL),
                                 (swappTasks.CREATE, swappIdentifiers.CREATE_PANEL)):
            answered = self.send(swappPageFields(page).submitted("event_name", task))
            self.assertEqual(["form"], list(answered))
            self.assertTrue(answered["form"].strip().startswith('<fieldset id="{}">'.format(identifier)))
        asked = self.send(swappPageFields(page).submitted("event_name", swappTasks.OPEN))
        for language in ("eng", "fra"):
            self.assertIn('<option value="{}">'.format(language), asked["form"])

        # The form of an action on the dictionary requires one.
        for task in WITH_FORM:
            events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
            events["event_name"] = ACTIONS.get_action(task).get_form_task()
            self.assertEqual(dict(), self.send(events))

        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        history = swappHistory()
        history.put("vil", ["v-i-l"])
        folder.write_removal(folder.read_dictionary(), history)
        page = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))

        # Only the one which offers the phonemes of the dictionary reads it.
        read_dictionary = swappModelFolder.read_dictionary
        for task in WITH_FORM:
            read = mock.Mock(side_effect=AssertionError)
            if task in (swappTasks.ADD_TOKEN, swappTasks.ADD_PRONUNCIATION, swappTasks.CHANGE_PRONUNCIATION):
                read = read_dictionary
            with mock.patch.object(swappModelFolder, "read_dictionary", read):
                answered = self.send(swappPageFields(page).submitted("event_name",
                                                                     ACTIONS.get_action(task).get_form_task()))
                self.assertEqual(["form"], list(answered))
                start = '<fieldset id="{}">'.format(swappActionForm.ID)
                if task == swappTasks.EXTRACT:
                    start = '<section id="{}">'.format(swappCriteriaSection.ID)
                self.assertTrue(answered["form"].strip().startswith(start))
                self.assertIn(' value="{}"'.format(task), answered["form"])
                self.assertNotIn(swappDictionaryTable.ID, answered["form"])

    # -----------------------------------------------------------------------

    def test_the_form_of_an_action_in_the_page(self):
        """It stands between the criteria and the actions on the dictionary, whose domain stays shown."""
        page = self.open("fra")
        events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
        for task in WITH_FORM:
            if task == swappTasks.RESTORE:
                continue
            events["event_bake"] = task
            asked = self.recipe.bake(events)
            if task == swappTasks.EXTRACT:
                self.assertIn('<section id="{}">'.format(swappCriteriaSection.ID), asked)
                self.assertNotIn('<fieldset id="{}">'.format(swappActionForm.ID), asked)
                continue
            positions = (
                asked.index('<section id="{}" hidden>'.format(swappCriteriaSection.ID)),
                asked.index('<fieldset id="{}">'.format(swappActionForm.ID)),
                asked.index('<section id="{}" aria-label="Actions on the dictionary">'.format(swappActionBar.ID)),
                asked.index("<table")
            )
            self.assertEqual(sorted(positions), list(positions))
            self.assertEqual(1, main_of(asked).count('aria-expanded="true"'))

    # -----------------------------------------------------------------------

    def test_what_an_action_finds(self):
        """The dialog of the result is answered alone, and the dictionary stays as it was."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        state = folder.read_state()

        answered = self.ask(page, swappTasks.LOOK_UP, {swappFields.TOKEN: "petit"})
        self.assertEqual(["dialog"], list(answered))
        self.assertIn("Look up a token: petit", answered["dialog"])
        self.assertEqual(2, answered["dialog"].count('<th scope="row">'))

        answered = self.ask(page, swappTasks.LOOK_UP, {swappFields.TOKEN: "petiit"})
        self.assertIn("The dictionary does not contain &quot;petiit&quot;.", answered["dialog"])

        answered = self.ask(page, swappTasks.HOMOPHONES, dict())
        self.assertIn("Nothing was found.", answered["dialog"])

        answered = self.ask(page, swappTasks.DISTRIBUTION, {swappFields.N: "2"})
        self.assertIn('<tr><th scope="row">t-i</th><td>2</td></tr>', answered["dialog"])

        answered = self.ask(page, swappTasks.ORTHOGRAPHIC_NEIGHBORS, {swappFields.TOKEN: "petis"})
        self.assertEqual(2, answered["dialog"].count('<th scope="row">petit</th>'))

        answered = self.ask(page, swappTasks.PRONUNCIATION_NEIGHBORS, {swappFields.TOKEN: "petit"})
        self.assertIn("Nothing was found.", answered["dialog"])

        answered = self.ask(page, swappTasks.SUSPICIOUS, {swappFields.of(swappFields.THRESHOLD, FEWER): "0.7"})
        self.assertIn("2 phonemes for 3 characters: fewer than 0.7 times as many", answered["dialog"])
        self.assertIn("3 phonemes for 5 characters: fewer than 0.7 times as many", answered["dialog"])
        self.assertEqual(2, answered["dialog"].count('<th scope="row">'))

        self.assertEqual(state.serialize(), folder.read_state().serialize())
        shown = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))
        self.assertEqual(3, shown.count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def search(self, page: str, criteria: tuple, sent: str) -> dict:
        """Write criteria, press one of the buttons which apply them, and return what the server answers at the end.

        :param page: (str) The page which shows the dictionary
        :param criteria: (tuple) What each one bears on, its function, True if it is negated, and its value
        :param sent: (str) What the button sends

        """
        page = self.show_form(page, ACTIONS.get_action(swappTasks.EXTRACT).get_form_task())
        events = swappPageFields(page).submitted("event_name", sent)
        for rank, (column, function, negated, value) in enumerate(criteria, 1):
            if rank > 1:
                # One more criterion is asked for: what the user wrote stays.
                events["event_name"] = ACTIONS.get_action(swappTasks.EXTRACT).get_next_form_task()
                answered = self.send(events)
                self.assertEqual(["form"], list(answered))
                page = TestTailorphonRequests.place_criteria(page, answered["form"])
                written = swappPageFields(page).submitted("event_name", sent)
                events["event_name"] = sent
                self.assertEqual(events, {name: written[name] for name in events})
                events = written
            for name, given in ((swappFields.CRITERION_COLUMN, column), (swappFields.CRITERION_FUNCTION, function),
                                (swappFields.CRITERION_VALUE, value)):
                self.assertIn(swappFields.of(name, rank), events)
                events[swappFields.of(name, rank)] = given
            self.assertNotIn(swappFields.of(swappFields.CRITERION_NEGATED, rank), events)
            if negated is True:
                events[swappFields.of(swappFields.CRITERION_NEGATED, rank)] = "True"

        answered = self.send(events)
        if ("progress" in answered) is False:
            return answered
        ended = self.ended(TestTailorphonRequests.place(page, answered))
        self.assertEqual(sent, ended["event_name"])
        ended.update(events)

        return self.send(ended)

    # -----------------------------------------------------------------------

    def test_the_tokens_which_meet_criteria(self):
        """They are in the dialog of the result, with the criteria in words, and are saved."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        state = folder.read_state()
        criteria = ((swappColumns.PRONUNCIATION, "startswith", False, "p"),
                    (swappColumns.PRONUNCIATION, "contains", True, "@"))
        any_of_them = ACTIONS.get_action(swappTasks.EXTRACT).get_any_task()
        for sent, logic, expected in ((swappTasks.EXTRACT, "and", "petit;p-@-t-i\npetit;p-t-i\n"),
                                      (any_of_them, "or", "petit;p-@-t-i\npetit;p-t-i\nr&b;E-R\n")):
            answered = self.search(page, criteria, sent)
            self.assertEqual(["dialog"], list(answered))
            self.assertIn("Pronunciation starts with &quot;p&quot; " + logic +
                          " not (Pronunciation contains &quot;@&quot;)", answered["dialog"])
            self.assertEqual(expected.count("\n"), answered["dialog"].count('<th scope="row">'))

            shown = TestTailorphonRequests.place(page, answered)
            saved = self.save_result(shown, self.root, logic + ".csv")
            self.assertIn(os.path.join(self.root, logic + ".csv"), saved["dialog"])
            with open(os.path.join(self.root, logic + ".csv"), "r", encoding="utf-8") as fd:
                self.assertEqual("Token;Pronunciation\n" + expected, fd.read())

        answered = self.search(page, ((swappColumns.TOKEN, "exact", False, "<b>"),), swappTasks.EXTRACT)
        self.assertIn("Nothing was found.", answered["dialog"])
        self.assertNotIn("<b>", answered["dialog"])
        self.assertEqual(state.serialize(), folder.read_state().serialize())

    # -----------------------------------------------------------------------

    def test_the_tokens_which_meet_criteria_online(self):
        """The result is a download."""
        page = self.open("fra")
        with mock.patch.object(swapp_settings, "served_locally", False):
            shutil.copytree(self.space, swappDepositSettings().space)
            self.recipe = swappTailorphonResponseRecipe()
            answered = self.search(page, ((swappColumns.TOKEN, "contains", False, "&"),), swappTasks.EXTRACT)
            shown = TestTailorphonRequests.place(page, answered)
            asked = self.ask_for_page(shown, self.save_result(shown, "", "found.csv"))
            self.assertEqual("Token;Pronunciation\nr&b;E-R\n".encode("utf-8"), self.download(asked))

    # -----------------------------------------------------------------------

    def test_criteria_on_the_syllables(self):
        """They require that the dictionary is syllabified: what they bear on is disabled until then."""
        page = self.open("fra")
        disabled = '<option value="{}" disabled>'.format(swappColumns.SYLLABLES)
        self.assertIn(disabled, self.show_form(page, ACTIONS.get_action(swappTasks.EXTRACT).get_form_task()))
        criteria = ((swappColumns.SYLLABLES, "exact", False, "p-@"),)
        self.assertEqual({"error": MSG_SYLLABLES_EXPECTED}, self.search(page, criteria, swappTasks.EXTRACT))

        page = self.syllabify(page, "fra")
        self.assertNotIn(disabled, self.show_form(page, ACTIONS.get_action(swappTasks.EXTRACT).get_form_task()))
        answered = self.search(page, criteria, swappTasks.EXTRACT)
        self.assertIn("Syllables is exactly &quot;p-@&quot;", answered["dialog"])
        self.assertEqual(2, answered["dialog"].count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def test_criteria_which_are_refused(self):
        """A regular expression which is not valid is said; what no page sends is ignored."""
        page = self.open("fra")
        with mock.patch.object(swappTailorphonModel, "perform", side_effect=AssertionError):
            self.assertEqual({"error": MSG_EXPECTED_REGEXP},
                             self.search(page, ((swappColumns.TOKEN, "regexp", False, "("),), swappTasks.EXTRACT))
            self.assertEqual(dict(),
                             self.search(page, ((swappColumns.TOKEN, "aligned", False, "a"),), swappTasks.EXTRACT))
            self.assertEqual(dict(), self.search(page, (("frequency", "exact", False, "a"),), swappTasks.EXTRACT))
            events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
            events["event_name"] = swappTasks.EXTRACT
            self.assertEqual(dict(), self.send(events))

    # -----------------------------------------------------------------------

    def test_the_progress_of_an_action(self):
        """A search, a syllabification: its progress alone, named by what the user asked for; not a token."""
        page = self.open("fra")
        for task, given, said in ((swappTasks.HOMOPHONES, dict(), "Find the homophones"),
                                  (swappTasks.MINIMAL_PAIRS, dict(), "Find the minimal pairs"),
                                  (swappTasks.DISTRIBUTION, {swappFields.N: "3"},
                                   "Compute a distribution: n = 3, phonemes"),
                                  (swappTasks.ORTHOGRAPHIC_NEIGHBORS, {swappFields.TOKEN: "<a>"}, ": &lt;a&gt;"),
                                  (swappTasks.PRONUNCIATION_NEIGHBORS, {swappFields.TOKEN: "petit"}, ": petit"),
                                  (swappTasks.SUSPICIOUS, dict(), "Find the suspicious pronunciations"),
                                  (swappTasks.SYLLABIFY, dict(), MSG_SYLLABIFYING)):
            shown = page
            if ACTIONS.has_form(task) is True:
                shown = self.show_form(page, ACTIONS.get_action(task).get_form_task())
            events = swappPageFields(shown).submitted("event_name", task)
            events.update(given)
            answered = self.send(events)
            self.assertEqual(["progress", "record"], sorted(answered))
            label = answered["progress"].split('aria-label="')[1].split('"')[0]
            self.assertIn(said, label)
            self.ended(TestTailorphonRequests.place(shown, answered))

        self.assertEqual(["dialog"], list(self.send(dict(swappPageFields(page).fields_of(swappIdentifiers.FORM),
                                                         event_name=swappTasks.LOOK_UP))))

    # -----------------------------------------------------------------------

    def test_the_result_is_the_one_which_was_asked_for(self):
        """The page is not shown the result of another action, nor what was found with something else."""
        page = self.open("fra")
        form = self.show_form(page, ACTIONS.get_action(swappTasks.DISTRIBUTION).get_form_task())
        events = swappPageFields(form).submitted("event_name", swappTasks.DISTRIBUTION)
        fields = dict(events)
        fields.update(self.ended(TestTailorphonRequests.place(page, self.send(events))))
        self.assertIn("dialog", self.send(fields))

        fields[swappFields.N] = "3"
        self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_PERFORMED)}, self.send(fields))
        fields[swappFields.N] = "2"
        fields["event_name"] = swappTasks.HOMOPHONES
        self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_PERFORMED)}, self.send(fields))

        # Another dictionary takes the place of the one it was found in.
        self.open_from(self.press(page, swappTasks.OPEN), "eng")
        fields["event_name"] = swappTasks.DISTRIBUTION
        self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_PERFORMED)}, self.send(fields))

    # -----------------------------------------------------------------------

    def test_a_process_which_cannot_be_started(self):
        """It is said, and nothing is done."""
        page = self.open("fra")
        with mock.patch.object(swappProcess, "start", side_effect=OSError):
            self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_PERFORMED)},
                             self.ask(page, swappTasks.HOMOPHONES, dict()))
            shown = self.press(page, swappTasks.OPEN)
            self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_PERFORMED)},
                             self.send(swappPageFields(shown).submitted("event_name", swappTasks.TAILOR)))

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
        page = self.show_form(page, ACTIONS.get_action(swappTasks.SYLLABIFY).get_form_task())
        events = swappPageFields(page).submitted("event_name", swappTasks.SYLLABIFY)
        self.assertIn(swappFields.RULES_LANGUAGE, events)
        events[swappFields.RULES_LANGUAGE] = language

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def test_syllabify(self):
        """The page shows the syllables, their classes and their structures, and still does at the next request."""
        row = '<tr><th scope="row">petit</th><td>p-@-t-i</td><td>p-@.t-i</td><td>P-V.P-V</td><td>C-V.C-V</td></tr>'
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        state = folder.read_state()
        self.assertEqual(2, page.count('<th scope="col">'))
        self.assertIn('<option value="syllables" disabled>',
                      self.show_form(page, ACTIONS.get_action(swappTasks.DISTRIBUTION).get_form_task()))

        # The table is answered alone, with what the page transmits from then on.
        progress = self.ask_to_syllabify(page, "fra")
        self.assertIn("<table", progress)
        answered = self.send(self.ended(progress))
        self.assertEqual(["record", "table"], sorted(answered))
        self.assertEqual(swappTasks.SYLLABIFY, answered["record"][swappFields.SHOWN_TASK])

        page = self.syllabify(page, "fra")
        self.assertEqual("", TestTailorphonRequests.said(page))
        for shown in (page, self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))):
            self.assertIn("The tokens and their pronunciations, syllabified", shown)
            self.assertEqual(5, shown.count('<th scope="col">'))
            for column in ("Syllables", "Syllable classes", "Syllable structures"):
                self.assertIn(column, shown)
            self.assertIn(row, TestTailorphonRequests.rows_of(shown))
            self.assertEqual(3, len(TestTailorphonRequests.rows_of(shown)))
        self.assertEqual("fra", folder.read_syllables().get_language())
        self.assertEqual(state.serialize(), folder.read_state().serialize())

        # A distribution can be computed over the syllables.
        answered = self.ask(page, swappTasks.DISTRIBUTION, {swappFields.N: "1", swappFields.UNIT: swappUnits.CLASSES})
        self.assertIn('<tr><th scope="row">P-V</th><td>2</td></tr>', answered["dialog"])

        # The syllables of another language take their place.
        page = self.syllabify(page, "eng")
        self.assertEqual(5, page.count('<th scope="col">'))
        self.assertEqual("eng", folder.read_syllables().get_language())

    # -----------------------------------------------------------------------

    def test_nothing_else_is_done_while_the_dictionary_is_syllabified(self):
        """The progress is shown again, over the dictionary, and what would ask an action is not answered."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        goes_on = threading.Event()
        annotate = Syllabifier.annotate

        def wait_for_it(syllabifier, phonemes):
            goes_on.wait(10)
            return annotate(syllabifier, phonemes)

        with mock.patch.object(Syllabifier, "annotate", wait_for_it):
            page = self.ask_to_syllabify(page, "fra")
            process = swappPageFields(page).fields_of(swappIdentifiers.FORM)[PROCESS_FIELD]
            while len(swappProcess(process).read()[1]) == 0:
                time.sleep(0.01)

            # An action which is answered alone.
            for task in (swappTasks.HOMOPHONES, swappTasks.SAVE, swappTasks.TAILOR, swappTasks.REMOVE_TOKEN):
                events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
                events["event_name"] = task
                events[swappFields.TOKEN] = "petit"
                answered = self.send(events)
                self.assertEqual(["progress", "record"], sorted(answered))
                self.assertEqual(process,
                                 swappPageFields(answered["progress"]).fields_of(swappIdentifiers.FORM)[PROCESS_FIELD])
            self.assertEqual(2, len(folder.read_dictionary()))

            # The page: the dictionary, and over it the progress.
            for task in ("", swappTasks.IMPORT, swappTasks.SYLLABIFY):
                events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
                self.assertEqual(process, events[PROCESS_FIELD])
                events.pop("event_name")
                events["event_bake"] = task
                shown = self.recipe.bake(events)
                self.assertIn('<dialog id="progress_dialog"', shown)
                self.assertIn('aria-label="{}"'.format(MSG_SYLLABIFYING), shown)
                self.assertEqual(3, shown.count('<th scope="row">'))
                self.assertIn('<fieldset id="{}" hidden>'.format(swappIdentifiers.IMPORT_PANEL), shown)
                self.assertNotIn('<fieldset id="{}">'.format(swappActionForm.ID), shown)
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
        answered = self.change(page, swappTasks.ADD_TOKEN,
                               {swappFields.TOKEN: "pot", swappFields.of(swappFields.PRONUNCIATIONS, 1): "p O"})
        self.assertEqual('<tr><th scope="row">pot</th><td>p-O</td><td></td><td></td><td></td></tr>',
                         answered["rows"][0]["rows"])
        page = self.assert_changed(page, answered)

        answered = self.change(page, swappTasks.REMOVE_PRONUNCIATION,
                               {swappFields.TOKEN: "petit", swappFields.PRONUNCIATION: "p-t-i"})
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

        page = self.open_from(self.press(page, swappTasks.OPEN), "eng")
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(['<tr><th scope="row">small</th><td>s-m-O:-l</td></tr>'],
                         TestTailorphonRequests.rows_of(page))
        self.assertEqual(2, page.count('<th scope="col">'))

    # -----------------------------------------------------------------------

    def test_the_language_which_is_proposed_first(self):
        """It is the one of the dictionary, by its code when it is a new one, if SPPAS syllabifies it."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        for language, code, first in (("fra", "", "fra"), ("eng", "", "eng"), ("", "eng", "eng"),
                                      ("", "fra", "fra")):
            folder.write_dictionary(folder.read_dictionary(),
                                    swappDictionaryState("/a/a.dict", True, language, code, False))
            form = self.show_form(page, ACTIONS.get_action(swappTasks.SYLLABIFY).get_form_task())
            events = swappPageFields(form).submitted("event_name", swappTasks.SYLLABIFY)
            self.assertEqual(first, events[swappFields.RULES_LANGUAGE])
            form = form[form.index('<select id="{}"'.format(swappFields.RULES_LANGUAGE)):]
            form = form[:form.index("</select>")]
            self.assertEqual(2, form.count("<option"))
            self.assertLess(form.index('value="{}"'.format(first)),
                            form.index('value="{}"'.format({"fra": "eng", "eng": "fra"}[first])))

        # A new language SPPAS does not syllabify: one of the others is proposed.
        folder.write_dictionary(folder.read_dictionary(), swappDictionaryState("/a/a.dict", True, "", "xyz", False))
        form = self.show_form(page, ACTIONS.get_action(swappTasks.SYLLABIFY).get_form_task())
        self.assertIn(swappPageFields(form).submitted("event_name", swappTasks.SYLLABIFY)[swappFields.RULES_LANGUAGE],
                      ("eng", "fra"))

    # -----------------------------------------------------------------------

    def test_a_syllabification_which_is_refused_or_fails(self):
        """It is said in the dialog of the errors, and the dictionary stays as it was."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        for language in ("xxx", ""):
            answered = self.ask_to_syllabify(page, language)
            self.assertNotIn('<dialog id="progress_dialog"', answered)
            self.assertIn(MSG_NO_SYLLABIFICATION, TestTailorphonRequests.said(answered))
            self.assertEqual(2, answered.count('<th scope="col">'))
        self.assertEqual(swappSyllables().serialize(), folder.read_syllables().serialize())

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
        self.assertEqual("fra", folder.read_syllables().get_language())

        # The rules are no longer there: the action is not relevant, and the page shows the dictionary alone.
        page = self.syllabify(page, "fra")
        self.assertEqual(5, page.count('<th scope="col">'))
        shutil.rmtree(self.syll)
        os.makedirs(self.syll)
        page = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))
        self.assertIn(swappFailures().get_text(swappFailures.NO_RULES), TestTailorphonRequests.said(page))
        self.assertEqual(2, page.count('<th scope="col">'))
        button = page[page.index('value="{}"'.format(ACTIONS.get_action(swappTasks.SYLLABIFY).get_form_task())):]
        self.assertTrue(button[:button.index(">")].endswith(" disabled"))
        events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
        events["event_name"] = swappTasks.SYLLABIFY
        events[swappFields.RULES_LANGUAGE] = "fra"
        self.assertEqual(dict(), self.send(events))

    # -----------------------------------------------------------------------

    def change(self, page: str, task: str, given: dict) -> dict:
        """Do an action which changes the dictionary, and return what the page receives.

        :param page: (str) The page which shows the dictionary
        :param task: (str) The task of the action
        :param given: (dict) What the user writes in its form

        """
        events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
        events["event_name"] = task
        events.update(given)

        return self.send(events)

    # -----------------------------------------------------------------------

    @staticmethod
    def rows_of(page: str) -> list:
        """Return the rows of the dictionary a page shows, one string each."""
        start = page.index("<tbody>", page.index('<table id="{}">'.format(swappDictionaryTable.ID))) + len("<tbody>")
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

        written = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))
        self.assertEqual(TestTailorphonRequests.rows_of(written), rows)
        self.assertIn("fra.dict — what you see is not saved", answered["footer"])
        self.assertTrue(answered["footer"].strip().startswith('<p id="{}">'.format(swappDictionaryFooter.ID)))
        for button in (swappTasks.OPEN, swappTasks.SAVE, swappTasks.HOMOPHONES,
                       ACTIONS.get_action(swappTasks.CHANGE_PRONUNCIATION).get_form_task()):
            self.assertIn(button, answered["relevant"])

        return written

    # -----------------------------------------------------------------------

    def test_the_dictionary_is_changed(self):
        """The rows of the token are answered, and neither the page, nor the rows of the other tokens."""
        page = self.open("fra")
        restore = ACTIONS.get_action(swappTasks.RESTORE).get_form_task()
        row = '<tr><th scope="row">{:s}</th><td>{:s}</td></tr>'

        given = {swappFields.TOKEN: "Pot", swappFields.of(swappFields.PRONUNCIATIONS, 1): "p i"}
        answered = self.change(page, swappTasks.ADD_TOKEN, given)
        self.assertEqual(["rows", "relevant", "footer"], list(answered))
        self.assertEqual(1, len(answered["rows"]))
        self.assertEqual("pot", answered["rows"][0]["token"])
        self.assertEqual(row.format("pot", "p-i"), answered["rows"][0]["rows"])
        self.assertNotIn(restore, answered["relevant"])
        page = self.assert_changed(page, answered)

        # The keys of the form are the phonemes of the dictionary: it has one more.
        answered = self.change(page, swappTasks.ADD_PRONUNCIATION,
                               {swappFields.TOKEN: "pot", swappFields.PRONUNCIATION: "p-O"})
        self.assertEqual(["rows", "relevant", "footer", "form"], list(answered))
        self.assertIn('class="wexa-key-piano-key" value="O"', answered["form"])
        self.assertEqual({swappFields.TOKEN: "pot", swappFields.PRONUNCIATION: "p-O",
                          "event_name": swappTasks.ADD_PRONUNCIATION},
                         swappPageFields(answered["form"]).submitted("event_name", swappTasks.ADD_PRONUNCIATION))
        self.assertEqual(row.format("pot", "p-i") + "\n" + row.format("pot", "p-O"), answered["rows"][0]["rows"])
        page = self.assert_changed(page, answered)

        answered = self.change(page, swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "Petit"})
        self.assertEqual([{"token": "petit", "after": "", "rows": ""}], answered["rows"])
        self.assertNotIn("form", answered)
        self.assertIn(restore, answered["relevant"])
        page = self.assert_changed(page, answered)

        # The form shows the removed tokens the history has then.
        self.change(page, swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "r&b"})
        page = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))
        answered = self.change(page, swappTasks.RESTORE, {swappFields.RANK: "1"})
        self.assertEqual(2, answered["rows"][0]["rows"].count("<tr>"))
        self.assertEqual(1, answered["form"].count("<option"))
        self.assertNotIn(" disabled", answered["form"])
        self.assertIn(restore, answered["relevant"])
        page = self.assert_changed(page, answered)
        answered = self.change(page, swappTasks.RESTORE, {swappFields.RANK: "1"})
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
        given = {swappFields.TOKEN: "petit", swappFields.PRONUNCIATION: "p-@-t-i"}
        answered = self.change(page, swappTasks.REMOVE_PRONUNCIATION, given)
        self.assertEqual('<tr><th scope="row">petit</th><td>p-t-i</td></tr>', answered["rows"][0]["rows"])
        self.assertEqual({swappFields.TOKEN: "petit", swappFields.PRONUNCIATION: "p-t-i",
                          "event_name": swappTasks.REMOVE_PRONUNCIATION},
                         swappPageFields(answered["form"]).submitted("event_name", swappTasks.REMOVE_PRONUNCIATION))
        page = self.assert_changed(page, answered)

        given[swappFields.PRONUNCIATION] = "p-t-i"
        answered = self.change(page, swappTasks.REMOVE_PRONUNCIATION, given)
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
            given = {swappFields.TOKEN: "pot{}".format(number)}
            for rank, pronunciation in enumerate(written, 1):
                given[swappFields.of(swappFields.PRONUNCIATIONS, rank)] = pronunciation
            answered = self.change(page, swappTasks.ADD_TOKEN, given)
            self.assertEqual(said, answered.get("info", ""))
            page = self.assert_changed(page, answered)

        # An addition which is refused says only why it is.
        given = {swappFields.TOKEN: "petit", swappFields.of(swappFields.PRONUNCIATIONS, 1): "p-i",
                 swappFields.of(swappFields.PRONUNCIATIONS, 2): ""}
        self.assertEqual(["error"], list(self.change(page, swappTasks.ADD_TOKEN, given)))

    # -----------------------------------------------------------------------

    def test_the_homophones_and_the_neighbors(self):
        """The page shows them, once tokens which have some were added."""
        page = self.open("fra")
        for token in ("pot", "pos"):
            given = {swappFields.TOKEN: token, swappFields.of(swappFields.PRONUNCIATIONS, 1): "p-o"}
            page = self.assert_changed(page, self.change(page, swappTasks.ADD_TOKEN, given))

        shown = self.ask(page, swappTasks.HOMOPHONES, dict())["dialog"]
        self.assertIn("<td>pot</td>", shown)
        self.assertIn("<td>pos</td>", shown)

        shown = self.ask(page, swappTasks.ORTHOGRAPHIC_NEIGHBORS, {swappFields.TOKEN: "pot"})["dialog"]
        self.assertIn('<th scope="row">pos</th><td>p-o</td>', shown)

        shown = self.ask(page, swappTasks.PRONUNCIATION_NEIGHBORS, {swappFields.TOKEN: "pot"})["dialog"]
        self.assertIn("Nothing was found.", shown)

    # -----------------------------------------------------------------------

    def test_a_form_is_asked_for_again(self):
        """With one more pronunciation to write, or with the pronunciations of the token the user wrote."""
        page = self.show_form(self.open("fra"), ACTIONS.get_action(swappTasks.ADD_TOKEN).get_form_task())
        events = swappPageFields(page).submitted("event_name", swappTasks.ADD_TOKEN)
        self.assertNotIn(swappFields.of(swappFields.PRONUNCIATIONS, 2), events)
        events["event_name"] = ACTIONS.get_action(swappTasks.ADD_TOKEN).get_next_form_task()
        events[swappFields.TOKEN] = "pot"
        events[swappFields.of(swappFields.PRONUNCIATIONS, 1)] = "p-o"
        answered = self.send(events)
        self.assertEqual({swappFields.TOKEN: "pot", swappFields.of(swappFields.PRONUNCIATIONS, 1): "p-o",
                          swappFields.of(swappFields.PRONUNCIATIONS, 2): "", "event_name": swappTasks.ADD_TOKEN},
                         swappPageFields(answered["form"]).submitted("event_name", swappTasks.ADD_TOKEN))

        for task in (swappTasks.CHANGE_PRONUNCIATION, swappTasks.REMOVE_PRONUNCIATION):
            events["event_name"] = ACTIONS.get_action(task).get_next_form_task()
            events[swappFields.TOKEN] = "Petit"
            answered = self.send(events)
            self.assertEqual(["form"], list(answered))
            self.assertIn('<option value="p-@-t-i">', answered["form"])
            self.assertIn('<option value="p-t-i">', answered["form"])

            events[swappFields.TOKEN] = "petiit"
            answered = self.send(events)
            self.assertEqual('The dictionary does not contain "petiit".', answered["error"])
            self.assertNotIn("<option", answered["form"])

        # The form of another action does not take what was written in this one.
        events["event_name"] = ACTIONS.get_action(swappTasks.ADD_PRONUNCIATION).get_form_task()
        self.assertNotIn("petiit", self.send(events)["form"])

    # -----------------------------------------------------------------------

    def test_a_pronunciation_is_changed(self):
        """The rows of the token are answered, with the form, where the new pronunciation is the chosen one."""
        page = self.open("fra")
        given = {swappFields.TOKEN: "Petit", swappFields.PRONUNCIATION: "p-t-i",
                 swappFields.NEW_PRONUNCIATION: "p t i t"}
        answered = self.change(page, swappTasks.CHANGE_PRONUNCIATION, given)
        self.assertEqual("petit", answered["rows"][0]["token"])
        self.assertEqual(2, answered["rows"][0]["rows"].count("<tr>"))
        self.assertIn("<td>p-t-i-t</td>", answered["rows"][0]["rows"])
        self.assertEqual({swappFields.TOKEN: "Petit", swappFields.PRONUNCIATION: "p-t-i-t",
                          swappFields.NEW_PRONUNCIATION: "p t i t",
                          "event_name": swappTasks.CHANGE_PRONUNCIATION},
                         swappPageFields(answered["form"]).submitted("event_name", swappTasks.CHANGE_PRONUNCIATION))
        self.assertNotIn(ACTIONS.get_action(swappTasks.RESTORE).get_form_task(), answered["relevant"])
        page = self.assert_changed(page, answered)

        self.assertEqual({"error": '"petit" does not have the pronunciation "p-t-i".'},
                         self.change(page, swappTasks.CHANGE_PRONUNCIATION, given))

    # -----------------------------------------------------------------------

    def test_the_dictionary_is_read_once(self):
        """A request reads it when it needs it, and keeps it until the response; the next one reads it again."""
        page = self.open("fra")
        first = swappFields.of(swappFields.PRONUNCIATIONS, 1)
        load = sppasDictPron.load
        for task, given, expected in (
                (swappTasks.ADD_TOKEN, {swappFields.TOKEN: "pot", first: "p-O"}, 1),
                (swappTasks.ADD_PRONUNCIATION, {swappFields.TOKEN: "pot", swappFields.PRONUNCIATION: "p-o"}, 1),
                (swappTasks.CHANGE_PRONUNCIATION,
                 {swappFields.TOKEN: "pot", swappFields.PRONUNCIATION: "p-o",
                  swappFields.NEW_PRONUNCIATION: "p-o-t"}, 1),
                (swappTasks.REMOVE_PRONUNCIATION, {swappFields.TOKEN: "pot", swappFields.PRONUNCIATION: "p-O"}, 1),
                (swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "pot"}, 1),
                (swappTasks.RESTORE, {swappFields.RANK: "1"}, 1),
                (ACTIONS.get_action(swappTasks.CHANGE_PRONUNCIATION).get_next_form_task(),
                 {swappFields.TOKEN: "petit"}, 1),
                (swappTasks.LOOK_UP, {swappFields.TOKEN: "petit"}, 1),
                (ACTIONS.get_action(swappTasks.REMOVE_TOKEN).get_form_task(), dict(), 0)):
            with mock.patch.object(sppasDictPron, "load", autospec=True, side_effect=load) as loaded:
                self.assertNotIn("error", self.change(page, task, given))
            self.assertEqual(expected, loaded.call_count, task)

    # -----------------------------------------------------------------------

    def test_a_change_which_is_refused_or_fails(self):
        """Only the cause is answered: the dictionary, the page and its form stay as they were."""
        page = self.open("fra")
        first = swappFields.of(swappFields.PRONUNCIATIONS, 1)
        for task, given, said in (
                (swappTasks.ADD_TOKEN, {swappFields.TOKEN: "petit", first: "p-o"},
                 'The dictionary already contains "petit".'),
                (swappTasks.ADD_TOKEN, dict(), MSG_EMPTY_TOKEN),
                (swappTasks.ADD_TOKEN, {swappFields.TOKEN: "pot"}, MSG_EMPTY_PRONUNCIATION),
                (swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "pot"}, 'The dictionary does not contain "pot".'),
                (swappTasks.REMOVE_PRONUNCIATION, {swappFields.TOKEN: "pot"},
                 'The dictionary does not contain "pot".'),
                (swappTasks.ADD_PRONUNCIATION, {swappFields.TOKEN: "petit", swappFields.PRONUNCIATION: "p-t-i"},
                 '"petit" already has the pronunciation "p-t-i".')):
            self.assertEqual({"error": said}, self.change(page, task, given))

        with mock.patch.object(swappModelFolder, "write_removal", side_effect=IOError):
            self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_CHANGED)},
                             self.change(page, swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "petit"}))
        written = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))
        self.assertEqual(TestTailorphonRequests.rows_of(page), TestTailorphonRequests.rows_of(written))
        self.assertIn("fra.dict — what you see is saved", written)

        # Nothing was removed: what is sent all the same is not done. Then the rank is not in the history.
        self.assertEqual(dict(), self.change(page, swappTasks.RESTORE, {swappFields.RANK: "1"}))
        self.change(page, swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "petit"})
        self.assertEqual({"error": MSG_NOT_IN_HISTORY}, self.change(page, swappTasks.RESTORE, {swappFields.RANK: "2"}))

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

        self.assertEqual((100, 1000), (swappMinimalPairsSearch.ONLINE_LIMIT, swappMinimalPairsSearch.LOCAL_LIMIT))
        with mock.patch.object(swappMinimalPairsSearch, "LOCAL_LIMIT", 2):
            answered = self.ask(page, swappTasks.MINIMAL_PAIRS, dict())
            self.assertEqual(2, answered["dialog"].count('<th scope="row">'))
            self.assertIn('<th scope="row">bol</th><td>b-O-l|b-o-l</td><td>vol</td><td>v-O-l|v-o-l</td>',
                          answered["dialog"])
        with mock.patch.object(swappMinimalPairsSearch, "LOCAL_LIMIT", 1):
            answered = self.ask(page, swappTasks.MINIMAL_PAIRS, dict())
            self.assertIn("2 minimal pairs were found.", answered["dialog"])
            self.assertNotIn("<table", answered["dialog"])
            self.assertEqual((0, 2), (len(folder.read_result().get_rows()), folder.read_result().get_nb_rows()))
        with mock.patch.object(swapp_settings, "served_locally", False), mock.patch.object(swappMinimalPairsSearch,
                                                                                           "ONLINE_LIMIT", 1):
            shutil.copytree(self.space, swappDepositSettings().space)
            answered = self.ask(page, swappTasks.MINIMAL_PAIRS, dict())
            self.assertIn("2 minimal pairs were found.", answered["dialog"])
            self.assertNotIn("<table", answered["dialog"])

    # -----------------------------------------------------------------------

    def test_the_pronunciation_neighbors_of_a_token(self):
        """They are sought only for a token the dictionary contains: no process is started for another one."""
        page = self.show_form(self.open("fra"), ACTIONS.get_action(swappTasks.PRONUNCIATION_NEIGHBORS).get_form_task())
        events = swappPageFields(page).submitted("event_name", swappTasks.PRONUNCIATION_NEIGHBORS)
        for token in ("vol", ""):
            events[swappFields.TOKEN] = token
            with mock.patch.object(swappProcess, "start", side_effect=AssertionError):
                self.assertEqual({"error": 'The dictionary does not contain "{}".'.format(token)}, self.send(events))

        with mock.patch.object(swappModelFolder, "read_dictionary", side_effect=IOError):
            self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_READ)}, self.send(events))

        # The case of the token does not matter.
        answered = self.ask(page, swappTasks.PRONUNCIATION_NEIGHBORS, {swappFields.TOKEN: "Petit"})
        self.assertEqual(["dialog"], list(answered))

    # -----------------------------------------------------------------------

    def test_an_action_which_is_refused_or_fails(self):
        """The cause is said in the dialog of the errors, and no dialog is answered."""
        page = self.open("fra")
        for n in ("0", "", "1.5"):
            self.assertEqual({"error": MSG_WRONG_N}, self.ask(page, swappTasks.DISTRIBUTION, {swappFields.N: n}))
        self.assertEqual({"error": MSG_WRONG_THRESHOLDS},
                         self.ask(page, swappTasks.SUSPICIOUS, {swappFields.of(swappFields.THRESHOLD, MORE): ""}))

        # The dictionary is not syllabified: the unit is disabled, and nothing is done when it is sent all the same.
        self.assertEqual(dict(), self.ask(page, swappTasks.DISTRIBUTION, {swappFields.UNIT: swappUnits.SYLLABLES}))

        events = swappPageFields(page).submitted("event_name", swappTasks.HOMOPHONES)
        shutil.rmtree(os.path.join(self.space, events[swappFields.DEPOSIT_FOLDER]))
        fields = self.ended(TestTailorphonRequests.place(page, self.send(events)))
        self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_READ)}, self.send(fields))

        # No dictionary is open: no action is relevant.
        self.recipe.bake({"event_name": swappTasks.HOMOPHONES}, {"Accept": "application/json"})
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
            fields = swappPageFields(page).fields_of(swappIdentifiers.FORM)
            self.assertEqual([fields[swappFields.DEPOSIT_FOLDER]], os.listdir(swappDepositSettings().space))

            # The provision of files was given the same one, and transmits it too.
            self.assertEqual(fields[swappFields.DEPOSIT_FOLDER], swappPageFields(page).hidden()["deposit_folder"])
            button = page[page.index('value="{}" data-icon="import"'.format(swappTasks.IMPORT)):]
            self.assertTrue(button[:button.index(">")].endswith(" disabled"))

            for task in (swappTasks.IMPORT, swappTasks.TAILOR_FILE):
                answered = self.press(page, task)
                self.assertEqual(0, self.asked)
                self.assertNotIn('<dialog id="progress_dialog"', answered)
                self.assertIn('<fieldset id="{}" hidden>'.format(swappIdentifiers.IMPORT_PANEL), answered)
                self.assertIn('<section id="{}" hidden>'.format(swappIdentifiers.FILES), answered)

    # -----------------------------------------------------------------------

    def test_another_dictionary_takes_the_place_of_the_one_which_was_open(self):
        """Its language is written with it, and nothing is left of the syllables."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        self.assertEqual("fra", folder.read_state().get_language())
        folder.write_syllables(syllables_of("fra",
                                            (("petit", "p-@-t-i", [[0, 1], [2, 3]]), ("petit", "p-t-i", [[0, 2]]))))

        self.open_from(self.press(page, swappTasks.OPEN), "eng")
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
                page = self.open_from(self.press(page, swappTasks.OPEN), "eng")
        self.assertIn(MSG_TOO_LARGE_DICTIONARY.format("eng.dict"), TestTailorphonRequests.said(page))
        self.assertEqual(3, page.count('<th scope="row">'))
        self.assertIn("fra.dict — what you see is saved", page)

    # -----------------------------------------------------------------------

    def test_a_file_which_is_too_large_online(self):
        """Every action whose file is too large says it, and that the Desktop version has no such limit."""
        for message in (MSG_TOO_LARGE_DICTIONARY, str(swappTooLargeFile())):
            self.assertIn("too large", message)
            self.assertIn("This limit is only online: the Desktop version of SPPAS does not have it.", message)

        with mock.patch.object(swapp_settings, "served_locally", False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.open("fra")
            limit = mock.PropertyMock(return_value=10)
            with mock.patch.object(swappDepositSettings, "file_size", limit):
                for language in ("eng", "fra"):
                    refused = self.open_from(self.press(page, swappTasks.OPEN), language)
                    self.assertIn(MSG_TOO_LARGE_DICTIONARY.format(language + ".dict"),
                                  TestTailorphonRequests.said(refused))
                    self.assertEqual(3, refused.count('<th scope="row">'))

                created = self.press(page, swappTasks.CREATE)
                events = swappPageFields(created).submitted("event_name", swappTasks.CREATE_DICTIONARY)
                events.update({swappFields.CREATE_CHOICE: swappCreatedSources.LANGUAGE,
                               swappFields.CREATE_LANGUAGE: "eng",
                               swappFields.CREATE_CODE: "gal"})
                created = self.loaded(self.show(created, events))
                self.assertIn(MSG_TOO_LARGE_DICTIONARY.format("eng.dict"), TestTailorphonRequests.said(created))

                self.assertIn(str(swappTooLargeFile()), TestTailorphonRequests.said(self.syllabify(page, "fra")))
                self.assertEqual({"error": str(swappTooLargeFile())}, self.ask(page, swappTasks.HOMOPHONES, dict()))
                for task, given in ((swappTasks.ADD_TOKEN,
                                     {swappFields.TOKEN: "pot", swappFields.of(swappFields.PRONUNCIATIONS, 1): "p-o"}),
                                    (swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "petit"})):
                    self.assertEqual({"error": str(swappTooLargeFile())}, self.change(page, task, given))

            # The dictionary stays as it was, and is changed as soon as the file is accepted.
            written = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))
            self.assertEqual(TestTailorphonRequests.rows_of(page), TestTailorphonRequests.rows_of(written))
            self.assertIn("rows", self.change(page, swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "petit"}))

    # -----------------------------------------------------------------------

    def test_a_result_which_is_too_large_online(self):
        """The file of a result which is refused for its size is said to be too large."""
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.open("fra")
            page = TestTailorphonRequests.place(page, self.ask(page, swappTasks.HOMOPHONES, dict()))
            events = swappPageFields(page).submitted("event_name", swappTasks.SAVE_RESULT)
            events[swappFields.NAME] = "homophones.csv"
            limit = mock.PropertyMock(return_value=10)
            with mock.patch.object(swappDepositSettings, "file_size", limit):
                self.assertEqual({"error": str(swappTooLargeFile())}, self.send(events))

    # -----------------------------------------------------------------------

    def test_open_a_language_without_dictionary(self):
        """It is refused in the dialog of the errors, and the page stays the same."""
        page = self.press(self.recipe.bake(dict()), swappTasks.OPEN)
        events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR)
        for language in ("xxx", "../eng", ""):
            events[swappFields.OPEN_LANGUAGE] = language
            self.assertEqual({"error": swappFailures().get_text(swappFailures.NO_REFERENCE)}, self.send(events))

    # -----------------------------------------------------------------------

    def test_import(self):
        """The menu shows the form; its button opens the window, and the file is loaded at once, and never written."""
        self.chosen = self.imported
        before = sorted(os.listdir(self.root))
        page = self.press(self.recipe.bake(dict()), swappTasks.IMPORT)
        self.assertEqual(0, self.asked)
        self.assertIn('<fieldset id="{}">'.format(swappIdentifiers.IMPORT_PANEL), page)
        self.assertIn('<section id="{}" hidden>'.format(swappIdentifiers.FILES), page)
        self.assertNotIn('<dialog id="progress_dialog"', page)
        events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR_FILE)
        self.assertEqual("", events[swappFields.IMPORT_LANGUAGE])
        events[swappFields.IMPORT_LANGUAGE] = "fra"
        page = self.show(page, events)
        self.assertEqual(1, self.asked)
        self.assertIn("Loading mine.dict", page)

        page = self.loaded(page)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn('<tr><th scope="row">chat</th><td>S-a</td></tr>', page)
        self.assertIn(self.imported + " — what you see is saved", page)
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        self.assertEqual("fra", folder.read_state().get_language())
        with open(self.imported, encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())
        self.assertEqual(sorted(before + ["mine.dump", os.path.basename(self.space)]), sorted(os.listdir(self.root)))

        # Neither a section of files is shown, nor its title.
        self.assertIn('<section id="{}" hidden>'.format(swappIdentifiers.FILES), page)
        self.assertNotIn("Add files", main_of(page))

        # Another file takes its place, and the window closed without any file changes nothing.
        self.chosen = os.path.join(self.dict, "eng.dict")
        page = self.loaded(self.import_file(page, "eng"))
        self.assertIn('<th scope="row">small</th>', page)
        self.assertEqual("eng", folder.read_state().get_language())
        self.chosen = ""
        page = self.press(page, swappTasks.IMPORT)
        self.assertEqual(2, self.asked)
        events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR_FILE)
        events[swappFields.IMPORT_LANGUAGE] = "fra"
        self.assertEqual(dict(), self.send(events))
        self.assertEqual(3, self.asked)
        self.assertEqual("eng", folder.read_state().get_language())

    # -----------------------------------------------------------------------

    def test_import_without_any_window(self):
        """The machine can't open the window: the section of the files is shown, and gives the file."""
        with mock.patch.object(cfg, "feature_installed", return_value=False):
            self.recipe = swappTailorphonResponseRecipe()
            page = self.press(self.recipe.bake(dict()), swappTasks.IMPORT)
            self.assertIn('<section id="{}">'.format(swappIdentifiers.FILES), page)
            self.assertIn('id="files_input" type="file"', page)
            self.assertIn('<fieldset id="{}">'.format(swappIdentifiers.IMPORT_PANEL), page)
            events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR_FILE)
            events[swappFields.IMPORT_LANGUAGE] = "fra"
            self.assertEqual({"error": MSG_ONE_EXPECTED}, self.send(events))
            with mock.patch.object(swappTailorphonModel, "get_given_files", return_value=[self.imported]):
                page = self.show(page, events)
            self.assertIn('<th scope="row">chat</th>', self.loaded(page))
        self.assertEqual(0, self.asked)

    # -----------------------------------------------------------------------

    def test_import_what_is_not_programmed(self):
        """It is said, no window is opened, and nothing is written."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), swappTasks.IMPORT)
        for source in (swappImportedSources.CORPUS, "", "anything"):
            events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR_FILE)
            self.assertEqual(swappImportedSources.DICTIONARY, events[swappFields.IMPORT_SOURCE])
            events[swappFields.IMPORT_SOURCE] = source
            events[swappFields.IMPORT_LANGUAGE] = "fra"
            self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_PERFORMED)}, self.send(events))
        self.assertEqual(0, self.asked)
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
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
        page = self.press(self.recipe.bake(dict()), swappTasks.IMPORT)
        events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR_FILE)
        events[swappFields.IMPORT_SOURCE] = swappImportedSources.IPA
        events[swappFields.IMPORT_LANGUAGE] = "fra"
        page = self.loaded(self.show(page, events))
        self.assertEqual("", TestTailorphonRequests.said(page))
        with open(self.chosen, encoding="utf-8") as fd:
            self.assertEqual(content, fd.read())

        fields = swappPageFields(page).fields_of(swappIdentifiers.FORM)
        return page, swappModelFolder(fields[swappFields.DEPOSIT_FOLDER])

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
        page = self.press(self.recipe.bake(dict()), swappTasks.IMPORT)
        self.assertIn('<option value="{}" disabled>'.format(swappImportedSources.IPA), page)
        events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR_FILE)
        events[swappFields.IMPORT_SOURCE] = swappImportedSources.IPA
        events[swappFields.IMPORT_LANGUAGE] = "fra"
        self.assertEqual({"error": MSG_NO_PHONEMES}, self.send(events))
        self.assertEqual(0, self.asked)

        self.write_phonemes()
        with open(self.imported, "wb") as fd:
            fd.write(b"\xff\xfe\xfa")
        page = self.press(self.recipe.bake(dict()), swappTasks.IMPORT)
        self.assertNotIn('<option value="{}" disabled>'.format(swappImportedSources.IPA), page)
        page = self.loaded(self.show(page, events))
        self.assertIn("mine.dict", TestTailorphonRequests.said(page))
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_import_for_a_new_language(self):
        """Its code is written with the dictionary, and stays when it is changed."""
        self.chosen = self.imported
        page = self.loaded(self.import_new(self.recipe.bake(dict()), "gal"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn('<th scope="row">chat</th>', page)
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        self.assertEqual(swappDictionaryState(self.imported, True, "", "gal", True).serialize(),
                         folder.read_state().serialize())

        # The code can have uppercase letters, digits and underscores, and 8 characters.
        page = self.loaded(self.import_new(page, "Gal_2026"))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(swappDictionaryState(self.imported, True, "", "Gal_2026", True).serialize(),
                         folder.read_state().serialize())
        page = self.loaded(self.import_new(page, "gal"))

        self.ask(page, swappTasks.ADD_TOKEN,
                 {swappFields.TOKEN: "vil", swappFields.of(swappFields.PRONUNCIATIONS, 1): "v i l"})
        self.assertEqual(swappDictionaryState(self.imported, False, "", "gal", True).serialize(),
                         folder.read_state().serialize())

        # Nothing is left of it in the form, the next time it is asked for.
        fields = swappPageFields(self.press(page, swappTasks.IMPORT)).submitted("event_name", swappTasks.TAILOR_FILE)
        self.assertEqual((swappLanguageChoices.SPPAS, ""),
                         (fields[swappFields.IMPORT_CHOICE], fields[swappFields.IMPORT_LANGUAGE]))
        self.assertNotIn(swappFields.IMPORT_CODE, fields)

    # -----------------------------------------------------------------------

    def test_import_without_a_language(self):
        """It is refused, and nothing is written."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), swappTasks.IMPORT)
        for language in ("", "xxx"):
            events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR_FILE)
            events[swappFields.IMPORT_LANGUAGE] = language
            self.assertEqual({"error": MSG_NO_LANGUAGE}, self.send(events))
        self.assertEqual(0, self.asked)
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_import_for_a_new_language_which_is_refused(self):
        """A code is required; it is well written, and is not the one of a language of SPPAS."""
        self.chosen = self.imported
        page = self.press(self.recipe.bake(dict()), swappTasks.IMPORT)
        for code, expected in (("", MSG_NO_CODE), ("  ", MSG_NO_CODE), ("../gal", MSG_WRONG_CODE),
                               ("gal-bzh", MSG_WRONG_CODE), ("gal bzh", MSG_WRONG_CODE), ("gàl", MSG_WRONG_CODE),
                               ("gal.", MSG_WRONG_CODE), ("gal\u0663", MSG_WRONG_CODE),
                               ("gal_20261", MSG_WRONG_CODE), ("fra", MSG_LANGUAGE_EXISTS.format("fra")),
                               (" FRA ", MSG_LANGUAGE_EXISTS.format("fra"))):
            events = swappPageFields(page).submitted("event_name", swappTasks.TAILOR_FILE)
            TestTailorphonRequests.give_new_language(events, code)
            self.assertEqual({"error": expected}, self.send(events))
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        self.assertFalse(folder.has_dictionary())

    # -----------------------------------------------------------------------

    def test_the_question_carries_a_new_language(self):
        """The dictionary which replaces the one which is not saved is written for it."""
        self.chosen = self.imported
        page, folder = self.changed()
        asked = self.import_new(page, "gal")
        self.assertIn(MSG_REPLACE, asked)
        self.assertEqual("fra", folder.read_state().get_language())
        page = self.loaded(self.reply(asked, swappAnswers.YES))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(swappDictionaryState(self.imported, True, "", "gal", True).serialize(),
                         folder.read_state().serialize())

    # -----------------------------------------------------------------------

    def create_new(self, page: str, code: str) -> str:
        """Create an empty dictionary, and return the page as it is then.

        :param page: (str) The page the menu is in
        :param code: (str) The code of its language

        """
        page = self.press(page, swappTasks.CREATE)
        events = swappPageFields(page).submitted("event_name", swappTasks.CREATE_DICTIONARY)
        self.assertEqual((swappCreatedSources.EMPTY, ""),
                         (events[swappFields.CREATE_CHOICE], events[swappFields.CREATE_CODE]))
        events[swappFields.CREATE_CODE] = code

        return self.show(page, events)

    # -----------------------------------------------------------------------

    def test_create_an_empty_dictionary(self):
        """Its progress, then its table without any row; it is not saved, and it has the code of its language."""
        asked = self.create_new(self.recipe.bake(dict()), " gal ")
        self.assertIn('<dialog id="progress_dialog"', asked)
        self.assertIn("Loading gal", asked)

        page = self.loaded(asked)
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertIn('<fieldset id="{}" hidden>'.format(swappIdentifiers.CREATE_PANEL), page)
        self.assertNotIn("Tailorphon shows a pronunciation dictionary", page)
        self.assertEqual(1, page.count("<table"))
        self.assertNotIn('<th scope="row">', page)
        filename = os.path.join(self.dict, "gal.dict")
        self.assertIn(filename + " — what you see is not saved", page)
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        self.assertEqual(swappDictionaryState(filename, False, "", "gal", False).serialize(),
                         folder.read_state().serialize())
        self.assertFalse(os.path.exists(filename))

        # Nothing is left of it in the form, the next time it is asked for: create_new() verifies it.
        # It is not saved: it is replaced only once the user has answered yes.
        asked = self.create_new(page, "bzh")
        self.assertIn(MSG_REPLACE, asked)
        self.reply(asked, swappAnswers.NO)
        self.assertEqual("gal", folder.read_state().get_language())
        page = self.loaded(self.reply(asked, swappAnswers.YES))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(swappDictionaryState(os.path.join(self.dict, "bzh.dict"), False, "", "bzh",
                                              False).serialize(), folder.read_state().serialize())

    # -----------------------------------------------------------------------

    def test_create_with_the_fillers_only(self):
        """They are the ones of the resources of SPPAS, with their pronunciations, and their file is only read."""
        page = self.press(self.recipe.bake(dict()), swappTasks.CREATE)
        events = swappPageFields(page).submitted("event_name", swappTasks.CREATE_DICTIONARY)
        events[swappFields.CREATE_CODE] = "gal"
        events[swappFields.CREATE_CHOICE] = swappCreatedSources.FILLERS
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
        page = self.press(page, swappTasks.CREATE)
        events = swappPageFields(page).submitted("event_name", swappTasks.CREATE_DICTIONARY)
        self.assertIn(swappFields.CREATE_LANGUAGE, events)
        events[swappFields.CREATE_CODE] = code
        events[swappFields.CREATE_CHOICE] = swappCreatedSources.LANGUAGE
        events[swappFields.CREATE_LANGUAGE] = language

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
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        self.assertEqual(swappDictionaryState(os.path.join(self.dict, "gal.dict"), False, "", "gal",
                                              False).serialize(), folder.read_state().serialize())
        created = folder.read_dictionary()
        self.assertEqual({"petit": "p-@-t-i|p-t-i", "r&b": "E-R"},
                         {token: created.get_pron(token) for token in created})

        # It is tailored, then saved in its own file.
        self.ask(page, swappTasks.ADD_TOKEN,
                 {swappFields.TOKEN: "chat", swappFields.of(swappFields.PRONUNCIATIONS, 1): "S a"})
        self.assertIn("what you see is saved", self.ask(page, swappTasks.SAVE, dict())["footer"])
        with open(os.path.join(self.dict, "gal.dict"), encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n" + before, fd.read())
        with open(reference, encoding="utf-8") as fd:
            self.assertEqual(before, fd.read())

    # -----------------------------------------------------------------------

    def test_create_from_a_language_in_place_of_the_open_dictionary(self):
        """The question carries the language and the code; the answer creates the dictionary."""
        page = self.loaded(self.create_new(self.recipe.bake(dict()), "bzh"))
        asked = self.create_from(page, "gal", "eng")
        self.assertIn(MSG_REPLACE, asked)
        page = self.loaded(self.reply(asked, swappAnswers.YES))
        self.assertEqual("", TestTailorphonRequests.said(page))
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        self.assertEqual("gal", folder.read_state().get_language())
        self.assertEqual(["small"], list(folder.read_dictionary()))

    # -----------------------------------------------------------------------

    def test_create_from_a_language_which_is_refused(self):
        """SPPAS has to provide its dictionary; the code is still the one of a new language."""
        page = self.recipe.bake(dict())
        for code, language, expected in (("gal", "", swappFailures().get_text(swappFailures.NO_REFERENCE)),
                                         ("gal", "../fra", swappFailures().get_text(swappFailures.NO_REFERENCE)),
                                         ("fra", "fra", MSG_LANGUAGE_EXISTS.format("fra")), ("", "fra", MSG_NO_CODE)):
            self.assertEqual(expected, html.unescape(TestTailorphonRequests.said(
                self.create_from(page, code, language))))
        self.assertFalse(os.path.exists(self.space) and len(os.listdir(self.space)) > 0)

    # -----------------------------------------------------------------------

    def test_create_from_a_dictionary_which_can_not_be_read(self):
        """It is said which one, and the form stays, with the choice, the language and the code."""
        with open(os.path.join(self.dict, "fra.dict"), "wb") as fd:
            fd.write(b"\xff\xfe\x00\xe9")
        fields = self.ended(self.create_from(self.recipe.bake(dict()), "gal", "fra"))
        fields.update({swappFields.CREATE_CODE: "gal", swappFields.CREATE_CHOICE: swappCreatedSources.LANGUAGE,
                       swappFields.CREATE_LANGUAGE: "fra"})
        page = self.recipe.bake(fields)
        self.assertIn("The dictionary fra.dict could not be loaded.", TestTailorphonRequests.said(page))
        self.assertIn('<fieldset id="{}">'.format(swappIdentifiers.CREATE_PANEL), page)
        given = swappPageFields(page).fields_of(swappIdentifiers.FORM)
        self.assertEqual(("gal", swappCreatedSources.LANGUAGE, "fra"),
                         (given[swappFields.CREATE_CODE], given[swappFields.CREATE_CHOICE],
                          given[swappFields.CREATE_LANGUAGE]))

    # -----------------------------------------------------------------------

    def test_the_fillers_are_missing(self):
        """The choice is disabled, in the page and in the form alone, and it is refused."""
        os.remove(self.fillers)
        page = self.recipe.bake({"event_bake": swappTasks.CREATE})
        disabled = '<option value="{}" disabled>'.format(swappCreatedSources.FILLERS)
        self.assertIn(disabled, page)
        self.assertIn(disabled, self.send({"event_name": swappTasks.CREATE})["form"])
        events = swappPageFields(page).submitted("event_name", swappTasks.CREATE_DICTIONARY)
        events[swappFields.CREATE_CODE] = "gal"
        events[swappFields.CREATE_CHOICE] = swappCreatedSources.FILLERS
        self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_PERFORMED)}, self.send(events))

    # -----------------------------------------------------------------------

    def test_the_created_dictionary_is_tailored_and_saved(self):
        """A token is added to it, then it is saved among the dictionaries of SPPAS, which then provides it."""
        page = self.loaded(self.create_new(self.recipe.bake(dict()), "gal"))
        answered = self.ask(page, swappTasks.ADD_TOKEN,
                            {swappFields.TOKEN: "chat", swappFields.of(swappFields.PRONUNCIATIONS, 1): "S a"})
        self.assertEqual([{"token": "chat", "after": "",
                           "rows": '<tr><th scope="row">chat</th><td>S-a</td></tr>'}], answered["rows"])

        answered = self.ask(page, swappTasks.SAVE, dict())
        self.assertIn("what you see is saved", answered["footer"])
        with open(os.path.join(self.dict, "gal.dict"), encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())
        self.assertEqual(["eng", "fra", "gal"], sorted(swappModelTailoring.get_langlist()))

    # -----------------------------------------------------------------------

    def test_the_created_dictionary_takes_the_place_of_the_open_one(self):
        """The syllables, the history and the last result of the former one go with it."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        folder.write_syllables(syllables_of("fra", (("petit", "p-t-i", [[0, 2]]),)))
        folder.write_result(swappResult(swappTasks.HOMOPHONES, dict(), list()))
        folder.write_removal(folder.read_dictionary(), swappHistory.parse([["vil", ["v-i-l"]]]))

        page = self.loaded(self.reply(self.create_new(page, "gal"), swappAnswers.YES))
        self.assertEqual("", TestTailorphonRequests.said(page))
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
        self.assertEqual(0, len(folder.read_dictionary()))
        self.assertEqual(swappSyllables().serialize(), folder.read_syllables().serialize())
        self.assertEqual(0, len(folder.read_history()))
        self.assertEqual(swappResult().serialize(), folder.read_result().serialize())

    # -----------------------------------------------------------------------

    def test_an_empty_dictionary_is_searched(self):
        """No action fails on it, and none finds anything."""
        page = self.loaded(self.create_new(self.recipe.bake(dict()), "gal"))
        for task, given in ((swappTasks.LOOK_UP, {swappFields.TOKEN: "chat"}), (swappTasks.DISTRIBUTION, dict()),
                            (swappTasks.HOMOPHONES, dict()), (swappTasks.MINIMAL_PAIRS, dict()),
                            (swappTasks.ORTHOGRAPHIC_NEIGHBORS, {swappFields.TOKEN: "chat"}), (swappTasks.SUSPICIOUS,
                                                                                               dict())):
            answered = self.ask(page, task, given)
            self.assertEqual(["dialog"], list(answered), task)
            self.assertNotIn('<th scope="row">', answered["dialog"])
        answered = self.ask(page, swappTasks.SYLLABIFY, {swappFields.RULES_LANGUAGE: "fra"})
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
        page = self.press(self.recipe.bake(dict()), swappTasks.CREATE)
        for code, expected in (("", MSG_NO_CODE), ("../gal", MSG_WRONG_CODE), ("gal_20261", MSG_WRONG_CODE),
                               (" FRA ", MSG_LANGUAGE_EXISTS.format("fra"))):
            events = swappPageFields(page).submitted("event_name", swappTasks.CREATE_DICTIONARY)
            events[swappFields.CREATE_CODE] = code
            self.assertEqual({"error": expected}, self.send(events))
        self.assertFalse(os.path.exists(self.space) and len(os.listdir(self.space)) > 0)

        # What a dictionary can't be created from yet is refused too.
        events[swappFields.CREATE_CODE] = "gal"
        events[swappFields.CREATE_CHOICE] = swappCreatedSources.TWO_LANGUAGES
        self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_PERFORMED)}, self.send(events))

    # -----------------------------------------------------------------------

    def test_a_dictionary_which_could_not_be_created(self):
        """It is said, and the form stays, with what the user gave."""
        asked = self.press(self.recipe.bake(dict()), swappTasks.CREATE)
        events = swappPageFields(asked).submitted("event_name", swappTasks.CREATE_DICTIONARY)
        events[swappFields.CREATE_CODE] = "gal"
        with mock.patch.object(swappModelFolder, "write_dictionary", side_effect=OSError):
            fields = self.ended(self.show(asked, events))
        fields[swappFields.CREATE_CODE] = "gal"
        page = self.recipe.bake(fields)
        self.assertIn("The dictionary gal could not be loaded.", TestTailorphonRequests.said(page))
        self.assertIn('<fieldset id="{}">'.format(swappIdentifiers.CREATE_PANEL), page)
        self.assertEqual("gal", swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.CREATE_CODE])
        self.assertNotIn("<table", page)

    # -----------------------------------------------------------------------

    def test_import_a_file_which_is_not_a_dictionary(self):
        """The failure is said, and the dictionary which was open still is."""
        with open(self.imported, "wb") as fd:
            fd.write(bytes(range(128, 256)))
        self.chosen = self.imported
        page = self.import_file(self.recipe.bake(dict()), "fra")
        fields = self.ended(page)
        fields[swappFields.IMPORT_LANGUAGE] = "fra"
        page = self.recipe.bake(fields)
        self.assertIn("The dictionary mine.dict could not be loaded.", TestTailorphonRequests.said(page))

        # The form stays, with the language which was given.
        self.assertIn('<fieldset id="{}">'.format(swappIdentifiers.IMPORT_PANEL), page)
        self.assertEqual("fra", swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.IMPORT_LANGUAGE])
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
        for task, field, expected in ((swappTasks.TAILOR, swappFields.OPEN_LANGUAGE, "small"),
                                      (swappTasks.TAILOR_FILE, swappFields.IMPORT_LANGUAGE, "chat")):
            page, folder = self.changed()
            self.assertIn("fra.dict — what you see is not saved", page)
            self.assertNotIn('<dialog id="{}"'.format(swappConfirmationDialog.ID), page)
            if task == swappTasks.TAILOR:
                page = self.press(page, swappTasks.OPEN)
            else:
                page = self.press(page, swappTasks.IMPORT)
            events = swappPageFields(page).submitted("event_name", task)
            events[field] = "eng"
            asked = self.show(page, events)
            self.assertIn('<dialog id="{}"'.format(swappConfirmationDialog.ID), asked)
            self.assertIn(MSG_REPLACE, asked)
            self.assertNotIn('<dialog id="progress_dialog"', asked)
            self.assertEqual(4, asked.count('<th scope="row">'))

            # The answer is no: nothing is replaced, and nothing is asked again.
            page = self.reply(asked, swappAnswers.NO)
            self.assertNotIn(MSG_REPLACE, page)
            self.assertNotIn('<dialog id="progress_dialog"', page)
            self.assertIn("fra.dict — what you see is not saved", page)
            self.assertEqual(3, len(folder.read_dictionary()))

            # The dialog is closed without an answer: another action is done, and not the one which asked.
            page = self.press(asked, swappTasks.CREATE)
            self.assertIn('<fieldset id="{}">'.format(swappIdentifiers.CREATE_PANEL), page)
            self.assertEqual(4, page.count('<th scope="row">'))

            # The answer is yes: the task is done, with the language it carried.
            page = self.loaded(self.reply(asked, swappAnswers.YES))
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

        with mock.patch("sppas.ui.swapp.app_tailorphon.model.tailorphon_tailoring.sppasDictPron", read_it):
            self.chosen = self.imported
            page = self.import_file(self.recipe.bake(dict()), "fra")
            process = swappPageFields(page).fields_of(swappIdentifiers.FORM)[PROCESS_FIELD]
            while len(swappProcess(process).read()[1]) == 0:
                time.sleep(0.01)
            for task in ("", swappTasks.IMPORT, swappTasks.TAILOR_FILE, swappTasks.OPEN):
                events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
                events["event_bake"] = task
                shown = self.recipe.bake(events)
                self.assertEqual(process, swappPageFields(shown).fields_of(swappIdentifiers.FORM)[PROCESS_FIELD])
                self.assertIn("Loading mine.dict", shown)
                self.assertNotIn("<table", shown)
            for task in (swappTasks.TAILOR_FILE, swappTasks.OPEN):
                events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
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
        page = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))
        self.assertIn(swappFailures().get_text(swappFailures.NOT_READ), TestTailorphonRequests.said(page))
        self.assertIn("Tailorphon shows a pronunciation dictionary", page)
        self.assertNotIn(swappFields.DICTIONARY, swappPageFields(page).fields_of(swappIdentifiers.FORM))

        # It is said once, and another dictionary can be opened.
        page = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))
        self.assertEqual("", TestTailorphonRequests.said(page))
        self.assertEqual(3, self.open("fra").count('<th scope="row">'))

    # -----------------------------------------------------------------------

    def test_another_dictionary_when_the_folder_of_the_session_is_gone(self):
        """There is nothing left to replace: the dictionary is opened or imported, and no question is asked."""
        self.chosen = self.imported
        for task, form, field, expected in ((swappTasks.TAILOR, swappTasks.OPEN, swappFields.OPEN_LANGUAGE, "small"),
                                            (swappTasks.TAILOR_FILE, swappTasks.IMPORT, swappFields.IMPORT_LANGUAGE,
                                             "chat")):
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
        for task, form, field in ((swappTasks.TAILOR, swappTasks.OPEN, swappFields.OPEN_LANGUAGE),
                                  (swappTasks.TAILOR_FILE, swappTasks.IMPORT, swappFields.IMPORT_LANGUAGE)):
            page, folder = self.changed()
            events = swappPageFields(self.press(page, form)).submitted("event_name", task)
            events[field] = "eng"
            with mock.patch.object(swappModelFolder, "read_state", side_effect=IOError):
                self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_READ)}, self.send(events))
            self.assertEqual(0, self.asked)
            self.assertEqual(3, len(folder.read_dictionary()))

    # -----------------------------------------------------------------------

    def save(self, page: str) -> dict:
        """Press the button to save the dictionary, and return what the page receives."""
        return self.send(swappPageFields(page).submitted("event_name", swappTasks.SAVE))

    # -----------------------------------------------------------------------

    def save_as(self, page: str, asked: dict, path: str, name: str) -> dict:
        """Press the button of the form which asks for the file of an imported dictionary, as the page sends it.

        :param page: (str) The page which shows the dictionary
        :param asked: (dict) What the page received when the user asked to save the dictionary
        :param path: (str) What the user writes as path
        :param name: (str) What the user writes as name

        """
        self.assertEqual(["form"], list(asked))
        events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
        events.update(swappPageFields(asked["form"]).submitted("event_name", swappTasks.SAVE_AS))
        events[swappFields.DICTIONARY_PATH] = path
        events[swappFields.DICTIONARY_NAME] = name

        return self.send(events)

    # -----------------------------------------------------------------------

    def answer(self, page: str, answered: dict, answer: str) -> dict:
        """Answer the question a page received, as TailorphonManager does, and return what the page receives.

        :param page: (str) The page the dialog of the question is put in
        :param answered: (dict) What the page received, among it the dialog
        :param answer: (str) Yes or no

        """
        events = swappPageFields(page + answered["dialog"]).submitted(swappFields.ANSWER, answer)
        events["event_name"] = events[swappFields.ASKING_TASK]

        return self.send(events)

    # -----------------------------------------------------------------------

    def reply(self, page: str, answer: str) -> str:
        """Answer the question a page shows, as TailorphonManager does, and return the page as it is then.

        :param page: (str) The page which holds the dialog of the question
        :param answer: (str) Yes or no

        """
        events = swappPageFields(page).submitted(swappFields.ANSWER, answer)
        events["event_name"] = events[swappFields.ASKING_TASK]

        return self.show(TestTailorphonRequests.without(page, swappConfirmationDialog.ID), events)

    # -----------------------------------------------------------------------

    def save_result(self, page: str, path: str, name: str) -> dict:
        """Press the button of the dialog of a result which saves it, and return what the server answers.

        :param page: (str) The page which holds the dialog
        :param path: (str) What the user writes as path, nothing when there is no field for it
        :param name: (str) What the user writes as name

        """
        events = swappPageFields(page).submitted("event_name", swappTasks.SAVE_RESULT)
        self.assertEqual(len(path) > 0, swappFields.PATH in events)
        if len(path) > 0:
            events[swappFields.PATH] = path
        events[swappFields.NAME] = name
        answered = self.send(events)
        if ("progress" in answered) is False:
            return answered

        self.assertEqual(["progress", "record"], sorted(answered))
        fields = dict(events)
        fields.update(self.ended(TestTailorphonRequests.place(page, answered)))
        fields[swappFields.NAME] = name
        if len(path) > 0:
            fields[swappFields.PATH] = path

        return self.send(fields)

    # -----------------------------------------------------------------------

    def test_save_a_result(self):
        """It is written with what the dialog shows, in the file the user gives; nothing is searched again."""
        page = self.open("fra")
        for task, given, expected in (
                (swappTasks.LOOK_UP, {swappFields.TOKEN: "petit"},
                 "Token;Pronunciation\npetit;p-@-t-i\npetit;p-t-i\n"),
                (swappTasks.DISTRIBUTION, {swappFields.N: "4"}, "N-gram;Occurrences\np-@-t-i;1\n"),
                (swappTasks.HOMOPHONES, dict(), "Pronunciation;Token\n"),
                (swappTasks.MINIMAL_PAIRS, dict(), PAIRS_CSV.split("\n")[0] + "\n"),
                (swappTasks.SUSPICIOUS, {"tailorphon_threshold_fewer": "0.7"},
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
        self.ask(page, swappTasks.HOMOPHONES, dict())
        self.assertEqual({"error": swappFailures().get_text(swappFailures.RESULT_NOT_SAVED)},
                         self.save_result(shown, self.root, "other.csv"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "other.csv")))

    # -----------------------------------------------------------------------

    def test_open_without_any_language(self):
        """SPPAS provides no dictionary: the action to open one is disabled, it is said why, and no form is shown."""
        why = '<p id="{}"> {} </p>'.format(swappIdentifiers.OPEN_STATE, MSG_NO_DICTIONARY)
        with mock.patch.object(swappTailorphonModel, "get_langlist", return_value=list()):
            page = self.recipe.bake(dict())
            button = page.split('value="{}"'.format(swappTasks.OPEN))[1].split(">")[0]
            self.assertIn(' disabled aria-describedby="{}"'.format(swappIdentifiers.OPEN_STATE), button)
            self.assertIn("</form> " + why, " ".join(page.split()))
            self.assertEqual(dict(), self.send({"event_name": swappTasks.OPEN}))
            page = self.recipe.bake({"event_bake": swappTasks.OPEN})
            self.assertTrue(" hidden" in page.split('id="{}"'.format(swappIdentifiers.OPEN_PANEL))[1].split(">")[0])

            # What requires a dictionary of SPPAS is disabled in the form to create one, in the page and alone.
            page = self.recipe.bake({"event_bake": swappTasks.CREATE})
            for shown in (page, self.send({"event_name": swappTasks.CREATE})["form"]):
                options = shown.split('<select id="{}"'.format(swappFields.CREATE_CHOICE))[1].split("</select>")[0]
                self.assertEqual(2, options.count(" disabled>"))

        page = self.recipe.bake(dict())
        self.assertNotIn(" disabled", page.split('value="{}"'.format(swappTasks.OPEN))[1].split(">")[0])
        self.assertNotIn(swappIdentifiers.OPEN_STATE, page)

    # -----------------------------------------------------------------------

    def test_a_result_which_cannot_be_saved(self):
        """Without a name, with the name of something else than a file, or in a folder which is not there."""
        page = self.open("fra")
        shown = TestTailorphonRequests.place(page, self.ask(page, swappTasks.HOMOPHONES, dict()))
        for name in ("", " ", ".", "..", "a/b.csv", "../b.csv"):
            self.assertEqual({"error": MSG_WRONG_FILE_NAME}, self.save_result(shown, self.root, name))
        nowhere = os.path.join(self.root, "nowhere")
        self.assertEqual({"error": MSG_NO_PATH}, self.save_result(shown, nowhere, "a.csv"))
        events = swappPageFields(shown).submitted("event_name", swappTasks.SAVE_RESULT)
        events[swappFields.NAME] = "a.csv"
        self.assertEqual({"error": MSG_NO_PATH}, self.send(events))
        with mock.patch.object(swappModelConsultation, "export_result", side_effect=OSError):
            self.assertEqual({"error": swappFailures().get_text(swappFailures.RESULT_NOT_SAVED)},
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
        with mock.patch.object(swappMinimalPairsSearch, "LOCAL_LIMIT", 1):
            shown = TestTailorphonRequests.place(page, self.ask(page, swappTasks.MINIMAL_PAIRS, dict()))
            events = swappPageFields(shown).submitted("event_name", swappTasks.SAVE_RESULT)
            events.update({swappFields.PATH: self.root, swappFields.NAME: "first.csv"})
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
                self.assertEqual({"error": swappFailures().get_text(swappFailures.RESULT_NOT_SAVED)},
                                 self.save_result(shown, self.root, "fourth.csv"))

    # -----------------------------------------------------------------------

    def ask_for_page(self, page: str, answered: dict) -> str:
        """Ask for the whole page the server says to, as TailorphonManager does, and return it, signed by WhakerPy.

        :param page: (str) The page the action is in
        :param answered: (dict) What the server answered, among it what is sent to ask for the page

        """
        self.assertEqual(["page"], list(answered))
        events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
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
            shown = TestTailorphonRequests.place(page, self.ask(page, swappTasks.MINIMAL_PAIRS, dict()))
            saved = [self.ask_for_page(shown, self.save_result(shown, "", "kept.csv"))]
            with mock.patch.object(swappMinimalPairsSearch, "ONLINE_LIMIT", 1):
                shown = TestTailorphonRequests.place(page, self.ask(page, swappTasks.MINIMAL_PAIRS, dict()))
                saved.append(self.ask_for_page(shown, self.save_result(shown, "", "counted.csv")))
                for one, name, table in zip(saved, ("kept.csv", "counted.csv"), (True, False)):
                    said = TestTailorphonRequests.said(one, "info_dialog")
                    self.assertNotIn(self.root, said)
                    self.assertIn(' download="{}"'.format(name), said)
                    self.assertEqual(PAIRS_CSV.encode("utf-8"), self.download(one))
                    self.assertEqual("", TestTailorphonRequests.said(one))

                    # The dialog of the result stays, and the result can be saved again.
                    result = TestTailorphonRequests.said(one, swappResultDialog.ID)
                    self.assertEqual(table, "<table" in result)
                    self.assertEqual(swappTasks.MINIMAL_PAIRS, swappPageFields(one).hidden()[swappFields.RESULT_TASK])
                    self.assertNotIn(swappFields.WRITTEN_FILE, swappPageFields(one).hidden())
                again = self.save_result(one, "", "again.csv")
                self.assertEqual(PAIRS_CSV.encode("utf-8"), self.download(self.ask_for_page(one, again)))

                # Another action found something since then: the page which is asked for again does not show it.
                events = swappPageFields(shown).fields_of(swappIdentifiers.FORM)
                events.update(again["page"])
                self.ask(page, swappTasks.HOMOPHONES, dict())
                asked = self.recipe.bake(events)
                self.assertEqual("", TestTailorphonRequests.said(asked))
                self.assertNotIn('<dialog id="{}"'.format(swappResultDialog.ID), asked)
                shown = TestTailorphonRequests.place(page, self.ask(page, swappTasks.MINIMAL_PAIRS, dict()))

                # The name of a file of the session is refused.
                self.assertEqual({"error": swappFailures().get_text(swappFailures.RESULT_NOT_SAVED)},
                                 self.save_result(shown, "", "result.json"))

                with mock.patch.object(swappModelFolder, "accepts_size", return_value=False):
                    answered = self.ask(page, swappTasks.MINIMAL_PAIRS, dict())
                    self.assertIn(swappFailures().get_text(swappFailures.TOO_MANY_PAIRS), answered["dialog"])
                    self.assertIn('value="{}" disabled'.format(swappTasks.SAVE_RESULT), answered["dialog"])
                    self.assertEqual({"error": swappFailures().get_text(swappFailures.TOO_MANY_PAIRS)},
                                     self.save_result(shown, "", "large.csv"))

            size = swappDepositSettings().file_size
            self.assertTrue(swappModelFolder("").accepts_size(size))
            self.assertFalse(swappModelFolder("").accepts_size(size + 1))
        self.assertTrue(swappModelFolder("").accepts_size(size + 1))

    # -----------------------------------------------------------------------

    def test_save_an_imported_dictionary(self):
        """Its file is asked for the first time only, and the one it was imported from stays the same."""
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        self.change(page, swappTasks.ADD_TOKEN,
                    {swappFields.TOKEN: "pot", swappFields.of(swappFields.PRONUNCIATIONS, 1): "p O"})
        self.assertIn("mine.dict — what you see is not saved",
                      self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM)))

        written = os.path.join(self.root, "ours.dict")
        answered = self.save_as(page, self.save(page), self.root, "ours.dict")
        self.assertEqual(["dialog", "footer"], sorted(answered))
        self.assertTrue(answered["dialog"].strip().startswith('<dialog id="info_dialog"'))
        self.assertIn(html.escape(written), answered["dialog"])
        self.assertNotIn("<a ", answered["dialog"])
        self.assertIn(written + " — what you see is saved", answered["footer"])
        with open(written, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\npot [pot] p O\n", fd.read())
        page = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))
        self.assertIn(written + " — what you see is saved", page)

        # The next times, it is written in this file, and nothing is asked.
        self.change(page, swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "chat"})
        answered = self.save(page)
        self.assertEqual(["dialog", "footer"], sorted(answered))
        with open(written, "r", encoding="utf-8") as fd:
            self.assertEqual("pot [pot] p O\n", fd.read())
        with open(self.imported, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())
        page = self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM))

        # Locally, there is no link: a page which names a written file says nothing of it.
        events = swappPageFields(page).fields_of(swappIdentifiers.FORM)
        events[swappFields.WRITTEN_FILE] = "mine.dict"
        self.assertEqual("", TestTailorphonRequests.said(self.recipe.bake(events), "info_dialog"))

        # Nothing is asked before another dictionary takes its place.
        self.assertIn('<th scope="row">small</th>', self.open_from(self.press(page, swappTasks.OPEN), "eng"))

    # -----------------------------------------------------------------------

    def test_the_file_of_an_imported_dictionary_which_is_refused(self):
        """No file is replaced, the imported one neither; the user can give another name."""
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        asked = self.save(page)
        for name in ("", " ", ".", "..", "a/b.dict", "../b.dict"):
            self.assertEqual({"error": MSG_WRONG_FILE_NAME}, self.save_as(page, asked, self.root, name))
        for path in ("", os.path.join(self.root, "nowhere")):
            self.assertEqual({"error": MSG_NO_PATH}, self.save_as(page, asked, path, "a.dict"))
        self.assertEqual({"error": MSG_FILE_EXISTS.format("mine.dict")},
                         self.save_as(page, asked, self.root, "mine.dict"))
        with mock.patch.object(swappModelSaving, "save_as", side_effect=swappExistingFile("a.dict")):
            self.assertEqual({"error": MSG_FILE_EXISTS.format("a.dict")},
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
        fields = swappPageFields(page).fields_of(swappIdentifiers.FORM)
        saving = swappModelSaving(swappModelFolder(fields[swappFields.DEPOSIT_FOLDER]))
        with self.assertRaises(IOError):
            saving.save()
        with self.assertRaises(FileExistsError):
            saving.save_as(self.root, "mine.dict")
        with open(self.imported, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())

    # -----------------------------------------------------------------------

    def test_save_a_dictionary_of_sppas(self):
        """The user is asked first; it is replaced once they answered yes, and only then."""
        reference = os.path.join(self.dict, "fra.dict")
        with open(reference, "r", encoding="utf-8") as fd:
            former = fd.read()
        page = self.open("fra")
        self.change(page, swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "petit"})

        asked = self.save(page)
        self.assertEqual(["dialog"], list(asked))
        self.assertIn(html.escape(MSG_REPLACE_REFERENCE.format("fra.dict")), asked["dialog"])
        self.assertEqual(dict(), self.answer(page, asked, swappAnswers.NO))
        with open(reference, "r", encoding="utf-8") as fd:
            self.assertEqual(former, fd.read())
        self.assertIn("fra.dict — what you see is not saved",
                      self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM)))

        answered = self.answer(page, self.save(page), swappAnswers.YES)
        self.assertEqual(["dialog", "footer"], sorted(answered))
        self.assertIn(html.escape(reference), answered["dialog"])
        self.assertIn("fra.dict — what you see is saved", answered["footer"])
        with open(reference, "r", encoding="utf-8") as fd:
            self.assertEqual("r&b [r&b] E R\n", fd.read())

        # It is the one which is opened then, and saving it again asks again.
        self.assertEqual(1, self.open("fra").count('<th scope="row">'))
        self.assertIn(html.escape(MSG_REPLACE_REFERENCE.format("fra.dict")), self.save(page)["dialog"])

        # An imported file can be the one of a dictionary of SPPAS: it is not replaced either.
        self.chosen = os.path.join(self.dict, "eng.dict")
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        self.assertEqual({"error": MSG_FILE_EXISTS.format("eng.dict")},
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
            folder = swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER]
            for task, given, expected in (
                    (swappTasks.REMOVE_TOKEN, {swappFields.TOKEN: "petit"}, "r&b [r&b] E R\n"),
                    (swappTasks.ADD_PRONUNCIATION, {swappFields.TOKEN: "r&b", swappFields.PRONUNCIATION: "E-r"},
                     "r&b [r&b] E R\nr&b(2) [r&b] E r\n")):
                self.change(page, task, given)
                shown = self.ask_for_page(page, self.save(page))
                said = TestTailorphonRequests.said(shown, "info_dialog")
                self.assertNotIn(self.root, said)
                self.assertIn(' download="fra.dict"', said)
                self.assertIn("fra.dict — what you see is saved", shown)
                self.assertNotIn('<dialog id="{}"'.format(swappResultDialog.ID), shown)
                self.assertEqual(expected.encode("utf-8"), self.download(shown))

                # It is said once.
                shown = self.recipe.bake(swappPageFields(shown).fields_of(swappIdentifiers.FORM))
                self.assertEqual("", TestTailorphonRequests.said(shown, "info_dialog"))

            # The syllables the table shows are still there.
            shown = self.syllabify(page, "fra")
            shown = self.ask_for_page(shown, self.save(shown))
            self.assertEqual(5, shown.count('<th scope="col">'))

            # The dictionary of the session is another file.
            self.assertTrue(swappModelFolder(folder).has_dictionary())
            self.assertIn("fra.dict — what you see is saved",
                          self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM)))
        with open(reference, "r", encoding="utf-8") as fd:
            self.assertEqual(former, fd.read())

    # -----------------------------------------------------------------------

    def test_a_dictionary_which_is_not_saved(self):
        """It is said, and what the user sees is still not saved; without a dictionary, nothing is done."""
        self.chosen = self.imported
        page = self.loaded(self.import_file(self.recipe.bake(dict()), "fra"))
        self.change(page, swappTasks.ADD_TOKEN,
                    {swappFields.TOKEN: "pot", swappFields.of(swappFields.PRONUNCIATIONS, 1): "p O"})
        with mock.patch.object(sppasDictPron, "save_as_ascii", return_value=False):
            self.assertEqual({"error": swappFailures().get_text(swappFailures.NOT_SAVED)},
                             self.save_as(page, self.save(page), self.root, "ours.dict"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "ours.dict")))
        with open(self.imported, "r", encoding="utf-8") as fd:
            self.assertEqual("chat [chat] S a\n", fd.read())
        self.assertIn("mine.dict — what you see is not saved",
                      self.recipe.bake(swappPageFields(page).fields_of(swappIdentifiers.FORM)))

        events = swappPageFields(self.recipe.bake(dict())).fields_of(swappIdentifiers.FORM)
        for task in (swappTasks.SAVE, swappTasks.SAVE_AS):
            events["event_name"] = task
            self.assertEqual(dict(), self.send(events))

    # -----------------------------------------------------------------------

    def test_a_file_for_the_user(self):
        """It is put in the folder of the session under its name, unless it is the one of a file of the session."""
        page = self.open("fra")
        folder = swappModelFolder(swappPageFields(page).fields_of(swappIdentifiers.FORM)[swappFields.DEPOSIT_FOLDER])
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
            page = self.press(page, swappTasks.IMPORT)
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
