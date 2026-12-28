"""
:filename: sppas.ui.swapp.app_tailorphon.controllers.loading_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The actions which load a dictionary.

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
import os
import re

from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_exc import swappRefusedFile

from .base_controller import swappBaseController

# ---------------------------------------------------------------------------


class swappLoadingController(swappBaseController):
    """Import a dictionary, open one of SPPAS, or create a new one.

    These three actions replace the open dictionary. They all follow the same
    steps:

        - verify what the user gave: a language, the code of a new one, a file;
        - if the open dictionary has unsaved changes, ask the user first: the same
          task is then received again, with the answer;
        - get the folder of the session, if there is none yet;
        - put in the record the long process which loads the dictionary.

    Everything in the page depends on the dictionary: once it is loaded, the whole
    page is requested, and not only what changed.

    """

    def prepare(self) -> None:
        """Override. Prepare the page which shows the form to import a dictionary."""
        if self._record.get_task() == "import":
            self.do()

    # -----------------------------------------------------------------------

    def show_progress(self, label: str) -> None:
        """Override. Put in the record the progress of the loading.

        :param label: (str) What the progress measures

        """
        # With "event_bake", the page requests itself entirely once the process has ended.
        self._record.set_extra("progress", {"label": label, "event": "event_bake"})

    # -----------------------------------------------------------------------

    def get_menu_task(self) -> str:
        """Override. Return the action of the menu whose form stays when the dictionary was not loaded (str)."""
        if self._record.get_task() == "tailor":
            return "open"
        if self._record.get_task() == "tailor_file":
            return "import"
        if self._record.get_task() == "create_dictionary":
            return "create"
        return ""

    # -----------------------------------------------------------------------
    # Protected
    # -----------------------------------------------------------------------

    def _is_relevant(self) -> bool:
        """Override. Return True if the preconditions of the action hold.

        What can't be opened or created is said, instead of doing nothing.

        :return: (bool)

        """
        # The verifications are done by the action, to give the reason to the user.
        if self._record.get_task() in ("tailor", "create_dictionary"):
            return True
        return "import" in self._dictionary.get_relevant_tasks()

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Put in the record the process which loads the dictionary, or prepare the form to import one.

        :raises: swappRefusedAction: The reason says why nothing is loaded

        """
        if self._record.get_task() == "import":
            self.__prepare_import()
        elif self._record.get_task() == "tailor":
            self.__open()
        elif self._record.get_task() == "tailor_file":
            self.__import()
        else:
            self.__create()

    # -----------------------------------------------------------------------
    # Private: the actions
    # -----------------------------------------------------------------------

    def __prepare_import(self) -> None:
        """Ask for the folder of the session, and for the file when there is no window to choose it.

        :raises: swappRefusedAction: There is no folder

        """
        self.__make_folder()
        if self._model.has_file_chooser() is False:
            self._model.ask_for_one_file()

    # -----------------------------------------------------------------------

    def __open(self) -> None:
        """Load the reference dictionary of the language the user chose.

        :raises: swappRefusedAction: SPPAS provides none, or there is no folder

        """
        if self.__can_replace() is False:
            return
        _source = self._model.get_langresource(self._record.get_language())
        if len(_source) == 0:
            raise swappRefusedAction("no_reference")
        self.__make_folder()
        self.__tailor(_source, list(), False)

    # -----------------------------------------------------------------------

    def __import(self) -> None:
        """Ask the user for a file, and load it, written for the language they gave.

        The window to choose the file is opened only when nothing is refused,
        and nothing is done when it is closed without any file. Without this
        window, the file is the one given in the section of the files.

        :raises: swappRefusedAction: The phonemes, the language, the folder or the file is missing

        """
        # Everything is verified before the window is opened: the user does not choose a file for nothing.
        _phonemes = self.__get_phonemes()
        if self.__can_replace() is False:
            return
        self.__test_language()
        self.__make_folder()
        if self._model.has_file_chooser() is True:
            self._model.ask_for_one_file()
        _given = self._model.get_given_files()
        if len(_given) == 1:
            self.__tailor(_given[0], _phonemes, True)
        # If there is a window and no file, the user closed it: there is nothing to say.
        elif self._model.has_file_chooser() is False:
            raise swappRefusedAction("one_file_expected")

    # -----------------------------------------------------------------------

    def __create(self) -> None:
        """Create a dictionary, written for the new language the user gave.

        It is created empty, with the fillers of SPPAS, or from the dictionary
        of one of its languages, when its resources have them.

        :raises: swappRefusedAction: What it is created from, the language or the folder is missing

        """
        _source = self._record.get_source()
        _language = self._record.get_language()
        _loaded = self._model.get_source_file(_source, _language)
        # No file is found: it is normal only for an empty dictionary, which is named by the code of its
        # language.
        if len(_loaded) == 0:
            if _source == "language":
                raise swappRefusedAction("no_reference")
            if _source != "empty":
                raise swappRefusedAction("not_performed")
            _loaded = self._record.get_code()
        if self.__can_replace() is False:
            return
        self.__test_language()
        self.__make_folder()
        self.__load(_loaded, self._model.create, (_source, _language, self._record.get_code()))

    # -----------------------------------------------------------------------
    # Private: what these actions share
    # -----------------------------------------------------------------------

    def __tailor(self, filename: str, phonemes: list, imported: bool) -> None:
        """Put in the record the process which loads the dictionary of a file, for the language of the record.

        :param filename: (str) Name of the file, with its path
        :param phonemes: (list of dict) The phonemes SPPAS provides if the file is in IPA, empty if it is in X-SAMPA
        :param imported: (bool) The file is one of the user, and not one of SPPAS

        """
        self.__load(filename, self._model.tailor,
                    (filename, self._record.get_language(), self._record.get_code(), phonemes, imported))

    # -----------------------------------------------------------------------

    def __load(self, loaded: str, operation, given: tuple) -> None:
        """Put in the record the process which loads a dictionary.

        :param loaded: (str) What is loaded: the name of a file, with its path, or the code of a language
        :param operation: (callable) The operation of the model which loads it
        :param given: (tuple) What this operation is given, but the progress

        """
        self._start(operation, given, {"name": "load", "filename": loaded},
                    swappRefusedFile("not_loaded", os.path.basename(loaded)))

    # -----------------------------------------------------------------------

    def __can_replace(self) -> bool:
        """Return True if another dictionary can take the place of the one that is open.

        When this one has changes that are not saved, the user is asked first,
        and nothing is replaced until they answer yes. When it no longer
        stands in the folder of the session, there is nothing to replace.

        :raises: swappRefusedAction: The state of the dictionary cannot be read
        :return: (bool)

        """
        if self._record.is_open() is False or self._record.get_answer() is True:
            return True
        if self._record.get_answer() is False:
            return False
        # The folder of the session can be out of date: the dictionary is already lost, there is nothing
        # to ask.
        if self._model.has_dictionary() is False:
            return True
        try:
            _saved = self._model.read_state().is_saved()
        except Exception as e:
            logging.error("The state of the dictionary could not be read: {}".format(e))
            raise swappRefusedAction("not_read")
        if _saved is False:
            self._record.set_extra("question", {"name": "replace", "filename": ""})
        return _saved

    # -----------------------------------------------------------------------

    def __make_folder(self) -> None:
        """Ask for the folder of the session, when there is none yet, and put its name in the record.

        :raises: swappRefusedAction: The folder can't be made, or every one is taken

        """
        try:
            _folder = self._model.make_folder()
        except OSError as e:
            logging.error("The folder of the session could not be made: {}".format(e))
            raise swappRefusedAction("no_folder")
        if len(_folder) == 0:
            raise swappRefusedAction("every_folder_taken")
        self._record.set_deposit_folder(_folder)

    # -----------------------------------------------------------------------

    def __test_language(self) -> None:
        """Raise an exception if a dictionary can't be written for the language of the record.

        The code of a new language is the name of a file. Two codes which
        differ only by the case are the same one: their files can be the same
        file.

        :raises: swappRefusedAction: The language is missing, or its code is wrong or already used

        """
        _languages = self._model.get_langlist()
        _code = self._record.get_code()
        # The language is one of SPPAS.
        if _code is None:
            if self._record.get_language() not in _languages:
                raise swappRefusedAction("no_language")
            return
        if len(_code) == 0:
            raise swappRefusedAction("no_code")
        if re.fullmatch("[A-Za-z0-9_]{1,8}", _code) is None:
            raise swappRefusedAction("wrong_code")
        # The code is the name of the file of the dictionary, and some file systems ignore the case.
        for _language in _languages:
            if _language.lower() == _code.lower():
                raise swappRefusedAction("language_exists", _language)

    # -----------------------------------------------------------------------

    def __get_phonemes(self) -> list:
        """Return the phonemes what is imported requires.

        :raises: swappRefusedAction: What is imported is unknown, or SPPAS does not provide the phonemes
        :return: (list of dict) Empty for a dictionary in X-SAMPA

        """
        if self._record.get_source() == "dictionary":
            return list()
        if self._record.get_source() != "ipa":
            raise swappRefusedAction("not_performed")
        _phonemes = self._model.get_phonemes()
        if len(_phonemes) == 0:
            raise swappRefusedAction("no_phonemes")
        return _phonemes
