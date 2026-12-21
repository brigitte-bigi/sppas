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

import unittest
from unittest import mock

from whakerpy.htmlmaker import HTMLTree

from sppas.core.coreutils import sppasTypeError
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.swapp_core.swapps import WEB_APPLICATIONS
from sppas.ui.swapp.swapp_base.swapp_head import swappHeadNode
from sppas.ui.swapp.swapp_base.swapp_provision import swappBaseProvision
from sppas.ui.swapp.services.files import swappFilesManager
from sppas.ui.swapp.app_tailorphon import swappTailorphonWebData
from sppas.ui.swapp.app_tailorphon import swappTailorphonResponseRecipe
from sppas.ui.swapp.app_tailorphon.tailorphon_record import swappTailorphonRecord
from sppas.ui.swapp.app_tailorphon.tailorphon_view import swappTailorphonView
from sppas.ui.swapp.app_tailorphon.tailorphon_controller import swappTailorphonController
from sppas.ui.swapp.app_tailorphon.tailorphon_model import swappTailorphonModel
from sppas.ui.swapp.app_tailorphon.tailorphon_provision import swappModelProvision
from sppas.ui.swapp.app_tailorphon.tailorphon_folder import swappModelFolder
from sppas.ui.swapp.app_tailorphon.tailorphon_tailoring import swappModelTailoring
from sppas.ui.swapp.app_tailorphon.tailorphon_creation import swappModelCreation
from sppas.ui.swapp.app_tailorphon.tailorphon_consultation import swappModelConsultation
from sppas.ui.swapp.app_tailorphon.tailorphon_modification import swappModelModification
from sppas.ui.swapp.app_tailorphon.tailorphon_modification import swappHistory
from sppas.ui.swapp.app_tailorphon.tailorphon_verification import swappModelVerification
from sppas.ui.swapp.app_tailorphon.tailorphon_suggestion import swappModelSuggestion
from sppas.ui.swapp.app_tailorphon.tailorphon_rules import swappModelRules
from sppas.ui.swapp.app_tailorphon.tailorphon_rules import swappPhonologicalRule
from sppas.ui.swapp.app_tailorphon.tailorphon_corpus import swappModelCorpus
from sppas.ui.swapp.app_tailorphon.tailorphon_saving import swappModelSaving
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappTailorphonMenu
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappOpenDictionaryPanel
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappLoadingPanel
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappCriteriaSection
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappCriterionLine
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappActionForm
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappPronunciationField
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappResultTable
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappColumnChooser
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import swappDictionaryFooter
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_FORM
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_FILES
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_CRITERIA
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_OPEN_CHOICE
from sppas.ui.swapp.app_tailorphon.tailorphon_panels import ID_OPEN_LANGUAGE
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_OPEN
from sppas.ui.swapp.app_tailorphon.tailorphon_record import TASK_EXPORT

from tests.swapp.page_requests import main_of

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
        """The menu, the action to open a dictionary hidden, the files hidden, the text, the criteria hidden."""
        recipe = swappTailorphonResponseRecipe()
        for events, fieldset in ((dict(), "<fieldset hidden>"), ({"event_bake": TASK_OPEN}, "<fieldset>")):
            main = main_of(recipe.bake(events))
            positions = (
                main.find('<section aria-label="Menu of Tailorphon">'),
                main.find(fieldset),
                main.find('<section id="{}" hidden>'.format(ID_FILES)),
                main.find('<section id="files_deposit"'),
                main.find("Tailorphon shows a pronunciation dictionary"),
                main.find('<section id="{}" hidden>'.format(ID_CRITERIA))
            )
            for position in positions:
                self.assertGreaterEqual(position, 0)
            self.assertEqual(sorted(positions), list(positions))

# ---------------------------------------------------------------------------


class TestModelProvision(unittest.TestCase):
    """The access of Tailorphon to the provision of files."""

    def test_it_is_the_access_of_any_app(self):
        """It derives from the base class of swapp, which is tested on its own."""
        self.assertTrue(issubclass(swappModelProvision, swappBaseProvision))

# ---------------------------------------------------------------------------


