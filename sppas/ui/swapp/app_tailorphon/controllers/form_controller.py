"""
:filename: sppas.ui.swapp.app_tailorphon.controllers.form_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form of an action, and what it proposes.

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

from ..models.criteria import swappCriteria
from ..tailorphon_exc import swappUnknownToken

from .base_controller import swappBaseController

# ---------------------------------------------------------------------------


class swappFormController(swappBaseController):
    """Put in the record the form of an action, with what its fields propose.

    Most of the actions require something of the user: a token, a pronunciation,
    criteria... Their button does not do the action: it asks for its form, and the
    button of this form does the action.

    A form is requested in two situations. The first time, its fields are empty, or
    have their default values. Then, it can be requested again while the user is
    filling it: to get one more criterion or one more pronunciation, or to get the
    pronunciations of the token which was just written. What the user already wrote
    is then put back in the fields.

    """

    def get_proposed(self, task: str) -> dict:
        """Return what the form of an action proposes, by the name of each thing.

        :param task: (str) The task of the action
        :raises: IOError: The dictionary, its state or its history cannot be read
        :return: (dict)

        """
        if task in ("open", "create"):
            return dict()
        if task == "extract":
            return self.__get_criteria()
        if task == "syllabify":
            return {"languages": self.__get_languages()}
        if task == "distribution":
            return {"units": self._model.get_units()}
        if task == "suspicious_pronunciations":
            return {"thresholds": self._model.get_default_thresholds()}
        if task == "restore":
            return {"removed": self._model.read_history().get_removed()}
        return self.__get_token(task)

    # -----------------------------------------------------------------------
    # Protected
    # -----------------------------------------------------------------------

    def _is_relevant(self) -> bool:
        """Override. Return True if the action whose form is asked for is relevant (bool)."""
        return self._record.get_form() in self._dictionary.get_relevant_tasks()

    # -----------------------------------------------------------------------

    def _get_failure(self) -> str:
        """Override. Return the reason when the dictionary can't be read (str)."""
        return "not_read"

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Put in the record the form of the action.

        :raises: swappUnknownToken: The form is shown, and the dictionary does not contain the token
        :raises: IOError: The dictionary cannot be read

        """
        _form = self._record.get_form()
        # The dictionary is read first: the form is not shown if this fails.
        _proposed = self.get_proposed(_form)
        self._record.set_extra("resources", self._model.get_resources())
        self._record.set_extra("proposed", _proposed)
        self._record.set_extra("form", _form)
        if _form in ("change_pronunciation", "remove_pronunciation"):
            # The form is already in the record: it is shown with the message, so that the user can correct
            # the token.
            if len(_proposed["token"]) > 0 and len(_proposed["variants"]) == 0:
                raise swappUnknownToken(_proposed["token"])

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __is_empty(self, task: str) -> bool:
        """Return True if the user asks for the form of an action, which is empty then.

        :param task: (str) The task of the action
        :return: (bool)

        """
        return self._record.get_task() == self._record.get_button_task(task)

    # -----------------------------------------------------------------------

    def __get_criteria(self) -> dict:
        """Return at least one criterion, and what a criterion can be made of.

        :return: (dict) The criteria, what they can bear on, the functions, and which pronunciations are kept

        """
        _criteria = swappCriteria()
        # By default, only the pronunciations which meet the criteria are kept.
        _kept = "matching"
        if self.__is_empty("extract") is False:
            _criteria = self._record.get_criteria()
            if self._record.get_kept() == "all":
                _kept = "all"
        # There is always at least one line to write a criterion.
        if self._record.is_one_more() is True or len(_criteria.get_all()) == 0:
            _criteria.append("token", "exact", "")
        return {
            "criteria": _criteria.get_all(),
            "columns": swappCriteria.get_columns(self._model.is_syllabified()),
            "functions": swappCriteria.get_functions(),
            "kept": _kept
        }

    # -----------------------------------------------------------------------

    def __get_languages(self) -> list:
        """Return the languages SPPAS syllabifies, the one of the dictionary first (list of str)."""
        _language = self._model.read_state().get_language()
        _languages = self._model.get_syll_langlist()
        # The first language of the list is the one the form selects.
        if _language in _languages:
            _languages.remove(_language)
            _languages.insert(0, _language)
        return _languages

    # -----------------------------------------------------------------------

    def __get_token(self, task: str) -> dict:
        """Return what the form of an action on a token proposes.

        :param task: (str) The task of the action
        :raises: IOError: The dictionary cannot be read
        :return: (dict) What the user wrote, the variants they can choose among, and the phonemes of the dictionary

        """
        _proposed = {"token": "", "pronunciation": "", "new_pronunciation": "", "pronunciations": [""],
                     "variants": list(), "phonemes": list()}
        # These actions only require a token, and their form is never requested again.
        if task in ("look_up", "orthographic_neighbors", "pronunciation_neighbors"):
            return _proposed
        # The phonemes are the keys the user can click to write a pronunciation.
        if task in ("add_token", "add_pronunciation", "change_pronunciation"):
            _proposed["phonemes"] = self._model.get_dictionary_phonemes()
        if self.__is_empty(task) is True:
            return _proposed
        _proposed["token"] = self._record.get_token()
        _proposed["pronunciation"] = self._record.get_pronunciation()
        _proposed["new_pronunciation"] = self._record.get_new_pronunciation()
        if task == "add_token":
            _proposed["pronunciations"] = self._record.get_pronunciations()
            if self._record.is_one_more() is True or len(_proposed["pronunciations"]) == 0:
                _proposed["pronunciations"].append("")
        elif task in ("change_pronunciation", "remove_pronunciation"):
            # The user chooses among the pronunciations the token has in the dictionary.
            _found = self._model.look_up(self._record.get_token())
            _proposed["variants"] = [_pronunciation for _token, _pronunciation in _found]
        return _proposed
