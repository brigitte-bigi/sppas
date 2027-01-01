"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The controller of the Tailorphon application.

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

from __future__ import annotations
import logging
import os

from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError

from sppas.ui.swapp.services.files import swappFilesManager
from sppas.ui.swapp.services.process import PROCESS_FIELD
from sppas.ui.swapp.services.process import swappProcess
from sppas.ui.swapp.services.process import swappProcessManager
from sppas.ui.swapp.services.process import swappProcessProgress
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from .controllers.record_controller import swappTailorphonRecordController
from .models.action_names import action_names
from .models.actions import tailorphon_actions
from .models.dictionary_state import swappDictionaryState
from .records.conflict import swappConflict
from .records.file_form import swappFileForm
from .records.lexicon_question import swappLexiconQuestion
from .records.progress import swappProgress
from .records.reference_question import swappReferenceQuestion
from .records.removal_question import swappRemovalQuestion
from .records.replacement_question import swappReplacementQuestion
from .tailorphon_exc import swappCorpusNotLoaded
from .tailorphon_exc import swappDictionaryNotChanged
from .tailorphon_exc import swappDictionaryNotExported
from .tailorphon_exc import swappDictionaryNotLoaded
from .tailorphon_exc import swappDictionaryNotRead
from .tailorphon_exc import swappDictionaryNotSaved
from .tailorphon_exc import swappDictionaryNotSyllabified
from .tailorphon_exc import swappLexiconNotCreated
from .tailorphon_exc import swappNoCorpus
from .tailorphon_exc import swappNoSyllabification
from .tailorphon_exc import swappNoTokenFound
from .tailorphon_exc import swappNotPerformed
from .tailorphon_exc import swappOneFileExpected
from .tailorphon_exc import swappRefusal
from .tailorphon_exc import swappRefusedFile
from .tailorphon_exc import swappResultNotSaved
from .tailorphon_exc import swappTooManyPairs
from .tailorphon_exc import swappUnexpectedRequest
from .tailorphon_exc import swappUnknownToken
from .tailorphon_model import swappTailorphonModel
from .tailorphon_record import swappTailorphonRecord
from .tailorphon_view import swappTailorphonView

# ---------------------------------------------------------------------------