class TestTailorphonModel(unittest.TestCase):
    """The classes of the model whose treatments are not written yet."""

    def test_the_folder_of_the_session(self):
        """Nothing of it is read or written yet."""
        folder = swappModelFolder("folder")
        operations = (
            (folder.read_dictionary, ()),
            (folder.write_dictionary, (None,)),
            (folder.read_syllables, ()),
            (folder.write_syllables, (None,)),
            (folder.read_history, ()),
            (folder.write_removal, (None, None)),
            (folder.read_rules, ()),
            (folder.write_rules, (None,))
        )
        for operation, arguments in operations:
            with self.assertRaises(NotImplementedError):
                operation(*arguments)

    # -----------------------------------------------------------------------

    def test_the_domains(self):
        """No treatment of a functional domain is written yet."""
        tailoring = swappModelTailoring()
        creation = swappModelCreation()
        consultation = swappModelConsultation()
        modification = swappModelModification()
        verification = swappModelVerification()
        suggestion = swappModelSuggestion()
        rules = swappModelRules()
        corpus = swappModelCorpus()
        saving = swappModelSaving()
        operations = (
            (tailoring.tailor, ("fra", None)),
            (creation.create, ("fra", None, None)),
            (consultation.look_up, ("token",)),
            (consultation.extract, (None,)),
            (consultation.export_tokens, (None,)),
            (consultation.syllabify, ()),
            (consultation.distribution, (2, None)),
            (consultation.export_distribution, (None,)),
            (consultation.homophones, ()),
            (consultation.minimal_pairs, ()),
            (consultation.orthographic_neighbors, ("token",)),
            (consultation.pronunciation_neighbors, ("token",)),
            (consultation.rewrite, (None,)),
            (consultation.export_table, (None,)),
            (modification.add_token, ("token", None)),
            (modification.remove_token, ("token",)),
            (modification.remove_tokens, (None,)),
            (modification.add_pronunciation, ("token", None)),
            (modification.change_pronunciation, ("token", None, None)),
            (modification.remove_pronunciation, ("token", None)),
            (modification.remove_pronunciations, (None,)),
            (modification.restore, ("token",)),
            (verification.suspicious, (None,)),
            (verification.words_without_pronunciation, ()),
            (suggestion.suggest, ("token",)),
            (suggestion.add_token, ("token", None)),
            (rules.write_rule, (None,)),
            (rules.apply_rules, ()),
            (corpus.missing_tokens, (None,)),
            (corpus.faked_spellings, (None,)),
            (corpus.add_faked_spellings, (None, None)),
            (corpus.chosen_variants, (None,)),
            (corpus.frequencies, (None,)),
            (saving.save, (True, True)),
            (saving.to_ipa, ()),
            (saving.lexicon, ())
        )
        for operation, arguments in operations:
            with self.assertRaises(NotImplementedError):
                operation(*arguments)

    # -----------------------------------------------------------------------

    def test_the_languages(self):
        """The languages SPPAS provides a dictionary for: a list of codes, empty before the Setup app."""
        languages = swappModelTailoring.languages()
        self.assertIsInstance(languages, list)
        for code in languages:
            self.assertIsInstance(code, str)

        model = swappTailorphonModel("", swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier))
        self.assertEqual(languages, model.languages())

    # -----------------------------------------------------------------------

    def test_the_classes_of_the_data(self):
        """Nothing is put in the history yet; the content of a rule is not designed."""
        history = swappHistory()
        with self.assertRaises(NotImplementedError):
            history.put("token", None)
        with self.assertRaises(NotImplementedError):
            history.take("token")

        self.assertEqual(dict(), vars(swappPhonologicalRule()))

    # -----------------------------------------------------------------------

    def test_the_facade(self):
        """It refuses what is not a manager; it delegates each treatment to its domain."""
        with self.assertRaises(sppasTypeError):
            swappTailorphonModel("folder", "manager")

        model = swappTailorphonModel("folder", swappFilesManager(HTMLTree("test_tailorphon").body_main.identifier))
        operations = (
            (model.tailor, ("fra", None)),
            (model.create, ("fra", None, None)),
            (model.look_up, ("token",)),
            (model.extract, (None,)),
            (model.export_tokens, (None,)),
            (model.syllabify, ()),
            (model.distribution, (2, None)),
            (model.export_distribution, (None,)),
            (model.homophones, ()),
            (model.minimal_pairs, ()),
            (model.orthographic_neighbors, ("token",)),
            (model.pronunciation_neighbors, ("token",)),
            (model.rewrite, (None,)),
            (model.export_table, (None,)),
            (model.add_token, ("token", None)),
            (model.remove_token, ("token",)),
            (model.remove_tokens, (None,)),
            (model.add_pronunciation, ("token", None)),
            (model.change_pronunciation, ("token", None, None)),
            (model.remove_pronunciation, ("token", None)),
            (model.remove_pronunciations, (None,)),
            (model.restore, ("token",)),
            (model.suspicious, (None,)),
            (model.words_without_pronunciation, ()),
            (model.suggest, ("token",)),
            (model.add_token_with_kept_pronunciations, ("token", None)),
            (model.write_rule, (None,)),
            (model.apply_rules, ()),
            (model.missing_tokens, (None,)),
            (model.faked_spellings, (None,)),
            (model.add_faked_spellings, (None, None)),
            (model.chosen_variants, (None,)),
            (model.frequencies, (None,)),
            (model.save, (True, True)),
            (model.to_ipa, ()),
            (model.lexicon, ())
        )
        for operation, arguments in operations:
            with self.assertRaises(NotImplementedError):
                operation(*arguments)

