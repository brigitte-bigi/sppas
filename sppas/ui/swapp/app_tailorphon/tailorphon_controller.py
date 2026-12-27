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

from sppas.core.coreutils import sppasTypeError
from sppas.ui import _

from ..services.files import swappFilesManager

from .tailorphon_answer import swappTailorphonAnswer
from .tailorphon_model import swappTailorphonModel
from .tailorphon_record import swappTailorphonRecord
from .tailorphon_view import swappTailorphonView
from .tasks.tailorphon_basetask import swappBaseTask
from .tasks.tailorphon_display import swappDictionaryDisplay
from .tasks.tailorphon_followed import swappFollowedProcess
from .tasks.tailorphon_list import swappTasksList
from .tasks.tailorphon_proposals import swappProposals
from .tasks.tailorphon_relevance import swappRelevance
from .types.tailorphon_actions import swappActions
from .types.tailorphon_shown import swappShown
from .types.tailorphon_tasks import swappTasks

# ---------------------------------------------------------------------------

MSG_NO_DICTIONARY = _("No dictionary of SPPAS is installed. Run Setup to install some.")

# ---------------------------------------------------------------------------


class swappTailorphonController:
    """Read the task a request carries, and answer it.

    It is called once per request, and holds nothing afterward. The model is
    made once the record is rebuilt, with the manager of the provision of
    files, and the name of the folder of the session, which the record
    carries. What a task does is in the class of this task.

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
        self.__process = swappFollowedProcess(self.__record, self.__model)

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
        self.__process = swappFollowedProcess(self.__record, self.__model)

        if self.__process.exists() is False:
            self.__create_task().prepare()

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build its tree from the record.

        The dictionary of the session, the actions which are relevant, the
        one the user asked for and what its form proposes, what SPPAS
        provides, and what the user gave to import a dictionary or to create
        one, are put in the record first. While a long process goes, its
        progress is shown over the page. Once it has ended, the form to
        import a dictionary, to open one or to create one stays when it could
        not be loaded. An action which is not relevant shows nothing. When
        the page is asked for to download a file which was just written, the
        link to this file is shown, over the result it was written with, if
        any.

        """
        _asked = self.__record.get_task()
        if self.is_loading() is True:
            self.__create_task().show_progress(self.__process.get_label())
            _asked = ""
        elif self.__process.exists() is True:
            _asked = self.__end_loading()

        if self.__record.is_open() is True:
            swappDictionaryDisplay(self.__record, self.__model).show_dictionary()
        if self.__record.is_open() is True and len(self.__record.get_written_file()) > 0:
            self.__create_task().download()

        _relevant = self.get_relevant_actions()
        if _asked not in _relevant:
            _asked = ""

        self.__record.show(swappShown.RELEVANT, _relevant)
        if swappTasks.OPEN not in _relevant:
            self.__record.show(swappShown.WHY_NOT_OPEN, MSG_NO_DICTIONARY)
        self.__record.show(swappShown.ASKED, _asked)
        self.__record.show(swappShown.RESOURCES, self.__model.get_resources())
        self.__record.show(swappShown.ORIGIN, self.__record.get_origin())
        if swappActions().has_form(_asked) is True:
            self.__record.show(swappShown.PROPOSED, swappProposals(self.__record, self.__model).get(_asked))
            self.__record.show(swappShown.FORM, _asked)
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
        _task = self.__create_task()
        if self.is_loading() is True:
            _task.show_progress(self.__process.get_label())
        elif self.__process.exists() is False:
            _task.do()
        elif self.__process.end() is True:
            _task.end()

        if self.__record.get_to_be_shown().has(swappShown.ROWS) is True:
            self.__record.show(swappShown.RELEVANT, swappRelevance(self.__record, self.__model).get_buttons())

        return swappTailorphonAnswer(self.__record, self.__view).serialize()

    # -----------------------------------------------------------------------

    def is_loading(self) -> bool:
        """Return True if a long process goes.

        :raises: OSError: The file of the process exists, and it can't be read
        :return: (bool) False when the record names none

        """
        return self.__process.is_running()

    # -----------------------------------------------------------------------

    def get_relevant_actions(self) -> list:
        """Return the tasks of the actions whose preconditions hold (list of str)."""
        return swappRelevance(self.__record, self.__model).get_tasks()

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __create_task(self) -> swappBaseTask:
        """Return the task the request asks for (swappBaseTask)."""
        return swappTasksList.create(self.__record, self.__model)

    # -----------------------------------------------------------------------

    def __end_loading(self) -> str:
        """End the process which has ended, for the page which is asked for then.

        The table shows the dictionary with its syllables if it has some: the
        one which was just loaded has none. It shows what it showed when the
        dictionary could not be loaded.

        :return: (str) The task of the action whose form stays, empty when the dictionary was loaded

        """
        if self.__process.end() is False:
            return self.__create_task().MENU

        self.__record.set_shown_task("")
        if self.__model.is_syllabified() is True:
            self.__record.set_shown_task(swappTasks.SYLLABIFY)

        return ""
