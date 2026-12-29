"""
:filename: sppas.ui.swapp.app_tailorphon.models.action.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: An action of the Tailorphon application.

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
from sppas.core.coreutils import sppasValueError

from .action_names import action_names

# ---------------------------------------------------------------------------


class swappAction:
    """Represent an action of the page: what it is, and not how it is done.

    An action has a name, which is the task its button sends. It is in a group of
    the page, and it has a kind, which says which class does it. An action whose
    treatment is not written yet has no kind.

    It also says what the user gives it, what it requires to be available, and
    whether it is a long process. The names which are used are the ones of
    swappActionNames.

    Some actions are done by two tasks. For example, the button of the menu to open
    a dictionary only shows a form, and the button of this form opens it: "open"
    and "tailor" are the two tasks of the same action.

    An action can't be modified: it only has getters.

    :example:
    >>> action = swappAction("look_up", "consultation", "search", ("token",), ("dictionary",))
    >>> action.has_form()
    True
    >>> action.get_button_task()
    "look_up_form"

    """

    def __init__(self, name: str, group: str = "", kind: str = "", given: tuple = tuple(),
                 requirements: tuple = tuple(), is_long: bool = False, other_task: str = ""):
        """Create an action.

        :param name: (str) Its name, which is a task
        :param group: (str) The part of the page its button is in, empty if it is in none
        :param kind: (str) Its kind, empty if its treatment is not written yet
        :param given: (tuple of str) What the user gives it, in the order of its form
        :param requirements: (tuple of str) What has to be available
        :param is_long: (bool) It is done in a long process
        :param other_task: (str) Another task which does it, empty if none
        :raises: sppasTypeError: One of them is of a wrong type
        :raises: sppasValueError: The name is empty, or one of the others is not in action_names

        """
        for _value in (name, group, kind, other_task):
            if isinstance(_value, str) is False:
                raise sppasTypeError(_value, "str")

        for _value in (given, requirements):
            if isinstance(_value, tuple) is False:
                raise sppasTypeError(_value, "tuple")

        if isinstance(is_long, bool) is False:
            raise sppasTypeError(is_long, "bool")

        if len(name) == 0:
            raise sppasValueError("name", name)

        # An action is described with the names of action_names, and with no other.
        _known = list(vars(action_names).values())
        for _value in (group, kind) + given + requirements:
            if len(_value) > 0 and _value not in _known:
                raise sppasValueError("action_names", _value)

        self.__name = name
        self.__group = group
        self.__kind = kind
        self.__given = given
        self.__requirements = requirements
        self.__is_long = is_long
        self.__other_task = other_task

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the action, which is a task (str)."""
        return self.__name

    # -----------------------------------------------------------------------

    def get_other_task(self) -> str:
        """Return another task which does the action, empty if none (str)."""
        return self.__other_task

    # -----------------------------------------------------------------------

    def get_group(self) -> str:
        """Return the part of the page the button of the action is in, empty if none (str)."""
        return self.__group

    # -----------------------------------------------------------------------

    def get_kind(self) -> str:
        """Return the kind of the action, empty if its treatment is not written yet (str)."""
        return self.__kind

    # -----------------------------------------------------------------------

    def get_given(self) -> tuple:
        """Return what the user gives to the action, in the order of its form (tuple of str)."""
        return self.__given

    # -----------------------------------------------------------------------

    def get_requirements(self) -> tuple:
        """Return what has to be available for the action to be relevant (tuple of str)."""
        return self.__requirements

    # -----------------------------------------------------------------------

    def is_long(self) -> bool:
        """Return True if the action is done in a long process (bool)."""
        return self.__is_long

    # -----------------------------------------------------------------------

    def does(self, task: str) -> bool:
        """Return True if a task is one of the action.

        :param task: (str) A task
        :return: (bool)

        """
        return len(task) > 0 and task in (self.__name, self.__other_task)

    # -----------------------------------------------------------------------

    def has_form(self) -> bool:
        """Return True if the action has a form, for the user to give what it requires (bool)."""
        return len(self.__given) > 0

    # -----------------------------------------------------------------------

    def get_form_task(self) -> str:
        """Return the task which asks for the form of the action (str)."""
        return self.__name + "_form"

    # -----------------------------------------------------------------------

    def get_next_form_task(self) -> str:
        """Return the task which asks again for the form, once the user wrote in it (str)."""
        return self.__name + "_next_form"

    # -----------------------------------------------------------------------

    def get_button_task(self) -> str:
        """Return what the button of the action sends: it asks for the form, if there is one (str)."""
        if self.has_form() is True:
            return self.get_form_task()

        return self.__name
