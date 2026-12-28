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

from sppas.core.coreutils import sppasTypeError

from sppas.ui.swapp.services.files import swappFilesManager
from sppas.ui.swapp.services.process import PROCESS_FIELD
from sppas.ui.swapp.services.process import swappProcess
from sppas.ui.swapp.services.process import swappProcessManager
from sppas.ui.swapp.services.process import swappProcessProgress

from .controllers.base_controller import swappBaseController
from .controllers.consultation_controller import swappConsultationController
from .controllers.dictionary_controller import swappDictionaryController
from .controllers.form_controller import swappFormController
from .controllers.loading_controller import swappLoadingController
from .controllers.modification_controller import swappModificationController
from .controllers.saving_controller import swappSavingController
from .tailorphon_exc import swappRefusal
from .tailorphon_exc import swappRefusedAction
from .tailorphon_model import swappTailorphonModel
from .tailorphon_record import swappTailorphonRecord
from .tailorphon_view import swappTailorphonView

# ---------------------------------------------------------------------------


class swappTailorphonController:
    """Answer a request: the main controller of Tailorphon.

    It is created for each request, with the view, and with the manager of the
    service of files. It builds the record from what the page sent, and the model from
    the folder of the session. Nothing remains afterward in the server.

    There are two kinds of requests:

        - the whole page is requested: handle(), then populate_view();
        - an action leaves the page the same: handle(), then get_changed(), which only
          returns what changed. The script of the page updates it.

    The action itself is done by the controller of its kind, which only knows the
    record and the model. This class is the only one which has both the model and the
    view. When an action needs texts, for its long process or for a CSV file, they are
    asked to the view here.

    It is also this class which starts the long processes and which follows them. The
    page asks where a process stands by itself: it reads the progress directly, and
    sends the task again once it has ended.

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
        self.__model = swappTailorphonModel(manager, "")

    # -----------------------------------------------------------------------

    def handle(self, events: dict) -> None:
        """Rebuild the record from what a page sent, and prepare the page its task requires.

        The task itself is done by get_changed(). While a long process goes,
        or when it has ended, nothing is prepared.

        :param events: (dict) What a page sent

        """
        self.__record = swappTailorphonRecord()
        self.__record.parse(events)
        self.__model = swappTailorphonModel(self.__manager, self.__record.get_deposit_folder())
        # If the page follows a process, the task is the one which started it: it must not be started
        # twice.
        if len(self.__record.get_process()) == 0:
            self.__get_action_controller().prepare()
            self.__start_process()

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build its tree from the record.

        The dictionary of the session, the actions which are relevant, the
        one the user asked for and what its form proposes, and what SPPAS
        provides, are put in the record first. While a long process goes, its
        progress is shown over the page. Once it has ended, the form to
        import a dictionary, to open one or to create one stays when it could
        not be loaded. An action which is not relevant shows nothing. When
        the page is asked for to download a file which was just written, the
        link to this file is shown, over the result it was written with, if
        any.

        """
        _asked = self.__record.get_task()
        if self.is_loading() is True:
            self.__get_action_controller().show_progress(self.__get_process_label())
            _asked = ""
        elif len(self.__record.get_process()) > 0:
            # The process has ended. If it failed, the form of its action stays in the page.
            _asked = self.__end_loading()
        if self.__record.is_open() is True:
            swappDictionaryController(self.__record, self.__model).show_dictionary()
        if self.__record.is_open() is True and len(self.__record.get_written_file()) > 0:
            self.__get_action_controller().download()
        # The available actions are known only now: they depend on the dictionary.
        _relevant = self.get_relevant_actions()
        if _asked not in _relevant:
            _asked = ""
        self.__record.set_extra("relevant", _relevant)
        self.__record.set_extra("asked", _asked)
        self.__record.set_extra("resources", self.__model.get_resources())
        if self.__record.has_form(_asked) is True:
            _form = swappFormController(self.__record, self.__model)
            self.__record.set_extra("proposed", _form.get_proposed(_asked))
            self.__record.set_extra("form", _asked)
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
        When the dictionary or a result is saved, a dialog says where, and the
        footer is given for the dictionary; the first time an imported one is
        saved, the form which asks for its file is given; before something is
        replaced, a dialog asks it. Online, what is saved is downloaded: the
        whole page has to be asked for, since WhakerPy signs the address of a
        link in a page, and in nothing else.

        :return: (dict) The form under "form", or the dialog under "dialog", with "footer" if the dictionary was
            saved, or the dialog of the progress under "progress", or the table under "table", both with what the
            page transmits from then on under "record", or what was changed under "rows", "relevant" and "footer",
            with "form" and "info" if any, or what is sent to ask for the whole page under "page"; what was refused
            or failed under "error"

        """
        _controller = self.__get_action_controller()
        if self.is_loading() is True:
            _controller.show_progress(self.__get_process_label())
        elif len(self.__record.get_process()) == 0:
            self.__do(_controller)
        # The process has ended. If it failed, the reason is already in the record.
        elif self.__end_process() is True:
            _controller.end()
        # The dictionary was changed: some actions may be available from now on, or no longer.
        if "rows" in self.__record.get_extras():
            _dictionary = swappDictionaryController(self.__record, self.__model)
            self.__record.set_extra("relevant", _dictionary.get_relevant_buttons())
        return self.__serialize()

    # -----------------------------------------------------------------------

    def is_loading(self) -> bool:
        """Return True if a long process goes.

        It is read in the file of the process the record names.

        :raises: OSError: The file of the process exists, and it can't be read
        :return: (bool) False when the record names none

        """
        return len(swappProcessManager.get_running_name({PROCESS_FIELD: self.__record.get_process()})) > 0

    # -----------------------------------------------------------------------

    def get_relevant_actions(self) -> list:
        """Return the tasks of the actions whose preconditions hold (list of str)."""
        return swappDictionaryController(self.__record, self.__model).get_relevant_tasks()

    # -----------------------------------------------------------------------
    # Private: the action of the request
    # -----------------------------------------------------------------------

    def __get_action_controller(self) -> swappBaseController:
        """Return the controller of the action the request asks for.

        :return: (swappBaseController) The one which does nothing when the action is unknown, or not written yet

        """
        _task = self.__record.get_task()
        if len(self.__record.get_form()) > 0:
            return swappFormController(self.__record, self.__model)
        if _task in ("import", "tailor", "tailor_file", "create_dictionary"):
            return swappLoadingController(self.__record, self.__model)
        if _task == "syllabify" or _task in self.__model.get_searches():
            return swappConsultationController(self.__record, self.__model)
        if _task in ("add_token", "remove_token", "add_pronunciation", "change_pronunciation",
                     "remove_pronunciation", "restore"):
            return swappModificationController(self.__record, self.__model)
        if _task in ("save", "save_as", "save_result"):
            return swappSavingController(self.__record, self.__model)
        return swappBaseController(self.__record, self.__model)

    # -----------------------------------------------------------------------
    # Private: what the view writes for an action
    # -----------------------------------------------------------------------

    def __do(self, controller: swappBaseController) -> None:
        """Do the action of the request, with the texts of the view it requires.

        :param controller: (swappBaseController) The controller of the action

        """
        # A search and the saving of its result need the names of the columns of its table.
        _search = self.__record.get_task()
        if _search == "save_result":
            _search = self.__record.get_result_task()
        if _search in self.__model.get_searches():
            self.__record.set_extra("columns", self.__view.get_columns(_search))
        controller.do()
        # The action has put a result to save in the record: its table is written by the view.
        if "saving" in self.__record.get_extras():
            controller.write_table(self.__view.get_result_table(self.__record))
        self.__start_process()

    # -----------------------------------------------------------------------

    def __start_process(self) -> None:
        """Start the long process the action put in the record, if any, and put in the record its progress."""
        if "process" not in self.__record.get_extras():
            return
        _asked = self.__record.get_extras()["process"]
        _given = (_asked["operation"], _asked["given"], self.__view.get_header(self.__record), _asked["failure"],
                  self.__view)
        try:
            _process = swappProcess.start(swappTailorphonController.__perform, _given)
        except OSError as e:
            logging.error("The process could not be started: {}".format(e))
            self.__record.set_extra("error", swappRefusedAction("not_performed"))
            return
        self.__record.set_process(_process.get_name())
        # The controller of the action knows what the page has to ask for once the process has ended.
        self.__get_action_controller().show_progress(self.__view.get_label(self.__record))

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
    # Private: the long process the page follows
    # -----------------------------------------------------------------------

    def __get_process_label(self) -> str:
        """Return what the progress of the process measures, as the process says it (str)."""
        _percent, _header, _text, _finished = swappProcess(self.__record.get_process()).read()
        return _header

    # -----------------------------------------------------------------------

    def __end_process(self) -> bool:
        """Forget the process which has ended, and put in the record why it failed, if so.

        The dictionary which was open, if any, still is when it failed.

        :return: (bool) True if it succeeded

        """
        try:
            _percent, _header, _text, _finished = swappProcess(self.__record.get_process()).read()
        except ValueError as e:
            logging.error(str(e))
            _text = ""
        self.__record.set_process("")
        # The loading of a dictionary may have been the process: it is verified whether one is open.
        self.__record.set_open(self.__model.has_dictionary())
        # A text is only written in the progress when the process failed.
        if len(_text) > 0:
            self.__record.set_extra("failure", _text)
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
            return self.__get_action_controller().get_menu_task()
        self.__record.set_shown_task("")
        if self.__model.is_syllabified() is True:
            self.__record.set_shown_task("syllabify")
        return ""

    # -----------------------------------------------------------------------
    # Private: what is sent back when the page stays the same
    # -----------------------------------------------------------------------

    def __serialize(self) -> dict:
        """Return what changed in the page, with the nodes of the view.

        :return: (dict) As get_changed() says it

        """
        _shown = self.__record.get_extras()
        _answer = dict()
        _error = self.__view.get_error(self.__record)
        # A message replaces everything else, but the form: this one can be shown again with it.
        if len(_error) > 0:
            _answer["error"] = _error
        elif "progress" in _shown:
            _answer["progress"] = self.__view.get_progress(self.__record).serialize()
            _answer["record"] = self.__record.serialize_page()
        elif "question" in _shown or "result" in _shown:
            _answer["dialog"] = self.__view.get_dialog(self.__record).serialize()
        elif "written" in _shown:
            _answer.update(self.__serialize_written())
        elif "pronunciations" in _shown:
            _answer["table"] = self.__view.get_table(self.__record).serialize()
            _answer["record"] = self.__record.serialize_page()
        elif "rows" in _shown:
            _answer.update(self.__serialize_rows())
        if "form" in _shown:
            _answer["form"] = self.__view.get_form(self.__record).serialize()
        return _answer

    # -----------------------------------------------------------------------

    def __serialize_written(self) -> dict:
        """Return what is said of a file which was written: its dialog, or what asks for the page to download it.

        :return: (dict)

        """
        _shown = self.__record.get_extras()
        # The file is to be downloaded: the page has to be requested entirely, because of the signed link.
        if len(_shown["written"]["address"]) > 0:
            _name = os.path.basename(_shown["written"]["filename"])
            return {"page": self.__record.serialize_written_file(_name)}
        _answer = {"dialog": self.__view.get_dialog(self.__record).serialize()}
        if "state" in _shown:
            _answer["footer"] = self.__view.get_footer(self.__record).serialize()
        return _answer

    # -----------------------------------------------------------------------

    def __serialize_rows(self) -> dict:
        """Return the rows of the token which changed, the relevant buttons, the footer, and what is said, if any.

        :return: (dict)

        """
        _shown = self.__record.get_extras()
        _rows = {"token": _shown["rows"]["token"], "after": _shown["rows"]["after"],
                 "rows": self.__view.get_rows(self.__record)}
        _answer = {
            "rows": [_rows],
            "relevant": _shown["relevant"],
            "footer": self.__view.get_footer(self.__record).serialize()
        }
        _info = self.__view.get_info(self.__record)
        if len(_info) > 0:
            _answer["info"] = _info
        return _answer
