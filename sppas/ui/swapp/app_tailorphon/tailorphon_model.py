"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The model of the Tailorphon application.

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
import logging

from sppas.core.coreutils import sppasIOError

from sppas.ui.swapp.services.files import swappFilesManager
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from .models.action import swappAction
from .models.action_names import action_names
from .models.actions import tailorphon_actions
from .models.consultation_model import swappConsultationModel
from .models.corpus_model import swappCorpusModel
from .models.folder_model import swappFolderModel
from .models.loading_model import swappLoadingModel
from .models.modification_model import swappModificationModel
from .models.provision_model import swappProvisionModel
from .models.rules_model import swappRulesModel
from .models.saving_model import swappSavingModel
from .models.search_model import swappSearchModel
from .models.suggestion_model import swappSuggestionModel
from .models.verification_model import swappVerificationModel
from .tailorphon_exc import swappRefusedAction

# ---------------------------------------------------------------------------


class swappTailorphonModel:
    """The classes of the model of Tailorphon, for the controllers.

    It creates the classes of the package models, which share the access to the
    folder of the session, and gives each one to the controllers:

        - swappProvisionModel: the files exchanged with the user;
        - swappFolderModel: the files of the session;
        - swappLoadingModel: open, import or create a dictionary;
        - swappConsultationModel: look up, extract, count and syllabify;
        - swappSearchModel: the searches, named by their task;
        - swappModificationModel: the changes of the dictionary;
        - swappVerificationModel: the suspicious pronunciations;
        - swappSuggestionModel: not available yet;
        - swappRulesModel: not available yet;
        - swappCorpusModel: not available yet;
        - swappSavingModel: the dictionary is saved or exported, and its lexicon created.

    It repeats none of their operations: its own ones require several classes. It says,
    for example, which actions are available: a dictionary has to be open to be saved,
    and a token can be restored only if one was removed.

    An instance is created for each request.

    """

    def __init__(self, manager: swappFilesManager, folder: str):
        """Create the model of Tailorphon.

        :param manager: (swappFilesManager) What the response holds of the provision of files
        :param folder: (str) The name of the folder of the session, without its path, empty when there is none yet
        :raises: sppasTypeError: The given manager is not a swappFilesManager, or the folder is not a string

        """
        self.__provision = swappProvisionModel(manager)
        self.__provision.set_deposit_folder(folder)

        # A single access to the folder is shared: the dictionary is read only once, whatever the number
        # of classes which need it.
        self.__folder = swappFolderModel(folder)
        self.__loading = swappLoadingModel(self.__folder)
        self.__consultation = swappConsultationModel(self.__folder)
        self.__modification = swappModificationModel(self.__folder)
        self.__verification = swappVerificationModel(self.__folder)
        self.__search = swappSearchModel(self.__folder, self.__consultation, self.__verification)
        self.__suggestion = swappSuggestionModel()
        self.__rules = swappRulesModel()
        self.__corpus = swappCorpusModel()
        self.__saving = swappSavingModel(self.__folder)

    # -----------------------------------------------------------------------

    def get_provision(self) -> swappProvisionModel:
        """Return the access to the provision of files (swappProvisionModel)."""
        return self.__provision

    # -----------------------------------------------------------------------

    def get_folder(self) -> swappFolderModel:
        """Return the access to the files of the session (swappFolderModel)."""
        return self.__folder

    # -----------------------------------------------------------------------

    def get_loading(self) -> swappLoadingModel:
        """Return the loading of a dictionary (swappLoadingModel)."""
        return self.__loading

    # -----------------------------------------------------------------------

    def get_consultation(self) -> swappConsultationModel:
        """Return the domain Consultation (swappConsultationModel)."""
        return self.__consultation

    # -----------------------------------------------------------------------

    def get_search(self) -> swappSearchModel:
        """Return the searches (swappSearchModel)."""
        return self.__search

    # -----------------------------------------------------------------------

    def get_modification(self) -> swappModificationModel:
        """Return the domain Modification (swappModificationModel)."""
        return self.__modification

    # -----------------------------------------------------------------------

    def get_verification(self) -> swappVerificationModel:
        """Return the domain Verification (swappVerificationModel)."""
        return self.__verification

    # -----------------------------------------------------------------------

    def get_suggestion(self) -> swappSuggestionModel:
        """Return the domain Suggestion (swappSuggestionModel)."""
        return self.__suggestion

    # -----------------------------------------------------------------------

    def get_rules(self) -> swappRulesModel:
        """Return the domain Phonological rules (swappRulesModel)."""
        return self.__rules

    # -----------------------------------------------------------------------

    def get_corpus(self) -> swappCorpusModel:
        """Return the domain Corpus (swappCorpusModel)."""
        return self.__corpus

    # -----------------------------------------------------------------------

    def get_saving(self) -> swappSavingModel:
        """Return the domain Saving (swappSavingModel)."""
        return self.__saving

    # -----------------------------------------------------------------------

    def make_folder(self) -> str:
        """Ask for the folder of the session, when there is none yet, and give it to the provision of files.

        :raises: swappRefusedAction: The folder can't be made, or every one is taken
        :return: (str) The name of the folder, without its path

        """
        try:
            _folder = self.__folder.make()
        except OSError as e:
            logging.error("The folder of the session could not be made: {}".format(e))
            raise swappRefusedAction("no_folder")

        if len(_folder) == 0:
            raise swappRefusedAction("every_folder_taken")

        # The files the user sends have to be stored in the same folder.
        self.__provision.set_deposit_folder(_folder)

        return _folder

    # -----------------------------------------------------------------------

    def find_folder(self) -> str:
        """Find the folder of the session the user left, and give it to the provision of files.

        :return: (str) The name of the folder, without its path, empty when there is none

        """
        # The user asked for nothing: if it can't be read, the page is shown as it is at first.
        try:
            _folder = self.__folder.find()
        except OSError as e:
            logging.error("The folder of the last session could not be found: {}".format(e))
            return ""

        self.__provision.set_deposit_folder(_folder)

        return _folder

    # -----------------------------------------------------------------------

    def get_resources(self) -> dict:
        """Return what SPPAS and this machine provide to open, import or create a dictionary.

        :return: (dict) The languages, and whether there are fillers, phonemes, and a window to choose a file

        """
        return {
            "languages": self.__loading.get_langlist(),
            "fillers": len(self.__loading.get_source_file("fillers")) > 0,
            "phonemes": len(self.__consultation.get_phonemes()) > 0,
            "file_chooser": self.__provision.has_file_chooser()
        }

    # -----------------------------------------------------------------------

    def is_available(self, action: swappAction, is_open: bool) -> bool:
        """Return True if the treatment of an action is written, and if everything it requires is available.

        :param action: (swappAction) The action
        :param is_open: (bool) A dictionary is open
        :return: (bool)

        """
        if len(action.get_kind()) == 0:
            return False

        for _name in action.get_requirements():
            if self.__has(_name, is_open) is False:
                return False

        return True

    # -----------------------------------------------------------------------

    def get_relevant_tasks(self, is_open: bool) -> list:
        """Return the names of the actions which have a button, and which are available.

        :param is_open: (bool) A dictionary is open
        :return: (list of str)

        """
        _tasks = list()
        for _action in tailorphon_actions.get_all():
            _has_button = len(_action.get_group()) > 0
            if _has_button is True and self.is_available(_action, is_open) is True:
                _tasks.append(_action.get_name())

        return _tasks

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __has(self, name: str, is_open: bool) -> bool:
        """Return True if one of the things an action requires is available.

        :param name: (str) What is required, one of the names of action_names
        :param is_open: (bool) A dictionary is open
        :return: (bool)

        """
        if name == action_names.dictionary:
            return is_open

        if name == action_names.local_server:
            return swapp_settings.served_locally

        if name == action_names.reference:
            return len(self.__loading.get_langlist()) > 0

        if name == action_names.syllabifier:
            return self.__consultation.can_syllabify()

        return self.__has_removed_token()

    # -----------------------------------------------------------------------

    def __has_removed_token(self) -> bool:
        """Return True if the history holds at least one removed token (bool)."""
        try:
            return len(self.__folder.read_history()) > 0
        # If the history can't be read, only the restoration is not available: the page is shown.
        except sppasIOError as e:
            logging.error("The history of the dictionary could not be read: {}".format(e))

        return False
