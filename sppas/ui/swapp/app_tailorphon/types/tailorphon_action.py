"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_action.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: An action on the dictionary of the Tailorphon application.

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

class swappAction:
    """An action on the dictionary: its task, its text, and what it is given.

    An action which is given something has a form, which is asked for with a
    task of its own. Some of these forms are asked for again, once the user
    wrote in them. An action which is given criteria has one more task, for
    the case where one of them is enough.

    """

    def __init__(self, name: str, text: str, form: bool = False, next_form: bool = False, criteria: bool = False):
        """Create an action.

        :param name: (str) The task of the action, one of swappTasks
        :param text: (str) What the action does
        :param form: (bool) The action is given something
        :param next_form: (bool) Its form is asked for again, once the user wrote in it
        :param criteria: (bool) The action is given criteria

        """
        self.__name = name
        self.__text = text
        self.__form = form
        self.__next_form = next_form
        self.__criteria = criteria

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the task of the action (str)."""
        return self.__name

    # -----------------------------------------------------------------------

    def get_text(self) -> str:
        """Return what the action does (str)."""
        return self.__text

    # -----------------------------------------------------------------------

    def has_form(self) -> bool:
        """Return True if the action is given something (bool)."""
        return self.__form

    # -----------------------------------------------------------------------

    def has_criteria(self) -> bool:
        """Return True if the action is given criteria (bool)."""
        return self.__criteria

    # -----------------------------------------------------------------------

    def get_form_task(self) -> str:
        """Return the task which asks for the form, empty if there is none (str)."""
        if self.__form is True:
            return self.__name + "_form"

        return ""

    # -----------------------------------------------------------------------

    def get_next_form_task(self) -> str:
        """Return the task which asks for the form again, empty if there is none (str)."""
        if self.__next_form is True:
            return self.__name + "_next_form"

        return ""

    # -----------------------------------------------------------------------

    def get_any_task(self) -> str:
        """Return the task sent when one criterion is enough, empty if there is none (str)."""
        if self.__criteria is True:
            return self.__name + "_any"

        return ""

    # -----------------------------------------------------------------------

    def get_button_task(self) -> str:
        """Return the task the button of the action sends: its form, if it has one (str)."""
        if self.__form is True:
            return self.get_form_task()

        return self.__name

    # -----------------------------------------------------------------------

    def asks_for_form(self, task: str) -> bool:
        """Return True if a task asks for the form of the action.

        :param task: (str) A task
        :return: (bool)

        """
        return len(task) > 0 and task in (self.get_form_task(), self.get_next_form_task())
