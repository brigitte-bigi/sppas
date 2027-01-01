"""
:filename: sppas.ui.swapp.app_tailorphon.records.shown.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the page has to show.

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

from sppas.core.coreutils import sppasTypeError

from ..tailorphon_exc import swappRefusal

from .conflict import swappConflict
from .dictionary_footer import swappDictionaryFooter
from .found import swappFound
from .progress import swappProgress
from .question import swappQuestion
from .resources import swappResources
from .written_file import swappWrittenFile

# ---------------------------------------------------------------------------


class swappShown:
    """What the page has to show.

    The controllers put each thing to be shown here, and the views read it. A thing which
    does not have to be shown is None. Two things are always known: the actions which are
    relevant, and the one the user asked for.

    """

    def __init__(self):
        """Create it with nothing to be shown."""
        self.__relevant = list()
        self.__asked = ""
        self.__form_task = ""
        self.__form = None
        self.__failure = ""
        self.__resources = None
        self.__rows = None
        self.__state = None
        self.__changed_tokens = None
        self.__result = None
        self.__question = None
        self.__conflict = None
        self.__written = None
        self.__error = None
        self.__progress = None

    # -----------------------------------------------------------------------
    # The actions
    # -----------------------------------------------------------------------

    def get_relevant(self) -> list:
        """Return the tasks of the actions which are relevant (list)."""
        return self.__relevant

    # -----------------------------------------------------------------------

    def set_relevant(self, relevant: list) -> None:
        """Set the tasks of the actions which are relevant.

        :param relevant: (list of str) The tasks
        :raises: sppasTypeError: It is not a list

        """
        self.__relevant = swappShown.__verify(relevant, list)

    # -----------------------------------------------------------------------

    def get_asked(self) -> str:
        """Return the task of the action the user asked for, empty if none (str)."""
        return self.__asked

    # -----------------------------------------------------------------------

    def set_asked(self, asked: str) -> None:
        """Set the task of the action the user asked for.

        :param asked: (str) The task, empty if none
        :raises: sppasTypeError: It is not a string

        """
        self.__asked = swappShown.__verify(asked, str)

    # -----------------------------------------------------------------------
    # The form of an action
    # -----------------------------------------------------------------------

    def get_form_task(self) -> str:
        """Return the task of the action whose form is shown, empty if none (str)."""
        return self.__form_task

    # -----------------------------------------------------------------------

    def get_form(self):
        """Return the form of the action, as the controller made it, None if no form is shown."""
        return self.__form

    # -----------------------------------------------------------------------

    def set_form(self, task: str, form) -> None:
        """Set the form of an action.

        :param task: (str) The task of the action
        :param form: (swappActionForm|swappCriteriaForm|swappFileForm) Its form
        :raises: sppasTypeError: The task is not a string

        """
        self.__form_task = swappShown.__verify(task, str)
        self.__form = form

    # -----------------------------------------------------------------------
    # What is shown only if it has to be
    # -----------------------------------------------------------------------

    def get_resources(self) -> swappResources | None:
        """Return what SPPAS and the computer provide (swappResources|None)."""
        return self.__resources

    # -----------------------------------------------------------------------

    def set_resources(self, resources: swappResources) -> None:
        """Set what SPPAS and the computer provide.

        :param resources: (swappResources) What is to be shown
        :raises: sppasTypeError: It is of a wrong type

        """
        self.__resources = swappShown.__verify(resources, swappResources)

    # -----------------------------------------------------------------------

    def get_rows(self) -> list | None:
        """Return the rows of the dictionary (list|None)."""
        return self.__rows

    # -----------------------------------------------------------------------

    def set_rows(self, rows: list) -> None:
        """Set the rows of the dictionary.

        :param rows: (list) What is to be shown
        :raises: sppasTypeError: It is of a wrong type

        """
        self.__rows = swappShown.__verify(rows, list)

    # -----------------------------------------------------------------------

    def get_state(self) -> swappDictionaryFooter | None:
        """Return what the footer of the dictionary says (swappDictionaryFooter|None)."""
        return self.__state

    # -----------------------------------------------------------------------

    def set_state(self, state: swappDictionaryFooter) -> None:
        """Set what the footer of the dictionary says.

        :param state: (swappDictionaryFooter) What is to be shown
        :raises: sppasTypeError: It is of a wrong type

        """
        self.__state = swappShown.__verify(state, swappDictionaryFooter)

    # -----------------------------------------------------------------------

    def get_changed_tokens(self) -> list | None:
        """Return the tokens which were changed (list|None)."""
        return self.__changed_tokens

    # -----------------------------------------------------------------------

    def set_changed_tokens(self, changed_tokens: list) -> None:
        """Set the tokens which were changed.

        :param changed_tokens: (list) What is to be shown
        :raises: sppasTypeError: It is of a wrong type

        """
        self.__changed_tokens = swappShown.__verify(changed_tokens, list)

    # -----------------------------------------------------------------------

    def get_result(self) -> swappFound | None:
        """Return what a search found (swappFound|None)."""
        return self.__result

    # -----------------------------------------------------------------------

    def set_result(self, result: swappFound) -> None:
        """Set what a search found.

        :param result: (swappFound) What is to be shown
        :raises: sppasTypeError: It is of a wrong type

        """
        self.__result = swappShown.__verify(result, swappFound)

    # -----------------------------------------------------------------------

    def get_question(self) -> swappQuestion | None:
        """Return what is asked before something is replaced or removed (swappQuestion|None)."""
        return self.__question

    # -----------------------------------------------------------------------

    def set_question(self, question: swappQuestion) -> None:
        """Set what is asked before something is replaced or removed.

        :param question: (swappQuestion) What is to be shown
        :raises: sppasTypeError: It is of a wrong type

        """
        self.__question = swappShown.__verify(question, swappQuestion)

    # -----------------------------------------------------------------------

    def get_conflict(self) -> swappConflict | None:
        """Return the token to restore the dictionary has with other pronunciations (swappConflict|None)."""
        return self.__conflict

    # -----------------------------------------------------------------------

    def set_conflict(self, conflict: swappConflict) -> None:
        """Set the token to restore the dictionary has with other pronunciations.

        :param conflict: (swappConflict) What is to be shown
        :raises: sppasTypeError: It is of a wrong type

        """
        self.__conflict = swappShown.__verify(conflict, swappConflict)

    # -----------------------------------------------------------------------

    def get_written(self) -> swappWrittenFile | None:
        """Return the file which was written for the user (swappWrittenFile|None)."""
        return self.__written

    # -----------------------------------------------------------------------

    def set_written(self, written: swappWrittenFile) -> None:
        """Set the file which was written for the user.

        :param written: (swappWrittenFile) What is to be shown
        :raises: sppasTypeError: It is of a wrong type

        """
        self.__written = swappShown.__verify(written, swappWrittenFile)

    # -----------------------------------------------------------------------

    def get_error(self) -> swappRefusal | None:
        """Return why the action is refused, or why it failed (swappRefusal|None)."""
        return self.__error

    # -----------------------------------------------------------------------

    def set_error(self, error: swappRefusal) -> None:
        """Set why the action is refused, or why it failed.

        :param error: (swappRefusal) What is to be shown
        :raises: sppasTypeError: It is of a wrong type

        """
        self.__error = swappShown.__verify(error, swappRefusal)

    # -----------------------------------------------------------------------

    def get_progress(self) -> swappProgress | None:
        """Return the progress of the long process which goes (swappProgress|None)."""
        return self.__progress

    # -----------------------------------------------------------------------

    def set_progress(self, progress: swappProgress) -> None:
        """Set the progress of the long process which goes.

        :param progress: (swappProgress) What is to be shown
        :raises: sppasTypeError: It is of a wrong type

        """
        self.__progress = swappShown.__verify(progress, swappProgress)

    # -----------------------------------------------------------------------

    def get_failure(self) -> str:
        """Return what a process which failed says, empty if none did (str)."""
        return self.__failure

    # -----------------------------------------------------------------------

    def set_failure(self, failure: str) -> None:
        """Set what a process which failed says.

        :param failure: (str) Its text
        :raises: sppasTypeError: It is not a string

        """
        self.__failure = swappShown.__verify(failure, str)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __verify(value, expected: type):
        """Return a value, once its type is verified.

        :param value: The value
        :param expected: (type) Its type
        :raises: sppasTypeError: It is of another type
        :return: The value

        """
        if isinstance(value, expected) is False:
            raise sppasTypeError(value, expected.__name__)

        return value

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    relevant = property(get_relevant, set_relevant)
    asked = property(get_asked, set_asked)
    resources = property(get_resources, set_resources)
    rows = property(get_rows, set_rows)
    state = property(get_state, set_state)
    changed_tokens = property(get_changed_tokens, set_changed_tokens)
    result = property(get_result, set_result)
    question = property(get_question, set_question)
    conflict = property(get_conflict, set_conflict)
    written = property(get_written, set_written)
    error = property(get_error, set_error)
    progress = property(get_progress, set_progress)
    failure = property(get_failure, set_failure)
    form_task = property(get_form_task, None)
    form = property(get_form, None)
