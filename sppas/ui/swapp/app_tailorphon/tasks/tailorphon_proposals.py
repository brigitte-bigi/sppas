"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_proposals.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the forms of the Tailorphon application propose.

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

from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord
from ..types.tailorphon_action import swappAction
from ..types.tailorphon_actions import swappActions
from ..types.tailorphon_columns import swappColumns
from ..types.tailorphon_criteria import swappCriteria
from ..types.tailorphon_criterion import swappCriterion
from ..types.tailorphon_history import swappHistory
from ..types.tailorphon_proposedchange import swappProposedChange
from ..types.tailorphon_proposedcriteria import swappProposedCriteria
from ..types.tailorphon_tasks import swappTasks
from ..types.tailorphon_thresholds import swappThresholds
from ..types.tailorphon_units import swappUnits

# ---------------------------------------------------------------------------


class swappProposals:
    """What the form of each action proposes.

    A form is empty when the user asks for it. It holds what the user wrote
    when it is asked for again, or when the action is done.

    """

    def __init__(self, record: swappTailorphonRecord, model: swappTailorphonModel):
        """Create the proposals of the forms.

        :param record: (swappTailorphonRecord) What the request holds
        :param model: (swappTailorphonModel) The model, which has the dictionary

        """
        self.__record = record
        self.__model = model
        self.__proposals = {
            swappTasks.EXTRACT: self.__get_criteria,
            swappTasks.SYLLABIFY: self.__get_languages,
            swappTasks.DISTRIBUTION: self.__get_units,
            swappTasks.SUSPICIOUS: self.__get_thresholds,
            swappTasks.RESTORE: self.__get_history,
            swappTasks.ADD_TOKEN: self.__get_new_token,
            swappTasks.REMOVE_TOKEN: self.__get_known_token,
            swappTasks.ADD_PRONUNCIATION: self.__get_new_pronunciation,
            swappTasks.CHANGE_PRONUNCIATION: self.__get_changed_pronunciation,
            swappTasks.REMOVE_PRONUNCIATION: self.__get_removed_pronunciation
        }

    # -----------------------------------------------------------------------

    def get(self, task: str):
        """Return what the form of an action proposes.

        :param task: (str) The task of the action
        :raises: IOError: The dictionary, its state or its history cannot be read
        :return: What the form of this action expects, None if it proposes nothing

        """
        if task not in self.__proposals:
            return None

        return self.__proposals[task]()

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __is_first(self, task: str) -> bool:
        """Return True if the user asks for the form of an action, which is empty then.

        :param task: (str) The task of the action
        :return: (bool)

        """
        return self.__record.get_task() == self.__get_action(task).get_form_task()

    # -----------------------------------------------------------------------

    def __is_one_more(self, task: str) -> bool:
        """Return True if the user asks for one more field in the form of an action.

        :param task: (str) The task of the action
        :return: (bool)

        """
        return self.__record.get_task() == self.__get_action(task).get_next_form_task()

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_action(task: str) -> swappAction:
        """Return the action of a task (swappAction)."""
        return swappActions().get_action(task)

    # -----------------------------------------------------------------------

    def __get_criteria(self) -> swappProposedCriteria:
        """Return at least one criterion, and what a criterion can bear on (swappProposedCriteria)."""
        _criteria = swappCriteria()
        if self.__is_first(swappTasks.EXTRACT) is False:
            _criteria = self.__record.get_criteria()
        if self.__is_one_more(swappTasks.EXTRACT) is True or len(_criteria) == 0:
            _criteria.append(swappCriterion())

        return swappProposedCriteria(_criteria, swappColumns().get_compared(self.__model.is_syllabified()))

    # -----------------------------------------------------------------------

    def __get_languages(self) -> list:
        """Return the languages SPPAS syllabifies, the one of the dictionary first (list of str)."""
        _language = self.__model.read_state().get_language()
        _languages = self.__model.get_syll_langlist()
        if _language in _languages:
            _languages.remove(_language)
            _languages.insert(0, _language)

        return _languages

    # -----------------------------------------------------------------------

    def __get_units(self) -> list:
        """Return the units a distribution can be computed over (list of str)."""
        return swappUnits().get_relevant(self.__model.is_syllabified())

    # -----------------------------------------------------------------------

    def __get_thresholds(self) -> swappThresholds:
        """Return the thresholds a pronunciation is suspicious with by default (swappThresholds)."""
        return self.__model.get_default_thresholds()

    # -----------------------------------------------------------------------

    def __get_history(self) -> swappHistory:
        """Return the history of the removals (swappHistory)."""
        return self.__model.read_history()

    # -----------------------------------------------------------------------

    def __get_new_token(self) -> swappProposedChange:
        """Return a token and its pronunciations, one field at least, and the phonemes (swappProposedChange)."""
        _phonemes = tuple(self.__model.get_dictionary_phonemes())
        if self.__is_first(swappTasks.ADD_TOKEN) is True:
            return swappProposedChange(phonemes=_phonemes)

        _pronunciations = self.__record.get_pronunciations()
        if self.__is_one_more(swappTasks.ADD_TOKEN) is True or len(_pronunciations) == 0:
            _pronunciations.append("")

        return swappProposedChange(self.__record.get_token(), pronunciations=tuple(_pronunciations),
                                   phonemes=_phonemes)

    # -----------------------------------------------------------------------

    def __get_known_token(self) -> swappProposedChange:
        """Return the token the user wrote (swappProposedChange)."""
        if self.__is_first(swappTasks.REMOVE_TOKEN) is True:
            return swappProposedChange()

        return swappProposedChange(self.__record.get_token())

    # -----------------------------------------------------------------------

    def __get_new_pronunciation(self) -> swappProposedChange:
        """Return a token, its new pronunciation and the phonemes (swappProposedChange)."""
        _phonemes = tuple(self.__model.get_dictionary_phonemes())
        if self.__is_first(swappTasks.ADD_PRONUNCIATION) is True:
            return swappProposedChange(phonemes=_phonemes)

        return swappProposedChange(self.__record.get_token(), self.__record.get_pronunciation(), phonemes=_phonemes)

    # -----------------------------------------------------------------------

    def __get_changed_pronunciation(self) -> swappProposedChange:
        """Return a token, the choice of its pronunciation, the new one and the phonemes (swappProposedChange)."""
        _phonemes = tuple(self.__model.get_dictionary_phonemes())
        if self.__is_first(swappTasks.CHANGE_PRONUNCIATION) is True:
            return swappProposedChange(phonemes=_phonemes)

        return swappProposedChange(self.__record.get_token(), self.__record.get_pronunciation(),
                                   self.__record.get_new_pronunciation(), variants=self.__get_variants(),
                                   phonemes=_phonemes)

    # -----------------------------------------------------------------------

    def __get_removed_pronunciation(self) -> swappProposedChange:
        """Return a token, and the choice of its pronunciation (swappProposedChange)."""
        if self.__is_first(swappTasks.REMOVE_PRONUNCIATION) is True:
            return swappProposedChange()

        return swappProposedChange(self.__record.get_token(), self.__record.get_pronunciation(),
                                   variants=self.__get_variants())

    # -----------------------------------------------------------------------

    def __get_variants(self) -> tuple:
        """Return the pronunciations of the token the user wrote, none if it is unknown (tuple of str)."""
        return tuple(_pronunciation for _token, _pronunciation in self.__model.look_up(self.__record.get_token()))