class swappTailorphonController:
    """Answer a request: do its action, and have the view show what it gave.

    It is created for each request, with the view, and with the manager of the
    service of files. It builds the record from what the page sent, and the model from
    the folder of the session. Nothing remains afterward in the server.

    There are two kinds of requests:

        - the whole page is requested: handle(), then populate_view();
        - an action leaves the page the same: handle(), then get_changed(), which only
          returns what changed. The script of the page updates it.

    The model does the work, and verifies what the user gave: when it refuses or fails,
    the reason is put in the record. What has to be shown is put in the record by
    swappTailorphonRecordController.

    When an action is long, its process is started here. The page asks where it stands
    by itself: it reads the progress directly, and sends the task again once the process
    has ended.

    """

    def __init__(self, manager: swappFilesManager, view: swappTailorphonView):
        """Create the controller with what it is given.

        :param manager: (swappFilesManager) What the response holds of the provision of files
        :param view: (swappTailorphonView) The view of Tailorphon
        :raises: sppasTypeError: One of the given objects is of a wrong type

        """
        if isinstance(manager, swappFilesManager) is False:
            raise sppasTypeError(manager, "swappFilesManager")

        if isinstance(view, swappTailorphonView) is False:
            raise sppasTypeError(view, "swappTailorphonView")

        self.__manager = manager
        self.__view = view
        self.__record = swappTailorphonRecord()

        # They depend on the folder of the session, which is known once a request is handled.
        self.__model = None
        self.__record_controller = None

    # -----------------------------------------------------------------------

    def handle(self, events: dict) -> None:
        """Rebuild the record from what a page sent, and the model from the folder of the session.

        :param events: (dict) What a page sent

        """
        self.__record.parse(events)

        self.__model = swappTailorphonModel(self.__manager, self.__record.deposit_folder)
        self.__record_controller = swappTailorphonRecordController(self.__record, self.__model)

        # The page is asked for by its address: the user may have left a dictionary.
        if len(self.__record.deposit_folder) == 0 and len(self.__record.task) == 0:
            self.__find_session()

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build its tree from the record.

        The dictionary of the session, the actions which are relevant, the
        one the user asked for, and what SPPAS provides, are put in the
        record first. While a long process goes, its progress is shown over
        the page. Once it has ended, the form to import a dictionary, to open
        one or to create one stays when it could not be loaded. An action which is not relevant shows nothing. When
        the page is asked for to download a file which was just written, the
        link to this file is shown, over the result it was written with, if
        any.

        """
        _asked = self.__record.task

        if self.is_loading() is True:
            self.__show_progress(self.__get_process_label())

            _asked = ""

        elif len(self.__record.process) > 0:
            # The process has ended. If it failed, the form of its action stays in the page.
            _asked = self.__end_loading()

        elif _asked == tailorphon_actions.import_dictionary.get_name():
            self.__do()

        if self.__record.open is True:
            self.__record_controller.show_dictionary()

        if self.__record.open is True and len(self.__record.get_written_file()) > 0:
            self.__show_download()

        # The available actions are known only now: they depend on the dictionary.
        _relevant = self.get_relevant_actions()
        if _asked not in _relevant:
            _asked = ""

        self.__record.shown.relevant = _relevant
        self.__record.shown.asked = _asked
        self.__record_controller.show_resources()

        self.__view.populate_tree_content(self.__record)

    # -----------------------------------------------------------------------

    def get_changed(self) -> dict:
        """Do the task of an action which leaves the page the same, and return what it changed.

        Nothing is done when the action is not relevant. An action which is a
        long process is started, and its progress is given; once the process
        has ended, the same task starts nothing, and what the process gave is
        given: the dialog of what a search found, or the table of the
        dictionary with its syllables. While a process goes, its progress is
        given again, whatever the task.
        When the task asks for the form of an action, this form is given. When
        a token or a pronunciation is changed, the rows of this token are
        given, with the token they come after, the actions that are relevant
        then, each one by the value of its button, and the footer of the
        dictionary; the form is given too when what it proposes has changed.
        Before the tokens which meet criteria are removed, a dialog asks to
        confirm it, with their number.
        When the dictionary or a result is saved, a dialog says where, and the
        footer is given for the dictionary; the first time an imported one is
        saved, the form which asks for its file is given; before something is
        replaced, a dialog asks it. Online, what is saved is downloaded: the
        whole page has to be asked for, since WhakerPy signs the address of a
        link in a page, and in nothing else.

        :return: (dict) The form under "form", or the dialog under "dialog", with "footer" if the dictionary was
            saved, or the dialog of the progress under "progress", or the table under "table", both with what the
            page transmits from then on under "record", or what was changed under "rows", "relevant" and "footer",
            with "form" if any, or what is sent to ask for the whole page under "page"; what was refused
            or failed under "error"

        """
        if self.is_loading() is True:
            self.__show_progress(self.__get_process_label())

        elif len(self.__record.process) == 0:
            self.__do()

        # The process has ended. If it failed, the reason is already in the record.
        elif self.__end_process() is True:
            self.__end()

        # The dictionary was changed: some actions may be available from now on, or no longer.
        if self.__record.shown.changed_tokens is not None:
            _buttons = list()
            for _task in self.get_relevant_actions():
                _action = tailorphon_actions.get(_task)
                _buttons.append(_action.get_button_task())

            self.__record.shown.relevant = _buttons

        return self.__serialize()

    # -----------------------------------------------------------------------

    def is_loading(self) -> bool:
        """Return True if a long process goes.

        It is read in the file of the process the record names.

        :return: (bool) False when the record names none, or when this file can't be read

        """
        try:
            return len(swappProcessManager.get_running_name({PROCESS_FIELD: self.__record.process})) > 0
        except OSError as e:
            logging.error("The progress of the process can't be read: {}".format(e))

        return False

    # -----------------------------------------------------------------------

    def get_relevant_actions(self) -> list:
        """Return the tasks of the actions whose preconditions hold (list of str)."""
        return self.__model.get_relevant_tasks(self.__record.open)

    # -----------------------------------------------------------------------
    # Private: the session the user left
    # -----------------------------------------------------------------------

    def __find_session(self) -> None:
        """Put in the record the session the user left, if there is one: the page is then built as any other one.

        It is the folder of the session, whether a dictionary is open in it,
        its last long process if it still goes, and whether the table shows
        the syllables. Nothing is written.

        """
        self.__record.deposit_folder = self.__model.find_folder()
        if len(self.__record.deposit_folder) == 0:
            return

        _folder = self.__model.get_folder()
        self.__record.open = _folder.has_dictionary()

        if self.__record.open is True and self.__model.get_consultation().is_syllabified() is True:
            self.__record.shown_task = tailorphon_actions.syllabify.get_name()

        try:
            self.__record.process = _folder.read_process()
        except sppasIOError as e:
            logging.error("The last process of the session could not be read: {}".format(e))

        # What a process which has ended gave is already in the folder.
        if self.is_loading() is False:
            self.__record.process = ""

    # -----------------------------------------------------------------------
    # Private: the action of the request
    # -----------------------------------------------------------------------

    def __do(self) -> None:
        """Do the action the request asks for, if its preconditions hold."""
        if self.__is_relevant() is False:
            return

        _task = self.__record.task
        _kind = self.__get_kind()
        _is_lexicon = self.__record.get_exported().is_lexicon()

        # What is said when an operation fails, and what it raised does not say why.
        _not_read = swappDictionaryNotRead()
        _not_performed = swappNotPerformed()
        _dictionary_not_saved = swappDictionaryNotSaved()
        _result_not_saved = swappResultNotSaved()
        _not_exported = swappDictionaryNotExported()
        _lexicon_not_created = swappLexiconNotCreated()

        if len(self.__record.get_form()) > 0:
            self.__run(self.__show_form, _not_read)

        elif _kind == action_names.search:
            self.__run(self.__search, _not_read)

        elif _task == tailorphon_actions.remove_found_tokens.get_name():
            self.__run(self.__remove_found_tokens, _not_performed)

        elif _kind == action_names.modification:
            self.__run(self.__change, _not_read)

        elif _task == tailorphon_actions.import_dictionary.get_name():
            self.__run(self.__prepare_import, _not_performed)

        elif _task == tailorphon_actions.import_dictionary.get_other_task():
            self.__run(self.__import, _not_performed)

        elif _task == tailorphon_actions.open.get_other_task():
            self.__run(self.__open, _not_performed)

        elif _task == tailorphon_actions.create.get_other_task():
            self.__run(self.__create, _not_performed)

        elif _task == tailorphon_actions.create_from_result.get_name():
            self.__run(self.__create_from_result, _not_performed)

        elif _task == tailorphon_actions.syllabify.get_name():
            self.__run(self.__syllabify, _not_performed)

        elif _task == tailorphon_actions.save.get_name():
            self.__run(self.__save, _dictionary_not_saved)

        elif _task == tailorphon_actions.save.get_other_task():
            self.__run(self.__save_as, _dictionary_not_saved)

        elif _task == tailorphon_actions.save_result.get_name():
            self.__run(self.__save_result, _result_not_saved)

        elif _task == tailorphon_actions.export.get_name() and _is_lexicon is True:
            self.__run(self.__create_lexicon, _lexicon_not_created)

        elif _task == tailorphon_actions.export.get_name():
            self.__run(self.__export, _not_exported)

    # -----------------------------------------------------------------------

    def __end(self) -> None:
        """Put in the record what the process of the action gave, once it has succeeded."""
        _task = self.__record.task

        if _task == tailorphon_actions.syllabify.get_name():
            # The page has to transmit it from now on: the syllables are still shown after the next action.
            self.__record.shown_task = _task
            self.__record_controller.show_dictionary()

        elif _task == tailorphon_actions.save_result.get_name():
            self.__run(self.__end_saving, swappResultNotSaved())

        elif _task == tailorphon_actions.export.get_name():
            self.__run(self.__end_saving, swappDictionaryNotExported())

        elif _task == tailorphon_actions.remove_tokens.get_name():
            self.__run(self.__confirm_removal, swappNotPerformed())

        elif _task == tailorphon_actions.remove_found_tokens.get_name():
            self.__run(self.__end_removal, swappDictionaryNotRead())

        elif self.__get_kind() == action_names.search:
            self.__run(self.__end_search, swappNotPerformed())

    # -----------------------------------------------------------------------

    def __run(self, operation, failure: swappRefusal) -> None:
        """Run an operation, and put in the record why it is refused, or why it failed.

        :param operation: (callable) The operation, which is given nothing
        :param failure: (swappRefusal) What is said when it fails, and what it raised does not say why

        """
        try:
            operation()

        # Such a request can't come from the page: there is nothing to say to the user.
        except swappUnexpectedRequest as e:
            logging.error("The task {} was refused: {}".format(self.__record.task, e))

        except swappRefusal as e:
            self.__record.shown.error = e

        # This error was not expected: its text is for the log, and the user is given the general reason
        # of the action.
        except Exception as e:
            logging.error("The task {} failed: {}".format(self.__record.task, e))
            self.__record.shown.error = failure

    # -----------------------------------------------------------------------

    def __get_kind(self) -> str:
        """Return the kind of the action of the request, empty if the task is not the one of an action (str)."""
        if tailorphon_actions.has(self.__record.task) is False:
            return ""

        return tailorphon_actions.get(self.__record.task).get_kind()

    # -----------------------------------------------------------------------

    def __is_relevant(self) -> bool:
        """Return True if the preconditions of the action hold, or of the one whose form is asked for (bool)."""
        _task = self.__record.get_form()
        if len(_task) == 0:
            _task = self.__record.task

        if tailorphon_actions.has(_task) is False:
            return False

        # The user is told that SPPAS has no dictionary to open, instead of nothing being done.
        if _task == tailorphon_actions.open.get_other_task():
            return True

        return self.__model.is_available(tailorphon_actions.get(_task), self.__record.open)

    # -----------------------------------------------------------------------
    # Private: the actions which load a dictionary
    # -----------------------------------------------------------------------

    def __prepare_import(self) -> None:
        """Ask for the folder of the session: the files the user sends are stored in it.

        :raises: swappRefusedAction: There is no folder

        """
        self.__record.deposit_folder = self.__model.make_folder()

    # -----------------------------------------------------------------------

    def __import(self) -> None:
        """Ask the user for a file, and load it, written for the language they gave.

        The window to choose the file is opened only when nothing is refused,
        and nothing is done when it is closed without any file. Without this
        window, the file is the one given in the section of the files. The
        files of an aligned corpus are always given in this section.

        :raises: swappRefusedAction: The phonemes, the language, the folder or the files are missing

        """
        _provision = self.__model.get_provision()

        # Everything is verified before the window is opened: the user does not choose a file for nothing.
        _phonemes = self.__model.get_loading().get_required_phonemes(self.__record.source)

        if self.__can_replace() is False:
            return

        self.__model.get_loading().test_language(self.__record.language, self.__record.code)

        self.__record.deposit_folder = self.__model.make_folder()

        if self.__record.source.is_corpus() is True:
            self.__import_corpus()
            return

        if _provision.has_file_chooser() is True:
            _provision.ask_for_one_file()

        _given = _provision.get_given_files()

        if len(_given) == 1:
            self.__tailor(_given[0], _phonemes, True)

        # If there is a window and no file, the user closed it: there is nothing to say.
        elif _provision.has_file_chooser() is False:
            raise swappOneFileExpected()

    # -----------------------------------------------------------------------

    def __import_corpus(self) -> None:
        """Start the process which loads the aligned tokens of the corpus the user gave.

        :raises: swappRefusedAction: No file was given

        """
        _corpus = self.__model.get_provision().get_given_files()
        if len(_corpus) == 0:
            raise swappNoCorpus()

        _given = (_corpus, self.__record.language, self.__record.code)
        _header = self.__view.get_header("load_corpus")

        self.__start(self.__model.get_loading().tailor_corpus, _given, _header, _header,
                     swappCorpusNotLoaded())

    # -----------------------------------------------------------------------

    def __open(self) -> None:
        """Load the reference dictionary of the language the user chose.

        :raises: swappRefusedAction: SPPAS provides none, or there is no folder

        """
        if self.__can_replace() is False:
            return

        _loading = self.__model.get_loading()
        _language = self.__record.language

        _loading.test_reference(_language)

        self.__record.deposit_folder = self.__model.make_folder()

        _reference = _loading.get_langresource(_language)
        self.__tailor(_reference, list(), False)

    # -----------------------------------------------------------------------

    def __create(self) -> None:
        """Create a dictionary, written for the new language the user gave.

        It is created empty, with the fillers of SPPAS, from the dictionary of
        one of its languages, or by merging the ones of two of them, when its
        resources have them.

        :raises: swappRefusedAction: What it is created from, the language or the folder is missing

        """
        _loading = self.__model.get_loading()
        _source = self.__record.source
        _code = self.__record.code

        # Each language has its own dictionary: two of them are read when they are merged.
        _languages = [self.__record.language]
        if _source.requires_two_languages() is True:
            _languages.append(self.__record.second_language)

        for _language in _languages:
            _loading.test_source(_source, _language)

        if self.__can_replace() is False:
            return

        _loading.test_language(self.__record.language, _code)

        self.__record.deposit_folder = self.__model.make_folder()

        _filenames = list()
        for _language in _languages:
            _filename = _loading.get_source_file(_source, _language)
            if len(_filename) > 0:
                _filenames.append(_filename)

        # An empty dictionary has no file, and a merged one has two: they are named by the code of their
        # language.
        _loaded = _code
        if len(_filenames) == 1:
            _loaded = _filenames[0]

        self.__load(_loaded, _loading.create, (_filenames, list(), _code))

    # -----------------------------------------------------------------------

    def __create_from_result(self) -> None:
        """Create a dictionary with what the dialog of a result shows, for the new language the user gave.

        It has the tokens and the pronunciations of the result, and nothing
        else.

        :raises: swappRefusedAction: Nothing was found, or the language or the folder is missing
        :raises: sppasKeyError: The task of the result is not the one of a search
        :raises: sppasValueError: The last result is the one of another search
        :raises: sppasIOError: The result cannot be read

        """
        _loading = self.__model.get_loading()
        _searches = self.__model.get_search()
        _search = self.__record.get_result_search()
        _code = self.__record.code

        # The result is read first: it is deleted when the new dictionary takes the place of the open one.
        _result = _searches.read_result(_search)

        # The button is not in the page, or it is disabled.
        if _searches.has_pronunciations(_search.task) is False or _result.get_nb_rows() == 0:
            raise swappNotPerformed()

        if self.__can_replace() is False:
            return

        _loading.test_language(self.__record.language, _code)

        self.__record.deposit_folder = self.__model.make_folder()

        # The next columns, if any, say why a pronunciation was found.
        _found = [(_row[0], _row[1]) for _row in _result.get_rows()]

        self.__load(_code, _loading.create, (list(), _found, _code))

    # -----------------------------------------------------------------------

    def __tailor(self, filename: str, phonemes: list, imported: bool) -> None:
        """Start the process which loads the dictionary of a file, for the language of the record.

        :param filename: (str) Name of the file, with its path
        :param phonemes: (list of dict) The phonemes SPPAS provides if the file is in IPA, empty if it is in X-SAMPA
        :param imported: (bool) The file is one of the user, and not one of SPPAS

        """
        _given = (filename, self.__record.language, self.__record.code, phonemes, imported)
        self.__load(filename, self.__model.get_loading().tailor, _given)

    # -----------------------------------------------------------------------

    def __load(self, loaded: str, operation, given: tuple) -> None:
        """Start the process which loads a dictionary.

        :param loaded: (str) What is loaded: the name of a file, with its path, or the code of a language
        :param operation: (callable) The operation of the model which loads it
        :param given: (tuple) What this operation is given, but the progress

        """
        _header = self.__view.get_header("load", loaded)
        _failure = swappDictionaryNotLoaded(os.path.basename(loaded))

        self.__start(operation, given, _header, _header, _failure)

    # -----------------------------------------------------------------------

    def __can_replace(self) -> bool:
        """Return True if another dictionary can take the place of the one that is open.

        When this one has changes that are not saved, the user is asked first,
        and nothing is replaced until they answer yes.

        :raises: swappRefusedAction: The state of the dictionary cannot be read
        :return: (bool)

        """
        if self.__record.open is False or self.__record.get_answer() is True:
            return True

        # The user answered no: the question must not be asked again.
        if self.__record.get_answer() is False:
            return False

        if self.__model.get_loading().can_be_replaced() is True:
            return True

        self.__record.shown.question = swappReplacementQuestion()

        return False

    # -----------------------------------------------------------------------
    # Private: the actions on the open dictionary
    # -----------------------------------------------------------------------

    def __show_form(self) -> None:
        """Put in the record the form the user asks for.

        :raises: swappRefusedAction: The form is shown, and the dictionary does not contain the token
        :raises: sppasIOError: The dictionary cannot be read

        """
        # The dictionary is read first: the form is not shown if this fails.
        _task = self.__record.get_form()
        _form = self.__record_controller.get_form(_task)

        self.__record_controller.show_resources()
        self.__record_controller.show_form(_task, _form)

        # The form is already in the record: it is shown with the message, so that the user can correct
        # the token.
        _requires_variant = action_names.variant in tailorphon_actions.get(_task).get_given()
        if _requires_variant is True and len(_form.token.value) > 0 and len(_form.variants) == 0:
            raise swappUnknownToken(_form.token.value)

    # -----------------------------------------------------------------------

    def __search(self) -> None:
        """Search in the dictionary: at once when it is short, or in a process.

        :raises: swappRefusedAction: The reason says why nothing is searched
        :raises: sppasIOError: The dictionary cannot be read

        """
        _searches = self.__model.get_search()
        _search = self.__record.get_search()

        # What is given is verified before any process is started: the user immediately knows what is
        # wrong.
        _searches.test(_search)

        if _searches.is_long(_search.task) is False:
            _result = _searches.find(_search)
            self.__record_controller.show_result(_result)

            return

        _columns = self.__view.get_columns(_search.task)
        _header = self.__view.get_header(_search.task)
        _label = self.__view.get_label(_search.task, _search)

        self.__start(_searches.perform, (_search, _columns), _header, _label, swappDictionaryNotRead())

    # -----------------------------------------------------------------------

    def __end_search(self) -> None:
        """Put in the record what the search found.

        :raises: sppasValueError: The last result is the one of another search
        :raises: sppasIOError: The result cannot be read

        """
        _search = self.__record.get_search()
        _result = self.__model.get_search().read_result(_search)

        self.__record_controller.show_result(_result)

    # -----------------------------------------------------------------------

    def __confirm_removal(self) -> None:
        """Ask the user to confirm the removal of the tokens which meet the criteria, with their number.

        Nothing is removed until they answer yes.

        :raises: swappRefusedAction: No token meets the criteria
        :raises: sppasValueError: The last result is the one of another search
        :raises: sppasIOError: The result cannot be read

        """
        _result = self.__model.get_search().read_result(self.__record.get_search())
        if _result.get_nb_rows() == 0:
            raise swappNoTokenFound()

        self.__record.shown.question = swappRemovalQuestion(_result.get_nb_rows())

    # -----------------------------------------------------------------------

    def __remove_found_tokens(self) -> None:
        """Start the process which removes the tokens the user was asked about, once they answered yes.

        :raises: sppasValueError: The last result is not the one the question was asked for
        :raises: sppasIOError: The result cannot be read

        """
        _is_confirmed = self.__record.get_answer() is True
        if _is_confirmed is False:
            return

        # The removed tokens are exactly the ones which were counted: they are not searched again.
        _result = self.__model.get_search().read_result(self.__record.get_result_search())
        _tokens = [_row[0] for _row in _result.get_rows()]

        _header = self.__view.get_header(self.__record.task)
        self.__start(self.__model.get_modification().remove_tokens, (_tokens,), _header, _header,
                     swappDictionaryNotChanged())

    # -----------------------------------------------------------------------

    def __end_removal(self) -> None:
        """Put in the record the tokens the process removed, and the state of the dictionary.

        :raises: sppasIOError: The result or the state of the dictionary cannot be read

        """
        _result = self.__model.get_folder().read_result()
        _tokens = [_row[0] for _row in _result.get_rows()]

        self.__record_controller.show_removed(_tokens)
        self.__record_controller.show_state()

    # -----------------------------------------------------------------------

    def __syllabify(self) -> None:
        """Start the process which syllabifies the dictionary, with the rules of the chosen language.

        :raises: swappRefusedAction: SPPAS does not syllabify the language

        """
        _consultation = self.__model.get_consultation()
        _language = self.__record.language
        if _language not in _consultation.get_syll_langlist():
            raise swappNoSyllabification()

        _header = self.__view.get_header(self.__record.task)
        self.__start(_consultation.syllabify, (_language,), _header, _header, swappDictionaryNotSyllabified())

    # -----------------------------------------------------------------------

    def __change(self) -> None:
        """Change a token of the dictionary, and put in the record its new rows.

        When a token to restore is in the dictionary with other pronunciations,
        the user is asked what to do with them, and nothing is changed.

        The form of the action stays in the page, for the user to do the same
        action on another token. It is given again only if what it proposes
        has changed.

        :raises: swappRefusedAction: The reason says why nothing is changed
        :raises: sppasIOError: The dictionary cannot be read

        """
        _task = self.__record.task
        if _task == tailorphon_actions.restore.get_name() and self.__can_restore() is False:
            return

        _former = self.__record_controller.get_form(_task)

        _token, _pronunciation = self.__modify()
        self.__record_controller.show_token(_token)
        self.__record_controller.show_state()

        # What the user wrote in the form is not disturbed if they can still choose the same things in it.
        _form = self.__record_controller.get_form(_task)
        if _form.has_same_choices(_former) is True:
            return

        # The former pronunciation does not exist any more: the new one is selected instead.
        if _task == tailorphon_actions.change_pronunciation.get_name():
            _form.pronunciation.value = _pronunciation

        self.__record_controller.show_form(_task, _form)

    # -----------------------------------------------------------------------

    def __can_restore(self) -> bool:
        """Return True if the token can be restored: nothing would be lost, or the user chose what to do.

        Otherwise, its removed pronunciations and the ones of the dictionary
        are put in the record, for the user to choose.

        :raises: swappRefusedAction: No removed token is at the given rank
        :raises: sppasIOError: The dictionary or the history cannot be read
        :return: (bool)

        """
        if self.__record.get_restoration().is_chosen() is True:
            return True

        _conflict = self.__model.get_modification().get_conflict(self.__record.get_rank())
        if _conflict is None:
            return True

        self.__record.shown.conflict = swappConflict(*_conflict)

        return False

    # -----------------------------------------------------------------------

    def __modify(self) -> tuple:
        """Have the model change the dictionary, and return what was changed.

        :raises: swappRefusedAction: The change is refused, or the dictionary could not be written
        :raises: swappRefusedFile: The dictionary is too large
        :return: (tuple) The token, and its new pronunciation

        """
        _modification = self.__model.get_modification()
        _action = tailorphon_actions.get(self.__record.task)
        _token = self.__record.get_token()
        _pronunciation = self.__record.get_pronunciation()
        _pronunciations = self.__record.get_pronunciations()
        _new_pronunciation = self.__record.get_new_pronunciation()
        _rank = self.__record.get_rank()
        _restoration = self.__record.get_restoration()

        # The operation of the model which does each action, and what it is given.
        _operations = {
            tailorphon_actions.add_token: (_modification.add_token, (_token, _pronunciations)),
            tailorphon_actions.remove_token: (_modification.remove_token, (_token,)),
            tailorphon_actions.add_pronunciation: (_modification.add_pronunciation, (_token, _pronunciation)),
            tailorphon_actions.change_pronunciation: (_modification.change_pronunciation,
                                                      (_token, _pronunciation, _new_pronunciation)),
            tailorphon_actions.remove_pronunciation: (_modification.remove_pronunciation, (_token, _pronunciation)),
            tailorphon_actions.restore: (_modification.restore, (_rank, _restoration))
        }
        _operation, _given = _operations[_action]

        try:
            return _operation(*_given)

        # When the dictionary is too large, the exception already has its reason: it is not caught.
        except sppasIOError as e:
            logging.error("The dictionary could not be changed: {}".format(e))
            raise swappDictionaryNotChanged()

    # -----------------------------------------------------------------------
    # Private: the actions which write a file for the user
    # -----------------------------------------------------------------------

    def __save(self) -> None:
        """Save the dictionary in its file.

        The file it was imported from is never written, and a dictionary the
        user created has none: locally, the form which asks for one is shown
        instead.

        :raises: sppasIOError: The dictionary cannot be read, or cannot be written

        """
        _state = self.__model.get_folder().read_state()

        if swappTailorphonController.__has_own_file(_state) is False:
            _form = self.__get_saving_form()
            self.__record_controller.show_form(tailorphon_actions.save.get_other_task(), _form)

        elif self.__can_save(_state.get_filename()) is True:
            _filename = self.__model.get_saving().save()
            self.__give_back(_filename)
            self.__record_controller.show_state()

    # -----------------------------------------------------------------------

    @staticmethod
    def __has_own_file(state: swappDictionaryState) -> bool:
        """Return True if the dictionary can be saved without asking the user for a file.

        An imported dictionary has the one of the user, which is never
        written, and a created one has none, until they are saved. Online, a
        created dictionary is downloaded: its file has the code of its language.

        :param state: (swappDictionaryState) What is known of the dictionary
        :return: (bool)

        """
        if state.is_imported() is True:
            return False

        return len(state.get_filename()) > 0 or swapp_settings.served_locally is False

    # -----------------------------------------------------------------------

    def __get_saving_form(self) -> swappFileForm:
        """Return the form to save the dictionary in a new file, which is empty for an imported one.

        :raises: sppasIOError: The state of the dictionary cannot be read
        :return: (swappFileForm)

        """
        _path, _name = self.__model.get_saving().get_default_file()

        _form = self.__record.get_saving_form()
        _form.path.value = _path
        _form.name.value = _name

        return _form

    # -----------------------------------------------------------------------

    def __can_save(self, filename: str) -> bool:
        """Return True if the dictionary can be saved in its file.

        When it is the one of a dictionary of SPPAS, the user is asked first,
        and nothing is saved without a yes. Online, no file is replaced.

        :param filename: (str) Name of the file of the dictionary, with its path
        :return: (bool)

        """
        if swapp_settings.served_locally is False or self.__record.get_answer() is True:
            return True

        # The user answered no: the question must not be asked again.
        if self.__record.get_answer() is False:
            return False

        if self.__model.get_loading().is_reference(filename) is False:
            return True

        self.__record.shown.question = swappReferenceQuestion(filename)

        return False

    # -----------------------------------------------------------------------

    def __save_as(self) -> None:
        """Save an imported or a created dictionary in the file the user gives, which is then the one being edited.

        Nothing is done when it already has a file of its own.

        :raises: swappRefusedAction: The name or the path of the file is wrong
        :raises: swappRefusedFile: This file already exists
        :raises: sppasIOError: The dictionary cannot be read, or cannot be written

        """
        _state = self.__model.get_folder().read_state()
        if swappTailorphonController.__has_own_file(_state) is True:
            return

        _path = self.__record.get_path()
        _name = self.__record.get_name()
        _filename = self.__model.get_saving().save_as(_path, _name)

        self.__give_back(_filename)
        self.__record_controller.show_state()

    # -----------------------------------------------------------------------

    def __save_result(self) -> None:
        """Save the result the user sees in the file they give.

        The result is the one of the search the dialog transmits, and no other.
        The extracted tokens are written in a dictionary, and any other result
        in a CSV file.
        The minimal pairs which were only counted are found again, in a process.

        :raises: swappRefusedAction: The name or the path of the file is wrong, or there are too many pairs
        :raises: swappRefusedFile: The file already exists, or is too large
        :raises: sppasValueError: The last result is the one of another search
        :raises: sppasIOError: The result cannot be read, or the file cannot be written

        """
        _searches = self.__model.get_search()
        _search = self.__record.get_result_search()
        _path = self.__record.get_path()
        _name = self.__record.get_name()

        # The name of the file is verified first: there is no need to read the result if it is wrong.
        self.__model.get_saving().test_file(_path, _name)

        _result = _searches.read_result(_search)

        if _search.task == tailorphon_actions.extract.get_name():
            _filename = self.__model.get_consultation().export_tokens(_result.get_rows(), _path, _name)
            self.__give_back(_filename)

            return

        if _result.is_counted() is False:
            _table = self.__view.get_result_table(_search, _result.get_rows())
            _filename = _searches.export_result(_table, _path, _name)
            self.__give_back(_filename)

            return

        _size = _result.get_size()
        if self.__model.get_folder().accepts_size(_size) is False:
            raise swappTooManyPairs()

        _columns = self.__view.get_columns(_search.task)
        _header = self.__view.get_header(self.__record.task)
        _label = self.__view.get_label(self.__record.task, _search)

        self.__start(_searches.export_minimal_pairs, (_search, _columns, _path, _name), _header, _label,
                     swappResultNotSaved())

    # -----------------------------------------------------------------------

    def __export(self) -> None:
        """Start the process which exports the dictionary in the file the user gives, in X-SAMPA or in IPA.

        :raises: swappRefusedAction: The encoding, the name or the path of the file is wrong
        :raises: swappRefusedFile: This file already exists

        """
        _saving = self.__model.get_saving()
        _path = self.__record.get_path()
        _name = self.__record.get_name()
        _encoding = self.__record.get_encoding()
        _phonemes = self.__model.get_consultation().get_phonemes()

        _saving.test_encoding(_encoding, _phonemes)
        _saving.test_file(_path, _name)

        _header = self.__view.get_header(self.__record.task)

        self.__start(_saving.export, (_path, _name, _encoding, _phonemes), _header, _header,
                     swappDictionaryNotExported())

    # -----------------------------------------------------------------------

    def __create_lexicon(self) -> None:
        """Create the lexicon of the dictionary.

        Locally, when SPPAS has one under the same name, the user is asked
        first, and nothing is written without a yes.

        :raises: sppasIOError: The dictionary cannot be read, or the lexicon cannot be written

        """
        _saving = self.__model.get_saving()

        # The user answered no: the question must not be asked again.
        if self.__record.get_answer() is False:
            return

        _is_asked = swapp_settings.served_locally is True and self.__record.get_answer() is None
        if _is_asked is True and _saving.has_lexicon() is True:
            _language = self.__model.get_folder().read_state().get_language()
            self.__record.shown.question = swappLexiconQuestion(_language)

            return

        _filename = _saving.create_lexicon()
        self.__give_back(_filename)

    # -----------------------------------------------------------------------

    def __end_saving(self) -> None:
        """Give back the file the process wrote.

        :raises: OSError: The result or the file cannot be read

        """
        _result = self.__model.get_folder().read_result()
        self.__give_back(_result.filename)

    # -----------------------------------------------------------------------

    def __give_back(self, filename: str) -> None:
        """Give back to the provision of files a file which was written for the user, and put it in the record.

        :param filename: (str) Name of the file, with its path
        :raises: OSError: The file cannot be read

        """
        self.__model.get_provision().give_back(filename)
        self.__record_controller.show_written(filename)

    # -----------------------------------------------------------------------

    def __show_download(self) -> None:
        """Put in the record the file to download, and the result it was written with, if any.

        The link to download a file has to be signed, which is only possible in
        a whole page: this one is requested again once the file is written.
        Locally, nothing is downloaded.

        """
        if self.__get_kind() != action_names.saving:
            return

        if swapp_settings.served_locally is False:
            self.__record_controller.show_written(self.__record.get_written_file())

        # The dialog of the result was open: it is shown again.
        _task = self.__record.get_result_task()
        if self.__record.task == tailorphon_actions.save_result.get_name() and len(_task) > 0:
            try:
                _search = self.__record.get_result_search()
                _result = self.__model.get_search().read_result(_search)
                self.__record_controller.show_result(_result)
            except (sppasIOError, sppasValueError) as e:
                logging.error("The result of {} can't be shown: {}".format(_task, e))

    # -----------------------------------------------------------------------
    # Private: the long processes
    # -----------------------------------------------------------------------

    def __start(self, operation, given: tuple, header: str, label: str, failure: swappRefusal) -> None:
        """Start the long process of the action, and put in the record its progress.

        :param operation: (callable) The operation of the model which is performed
        :param given: (tuple) What this operation is given, but the progress
        :param header: (str) What the page says while the process goes
        :param label: (str) What the progress measures
        :param failure: (swappRefusal) What is said when the operation fails, and what it raised does not say why
        :raises: swappRefusedAction: The process can't be started

        """
        try:
            _performed = (operation, given, header, failure, self.__view)
            _process = swappProcess.start(swappTailorphonController.__perform, _performed)
        except OSError as e:
            logging.error("The process could not be started: {}".format(e))
            raise swappNotPerformed()

        self.__record.process = _process.get_name()

        # The process already goes, and this page follows it. Without its name in the folder, only a page
        # asked for by its address would not find it.
        try:
            self.__model.get_folder().write_process(self.__record.process)
        except (sppasIOError, swappRefusedFile) as e:
            logging.error("The name of the process could not be written: {}".format(e))

        self.__show_progress(label)

    # -----------------------------------------------------------------------

    @staticmethod
    def __perform(operation, given: tuple, header: str, failure: swappRefusal, view: swappTailorphonView,
                  progress: swappProcessProgress) -> None:
        """Run an operation of the model in its process, and write in the progress why it failed, if so.

        :param operation: (callable) The operation of the model
        :param given: (tuple) What this operation is given, but the progress
        :param header: (str) What the page says while the process goes
        :param failure: (swappRefusal) What is said when the operation fails, and what it raised does not say why
        :param view: (swappTailorphonView) The view, which says in words why it failed
        :param progress: (swappProcessProgress) The progress of the process

        """
        # It is performed in the thread of the process: the request is answered without waiting for
        # it. The page only reads the progress: the reason of a failure is written there.
        progress.set_header(header)

        _error = None

        try:
            operation(*given, progress=progress)
        except swappRefusal as e:
            _error = e
        except Exception as e:
            logging.error("The process of the dictionary failed: {}".format(e))

            _error = failure

        if _error is not None:
            progress.update(message=view.write_error(_error))

    # -----------------------------------------------------------------------

    def __show_progress(self, label: str) -> None:
        """Put in the record the progress of the process of the action.

        :param label: (str) What the progress measures

        """
        # The page sends the task again once the process has ended, and receives only what changed. When a
        # dictionary is loaded, everything depends on it: the whole page is asked for. So does a page asked
        # for by its address, which does not know the task.
        _is_whole_page = self.__get_kind() == action_names.loading or len(self.__record.task) == 0

        self.__record.shown.progress = swappProgress(label, _is_whole_page)

    # -----------------------------------------------------------------------

    def __get_process_label(self) -> str:
        """Return what the progress of the process measures, as the process says it (str)."""
        _header, _text = self.__read_process()
        return _header

    # -----------------------------------------------------------------------

    def __read_process(self) -> tuple:
        """Return what the process says, and why it failed.

        :return: (tuple) Two texts, both empty when the record does not name a process, and the second one empty
            when the process did not fail

        """
        try:
            _percent, _header, _text, _finished = swappProcess(self.__record.process).read()
        except ValueError as e:
            logging.error(str(e))
            return "", ""
        # Nobody knows what the process did: the user is told that the action failed.
        except OSError as e:
            logging.error("The progress of the process can't be read: {}".format(e))
            return "", self.__view.write_error(swappNotPerformed())

        return _header, _text

    # -----------------------------------------------------------------------

    def __end_process(self) -> bool:
        """Forget the process which has ended, and put in the record why it failed, if so.

        The dictionary which was open, if any, still is when it failed.

        :return: (bool) True if it succeeded

        """
        _header, _text = self.__read_process()
        self.__record.process = ""

        # The loading of a dictionary may have been the process: it is verified whether one is open.
        self.__record.open = self.__model.get_folder().has_dictionary()

        # A text is only written in the progress when the process failed.
        if len(_text) > 0:
            self.__record.shown.failure = _text
            return False

        return True

    # -----------------------------------------------------------------------

    def __end_loading(self) -> str:
        """End the process which has ended, for the page which is asked for then.

        The table shows the dictionary with its syllables if it has some: the
        one which was just loaded has none. It shows what it showed when the
        dictionary could not be loaded.

        :return: (str) The task of the action whose form stays, empty when the dictionary was loaded

        """
        if self.__end_process() is False:
            if self.__get_kind() == action_names.loading:
                return tailorphon_actions.get(self.__record.task).get_name()

            return ""

        self.__record.shown_task = ""
        if self.__model.get_consultation().is_syllabified() is True:
            self.__record.shown_task = tailorphon_actions.syllabify.get_name()

        return ""

    # -----------------------------------------------------------------------
    # Private: what is sent back when the page stays the same
    # -----------------------------------------------------------------------

    def __serialize(self) -> dict:
        """Return what changed in the page, with the nodes of the view.

        :return: (dict) As get_changed() says it

        """
        _shown = self.__record.shown
        _answer = dict()
        _error = self.__view.get_error(self.__record)
        _dialogs = (_shown.question, _shown.conflict, _shown.result)

        # A message replaces everything else, but the form: this one can be shown again with it.
        if len(_error) > 0:
            _answer["error"] = _error
        elif _shown.progress is not None:
            _answer["progress"] = self.__view.get_progress(self.__record).serialize()
            _answer["record"] = self.__record.serialize_page()
        elif _dialogs != (None, None, None):
            _answer["dialog"] = self.__view.get_dialog(self.__record).serialize()
        elif _shown.written is not None:
            _answer.update(self.__serialize_written())
        elif _shown.rows is not None:
            _answer["table"] = self.__view.get_table(self.__record).serialize()
            _answer["record"] = self.__record.serialize_page()
        elif _shown.changed_tokens is not None:
            _answer.update(self.__serialize_rows())

        if len(_shown.form_task) > 0:
            _answer["form"] = self.__view.get_form(self.__record).serialize()

        return _answer

    # -----------------------------------------------------------------------

    def __serialize_written(self) -> dict:
        """Return what is said of a file which was written: its dialog, or what asks for the page to download it.

        :return: (dict)

        """
        _written = self.__record.shown.written

        # The file is to be downloaded: the page has to be requested entirely, because of the signed link.
        if _written.is_downloaded() is True:
            return {"page": self.__record.serialize_written_file(_written.get_name())}

        _answer = {"dialog": self.__view.get_dialog(self.__record).serialize()}

        if self.__record.shown.state is not None:
            _answer["footer"] = self.__view.get_footer(self.__record).serialize()

        return _answer

    # -----------------------------------------------------------------------

    def __serialize_rows(self) -> dict:
        """Return the rows of the tokens which changed, the relevant buttons and the footer.

        A token which was removed has no row.

        :return: (dict)

        """
        _shown = self.__record.shown
        _changed = list()

        for _token in _shown.changed_tokens:
            _rows = self.__view.get_rows(self.__record, _token)
            _changed.append({"token": _token.get_token(), "after": _token.get_after(), "rows": _rows})

        return {
            "rows": _changed,
            "relevant": _shown.relevant,
            "footer": self.__view.get_footer(self.__record).serialize()
        }