# ---------------------------------------------------------------------------


class TestTailorphonRecord(unittest.TestCase):
    """What one request holds."""

    def test_a_new_record_holds_nothing(self):
        """No folder, no task, no process."""
        record = swappTailorphonRecord()
        self.assertEqual("", record.get_folder())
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

    def test_what_the_page_is_to_transmit_is_not_written_yet(self):
        """It is not serialized."""
        record = swappTailorphonRecord()
        with self.assertRaises(NotImplementedError):
            record.serialize()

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
        """The parts the page shows once a dictionary is open are not built yet."""
        parent = self.tree.body_main.identifier
        for part in (swappLoadingPanel, swappCriterionLine, swappActionForm, swappPronunciationField,
                     swappResultTable, swappColumnChooser):
            with self.assertRaises(NotImplementedError):
                part(parent)

    # -----------------------------------------------------------------------

    def test_the_menu(self):
        """A section with two actions, to open a dictionary and to export it; one not relevant is disabled."""
        button = '<button class="menuitem" type="submit" name="event_bake" value="{}"{}>'
        menu = swappTailorphonMenu(self.tree.body_main.identifier, [TASK_OPEN]).serialize()
        self.assertTrue(menu.strip().startswith('<section aria-label="Menu of Tailorphon">'))
        self.assertIn('<form id="{}" method="post">'.format(ID_FORM), menu)
        self.assertEqual(2, menu.count("<button"))
        self.assertIn(button.format(TASK_OPEN, ""), menu)
        self.assertIn(button.format(TASK_EXPORT, " disabled"), menu)

        menu = swappTailorphonMenu(self.tree.body_main.identifier, [TASK_OPEN, TASK_EXPORT]).serialize()
        self.assertIn(button.format(TASK_EXPORT, ""), menu)

    # -----------------------------------------------------------------------

    def test_the_action_to_open_a_dictionary(self):
        """One choice, the languages given, and the button; every field belongs to the form."""
        panel = swappOpenDictionaryPanel(self.tree.body_main.identifier, ["eng", "fra"], True).serialize()
        self.assertTrue(panel.strip().startswith("<fieldset>"))
        self.assertIn('<label for="{}">'.format(ID_OPEN_CHOICE), panel)
        self.assertIn('<label for="{}">'.format(ID_OPEN_LANGUAGE), panel)
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(ID_OPEN_CHOICE, ID_FORM), panel)
        self.assertIn('<select id="{0}" name="{0}" form="{1}">'.format(ID_OPEN_LANGUAGE, ID_FORM), panel)
        self.assertIn('<optgroup label="A new dictionary">', panel)
        self.assertIn('<option value="eng">', panel)
        self.assertIn('<option value="fra">', panel)
        self.assertIn('<button type="submit" form="{}">'.format(ID_FORM), panel)

        # No language at all, until the Setup app of SPPAS has been run.
        panel = swappOpenDictionaryPanel(self.tree.body_main.identifier, list(), True).serialize()
        self.assertNotIn("<option value=", panel)

        # Hidden until the user asks for it with the menu.
        panel = swappOpenDictionaryPanel(self.tree.body_main.identifier, list(), False).serialize()
        self.assertTrue(panel.strip().startswith("<fieldset hidden>"))

    # -----------------------------------------------------------------------

    def test_the_criteria_and_the_footer(self):
        """The section of the criteria is hidden and empty; the footer says nothing yet."""
        section = swappCriteriaSection(self.tree.body_main.identifier)
        self.assertEqual(0, section.children_size())
        self.assertIn('<section id="{}" hidden>'.format(ID_CRITERIA), section.serialize())

        footer = swappDictionaryFooter(self.tree.body_footer.identifier)
        self.assertEqual(0, footer.children_size())

    # -----------------------------------------------------------------------

    def test_the_controller(self):
        """It refuses a wrong manager or view; what it reads and says is not written."""
        manager = swappFilesManager(self.tree.body_main.identifier)
        with self.assertRaises(sppasTypeError):
            swappTailorphonController("manager", self.view)
        with self.assertRaises(sppasTypeError):
            swappTailorphonController(manager, "view")

        controller = swappTailorphonController(manager, self.view)
        controller.handle({"event_bake": "anything"})
        controller.populate_view()
        with self.assertRaises(NotImplementedError):
            controller.is_loading()

        # No folder of the session, so no dictionary: only the action to open one.
        self.assertEqual([TASK_OPEN], controller.relevant_actions())


if __name__ == "__main__":
    unittest.main()
