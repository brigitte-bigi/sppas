"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_actions.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The actions on the dictionary of the Tailorphon application.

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

from sppas.core.coreutils import sppasKeyError
from sppas.ui import _

from .tailorphon_action import swappAction
from .tailorphon_enumeration import swappEnumeration
from .tailorphon_tasks import swappTasks

# ---------------------------------------------------------------------------


class swappActions(swappEnumeration):
    """The functional domains, in their order, each with its actions."""

    def __init__(self):
        """Create the domains, and their actions."""
        super(swappActions, self).__init__({
            "consultation": _("Consultation"),
            "modification": _("Modification"),
            "verification": _("Verification"),
            "suggestion": _("Suggestion"),
            "rules": _("Phonological rules"),
            "corpus": _("Corpus")
        })
        self.__actions = {
            "consultation": (
                swappAction(swappTasks.LOOK_UP, _("Look up a token"), form=True),
                swappAction(swappTasks.EXTRACT, _("Extract the tokens that meet criteria"), form=True,
                            next_form=True, criteria=True),
                swappAction(swappTasks.SYLLABIFY, _("Syllabify the dictionary"), form=True),
                swappAction(swappTasks.REWRITE,
                            _("See the pronunciations in a representation or by a phonetic feature")),
                swappAction(swappTasks.DISTRIBUTION, _("Compute a distribution"), form=True),
                swappAction(swappTasks.HOMOPHONES, _("Find the homophones")),
                swappAction(swappTasks.MINIMAL_PAIRS, _("Find the minimal pairs")),
                swappAction(swappTasks.ORTHOGRAPHIC_NEIGHBORS, _("Look up the orthographic neighbors of a token"),
                            form=True),
                swappAction(swappTasks.PRONUNCIATION_NEIGHBORS, _("Look up the pronunciation neighbors of a token"),
                            form=True)
            ),
            "modification": (
                swappAction(swappTasks.ADD_TOKEN, _("Add a token"), form=True, next_form=True),
                swappAction(swappTasks.REMOVE_TOKEN, _("Remove a token"), form=True),
                swappAction(swappTasks.REMOVE_TOKENS, _("Remove the tokens that meet criteria")),
                swappAction(swappTasks.ADD_PRONUNCIATION, _("Add a pronunciation to a token"), form=True),
                swappAction(swappTasks.CHANGE_PRONUNCIATION, _("Change a pronunciation of a token"), form=True,
                            next_form=True),
                swappAction(swappTasks.REMOVE_PRONUNCIATION, _("Remove a pronunciation of a token"), form=True,
                            next_form=True),
                swappAction(swappTasks.REMOVE_PRONUNCIATIONS, _("Remove the pronunciations that meet criteria")),
                swappAction(swappTasks.RESTORE, _("Restore a token"), form=True)
            ),
            "verification": (
                swappAction(swappTasks.SUSPICIOUS, _("Find the suspicious pronunciations"), form=True),
                swappAction(swappTasks.WITHOUT_PRONUNCIATION,
                            _("Find the words of the lexicon that have no pronunciation"))
            ),
            "suggestion": (
                swappAction(swappTasks.SUGGEST, _("Obtain suggested pronunciations for a token")),
            ),
            "rules": (
                swappAction(swappTasks.WRITE_RULE, _("Write a phonological rule")),
                swappAction(swappTasks.APPLY_RULES, _("Add the pronunciations the rules produce"))
            ),
            "corpus": (
                swappAction(swappTasks.MISSING_TOKENS,
                            _("Find the tokens of the corpus that are not in the dictionary")),
                swappAction(swappTasks.FAKED_SPELLINGS, _("Add the faked spellings that occur often")),
                swappAction(swappTasks.CHOSEN_VARIANTS, _("Find the variants the alignment chose"))
            )
        }

    # -----------------------------------------------------------------------

    def get_actions(self, domain: str) -> list:
        """Return the actions of a domain.

        :param domain: (str) A domain
        :raises: sppasKeyError: Unknown domain
        :return: (list of swappAction) In the order they are shown

        """
        if domain not in self:
            raise sppasKeyError("domain", domain)

        return list(self.__actions[domain])

    # -----------------------------------------------------------------------

    def get_all(self) -> list:
        """Return the actions of all the domains (list of swappAction)."""
        _all = list()
        for _domain in self:
            _all.extend(self.__actions[_domain])

        return _all

    # -----------------------------------------------------------------------

    def get_action(self, task: str) -> swappAction:
        """Return the action of a task.

        :param task: (str) A task
        :raises: sppasKeyError: The task is not the one of an action on the dictionary
        :return: (swappAction)

        """
        for _action in self.get_all():
            if _action.get_name() == task:
                return _action

        raise sppasKeyError("task", task)

    # -----------------------------------------------------------------------

    def has_form(self, task: str) -> bool:
        """Return True if a task is the one of an action which is given something.

        :param task: (str) A task
        :return: (bool)

        """
        return any(_action.get_name() == task and _action.has_form() is True for _action in self.get_all())

    # -----------------------------------------------------------------------

    def get_domain_of(self, task: str) -> str:
        """Return the domain of the action of a task.

        :param task: (str) A task
        :return: (str) Empty if the task is not the one of an action on the dictionary

        """
        for _domain in self:
            for _action in self.__actions[_domain]:
                if _action.get_name() == task:
                    return _domain

        return ""

    # -----------------------------------------------------------------------

    def get_action_of_form(self, task: str) -> str:
        """Return the action whose form a task asks for.

        :param task: (str) A task
        :return: (str) The task of the action, empty if no form is asked for

        """
        for _action in self.get_all():
            if _action.asks_for_form(task) is True:
                return _action.get_name()

        return ""

    # -----------------------------------------------------------------------

    def get_action_of_any(self, task: str) -> str:
        """Return the action a task asks for when one criterion is enough.

        :param task: (str) A task
        :return: (str) The task of the action, empty if there is none

        """
        for _action in self.get_all():
            if _action.has_criteria() is True and _action.get_any_task() == task:
                return _action.get_name()

        return ""
