"""
:filename: sppas.ui.swapp.app_tailorphon.controllers.record_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Put in the record what the page of Tailorphon has to show.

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

from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis import sppasDictPronStats

from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from ..models.action_names import action_names
from ..models.actions import tailorphon_actions
from ..models.columns import tailorphon_columns
from ..models.criteria import swappCriteria
from ..models.result import swappResult
from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_extras import tailorphon_extras
from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord

# ---------------------------------------------------------------------------


class swappTailorphonRecordController:
    """Put in the record what the page has to show.

    The main controller does the actions. Whatever the action, the same things have to
    be shown after it, and this class puts them in the record:

        - the dictionary: all its rows, the ones of a single token, or its state, which
          is the name of its file and whether it is saved;
        - the form of an action, with what its fields propose;
        - what a search found;
        - a file which was written for the user.

    It does no action: it asks the model for the data, and it changes none of them.

    """

    def __init__(self, record: swappTailorphonRecord, model: swappTailorphonModel):
        """Create the controller of the record of a request.

        :param record: (swappTailorphonRecord) What the request holds
        :param model: (swappTailorphonModel) The model, which has the dictionary
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(record, swappTailorphonRecord) is False:
            raise sppasTypeError(record, "swappTailorphonRecord")

        if isinstance(model, swappTailorphonModel) is False:
            raise sppasTypeError(model, "swappTailorphonModel")

        self.__record = record
        self.__model = model

    # -----------------------------------------------------------------------
    # The dictionary
    # -----------------------------------------------------------------------

    def show_dictionary(self) -> None:
        """Put in the record the dictionary of the session, and its state.

        When SPPAS has no more the rules it was syllabified with, it is said,
        and the dictionary is shown alone. When it can't be read, it is no
        longer open.

        """
        try:
            self.show_state()
            self.__record.set_extra(tailorphon_extras.pronunciations, self.__get_all_rows())

        # Without its dictionary, the page is shown as if none was open, with the reason.
        except sppasIOError as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.set_extra(tailorphon_extras.error, swappRefusedAction("not_read"))

            self.__record.open = False

    # -----------------------------------------------------------------------

    def show_state(self) -> None:
        """Put in the record the name of the file of the dictionary, and whether it is saved.

        The name of the file is shown with its path when the server is the
        local one, and alone otherwise.

        :raises: sppasIOError: The state of the dictionary cannot be read

        """
        _state = self.__model.get_folder().read_state()
        _filename = _state.get_filename()

        # Online, the path is the one of a folder of the server: it is not shown.
        if swapp_settings.served_locally is False:
            _filename = os.path.basename(_filename)

        self.__record.set_extra(tailorphon_extras.state, {"filename": _filename, "saved": _state.is_saved()})

    # -----------------------------------------------------------------------

    def show_token(self, token: str) -> None:
        """Put in the record the rows of a token, as the dictionary has them now.

        They are given with the token they come after: there is none when they
        are the first ones, and there is no row when the token was removed.

        :param token: (str) The token which changed
        :raises: sppasIOError: The dictionary cannot be read

        """
        _rows = {"token": token, "after": "", "rows": list()}

        # The page replaces only the rows of this token: it needs to know where to insert them if the
        # token is a new one.
        _after = ""
        for _entry in self.__model.get_folder().read_dictionary():
            if _entry == token:
                _rows = {"token": token, "after": _after, "rows": self.__get_rows([token])}

            _after = _entry

        self.__record.set_extra(tailorphon_extras.rows, _rows)

    # -----------------------------------------------------------------------

    def show_removed(self, tokens: list) -> None:
        """Put in the record the tokens which were removed together: they have no more rows.

        :param tokens: (list of str) The removed tokens

        """
        self.__record.set_extra(tailorphon_extras.removed, tokens)

    # -----------------------------------------------------------------------
    # The form of an action
    # -----------------------------------------------------------------------

    def get_proposed(self, task: str) -> dict:
        """Return what the form of an action proposes, by the name of each thing.

        The first time a form is asked for, its fields are empty, or have their
        default values. Then, it is asked for again while the user fills it in:
        what they wrote is put back in the fields.

        :param task: (str) The task of the action
        :raises: sppasIOError: The dictionary, its state or its history cannot be read
        :return: (dict)

        """
        _action = tailorphon_actions.get(task)
        _given = _action.get_given()
        _proposed = dict()

        # The page sends all its fields, even the ones of another form: an empty record gives an empty form.
        _written = self.__record

        if self.__record.task == _action.get_form_task():
            _written = swappTailorphonRecord()

        if action_names.token in _given:
            _proposed["token"] = _written.get_token()

        if action_names.pronunciations in _given:
            _proposed["pronunciations"] = self.__get_pronunciations(_written)
            _proposed["phonemes"] = self.__model.get_consultation().get_dictionary_phonemes()

        if action_names.pronunciation in _given:
            _proposed["pronunciation"] = _written.get_pronunciation()
            _proposed["phonemes"] = self.__model.get_consultation().get_dictionary_phonemes()

        if action_names.variant in _given:
            _proposed["pronunciation"] = _written.get_pronunciation()
            _proposed["variants"] = list()

            # The dictionary is not read when there is nothing to look for in it.
            _token = _written.get_token()
            if len(_token) > 0:
                _proposed["variants"] = self.__model.get_consultation().look_up(_token)

        if action_names.replacement in _given:
            _proposed["new_pronunciation"] = _written.get_new_pronunciation()
            _proposed["phonemes"] = self.__model.get_consultation().get_dictionary_phonemes()

        if action_names.criteria in _given:
            _proposed.update(self.__get_criteria(_written))

        if action_names.rank in _given:
            _history = self.__model.get_folder().read_history()
            _proposed["removed"] = _history.get_removed()

        if action_names.rules_language in _given:
            _proposed["languages"] = self.__get_languages()

        if action_names.ngrams in _given:
            _proposed["units"] = self.__model.get_consultation().get_units()

        if action_names.thresholds in _given:
            _proposed["thresholds"] = self.__model.get_verification().get_default_thresholds()

        if action_names.exported in _given:
            _proposed["exported"] = _written.get_exported()
            _proposed["phonemes"] = len(self.__model.get_consultation().get_phonemes()) > 0
            _proposed["local"] = swapp_settings.served_locally

        return _proposed

    # -----------------------------------------------------------------------

    def show_form(self, task: str, proposed: dict) -> None:
        """Put in the record the form of an action.

        :param task: (str) The task of the action
        :param proposed: (dict) What the form proposes, as get_proposed() returns it

        """
        self.__record.set_extra(tailorphon_extras.proposed, proposed)
        self.__record.set_extra(tailorphon_extras.form, task)

    # -----------------------------------------------------------------------
    # What an action gave
    # -----------------------------------------------------------------------

    def show_result(self, result: swappResult) -> None:
        """Put in the record what a search found, how it can be saved, and if it can become a dictionary.

        :param result: (swappResult) What it found

        """
        # A result with its rows can always be saved. If the rows were only counted, their file can be too
        # large online.
        _accepted = True

        if result.is_counted() is True:
            _accepted = self.__model.get_folder().accepts_size(result.get_size())

        self.__record.set_extra(tailorphon_extras.result, {
            "task": result.get_task(),
            "given": result.get_given(),
            "rows": result.get_rows(),
            "nb_rows": result.get_nb_rows(),
            "counted": result.is_counted(),
            "accepted": _accepted,
            "has_pronunciations": self.__model.get_search().has_pronunciations(result.get_task()),
            "local": swapp_settings.served_locally
        })

    # -----------------------------------------------------------------------

    def show_written(self, filename: str) -> None:
        """Put in the record a file which was written for the user, and the address it is downloaded at.

        :param filename: (str) Name of the file, with its path

        """
        _written = {"filename": filename, "address": self.__model.get_provision().get_address(filename)}
        self.__record.set_extra(tailorphon_extras.written, _written)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __get_all_rows(self) -> list:
        """Return the rows of the dictionary.

        :raises: sppasIOError: The dictionary cannot be read
        :return: (list of tuple) One string per column each

        """
        _dictionary = self.__model.get_folder().read_dictionary()
        _tokens = list(_dictionary)


        try:
            return self.__get_rows(_tokens)

        # The syllables can't be written, but the dictionary is still valid: it is shown without them.
        except (sppasKeyError, sppasValueError) as e:
            logging.error("The syllables of the dictionary can't be shown: {}".format(e))
            self.__record.set_extra(tailorphon_extras.error, swappRefusedAction("no_rules"))

            self.__record.shown_task = ""

        return self.__get_rows(_tokens)

    # -----------------------------------------------------------------------

    def __get_rows(self, tokens: list) -> list:
        """Return the rows of tokens of the dictionary.

        :param tokens: (list of str) The tokens
        :raises: sppasIOError: The dictionary or its syllables cannot be read
        :raises: sppasKeyError: The table shows the syllables, and there is none
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :return: (list of tuple) A token and one of its pronunciations each, with its syllables if they are shown

        """
        if self.__record.shown_task == tailorphon_actions.syllabify.get_name():
            return self.__model.get_consultation().get_syllabified(tokens)

        _dictionary = self.__model.get_folder().read_dictionary()
        _stats = sppasDictPronStats(_dictionary)

        _rows = list()
        for _token in tokens:
            _rows.extend(_stats.get_pronunciations(_token))

        return _rows

    # -----------------------------------------------------------------------

    def __get_pronunciations(self, written: swappTailorphonRecord) -> list:
        """Return the pronunciations of the new token, with one field at least to write one.

        :param written: (swappTailorphonRecord) What the user wrote
        :return: (list of str)

        """
        _pronunciations = written.get_pronunciations()
        if written.is_one_more() is True or len(_pronunciations) == 0:
            _pronunciations.append("")

        return _pronunciations

    # -----------------------------------------------------------------------

    def __get_criteria(self, written: swappTailorphonRecord) -> dict:
        """Return at least one criterion, and what a criterion can be made of.

        :param written: (swappTailorphonRecord) What the user wrote
        :return: (dict) The criteria, what they can bear on, the functions, and which pronunciations are kept

        """
        # There is always at least one line to write a criterion.
        _criteria = written.get_criteria()
        if written.is_one_more() is True or len(_criteria.get_all()) == 0:
            _criteria.append(tailorphon_columns.token, "exact", "")

        # By default, only the pronunciations which meet the criteria are kept.
        _kept = "matching"

        if written.get_kept() == "all":
            _kept = "all"

        # A criterion can bear on the syllables only if the dictionary has some.
        _is_syllabified = self.__model.get_consultation().is_syllabified()

        return {
            "criteria": _criteria.get_all(),
            "columns": swappCriteria.get_columns(_is_syllabified),
            "functions": swappCriteria.get_functions(),
            "kept": _kept
        }

    # -----------------------------------------------------------------------

    def __get_languages(self) -> list:
        """Return the languages SPPAS syllabifies, the one of the dictionary first.

        :raises: sppasIOError: The state of the dictionary cannot be read
        :return: (list of str)

        """
        _state = self.__model.get_folder().read_state()
        _language = _state.get_language()
        _languages = self.__model.get_consultation().get_syll_langlist()

        # The first language of the list is the one the form selects.
        if _language in _languages:
            _languages.remove(_language)
            _languages.insert(0, _language)

        return _languages
