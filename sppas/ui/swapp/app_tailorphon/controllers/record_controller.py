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
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis import sppasDictPronStats

from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from ..models.action_names import action_names
from ..models.actions import tailorphon_actions
from ..models.criteria import swappCriteria
from ..models.result import swappResult
from ..records.action_form import swappActionForm
from ..records.changed_token import swappChangedToken
from ..records.criteria_form import swappCriteriaForm
from ..records.dictionary_footer import swappDictionaryFooter
from ..records.file_form import swappFileForm
from ..records.found import swappFound
from ..records.resources import swappResources
from ..records.written_file import swappWrittenFile
from ..tailorphon_exc import swappDictionaryNotRead
from ..tailorphon_exc import swappNoRules
from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord

# ---------------------------------------------------------------------------


class swappTailorphonRecordController:
    """Put in the record what the page has to show.

    The main controller does the actions. Whatever the action, the same things have to
    be shown after it, and this class puts them in the record:

        - the dictionary: all its rows, the ones of a single token, or its state, which
          is the name of its file and whether it is saved;
        - what SPPAS and the computer provide to load a dictionary;
        - the form of an action, with what the user can choose in it;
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
            self.__record.shown.rows = self.__get_all_rows()

        # Without its dictionary, the page is shown as if none was open, with the reason.
        except sppasIOError as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.shown.error = swappDictionaryNotRead()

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

        self.__record.shown.state = swappDictionaryFooter(_filename, _state.is_saved())

    # -----------------------------------------------------------------------

    def show_token(self, token: str) -> None:
        """Put in the record the rows of a token, as the dictionary has them now.

        They are given with the token they come after: there is none when they
        are the first ones, and there is no row when the token was removed.

        :param token: (str) The token which changed
        :raises: sppasIOError: The dictionary cannot be read

        """
        _changed = swappChangedToken(token, "", list())

        # The page replaces only the rows of this token: it needs to know where to insert them if the
        # token is a new one.
        _after = ""
        for _entry in self.__model.get_folder().read_dictionary():
            if _entry == token:
                _changed = swappChangedToken(token, _after, self.__get_rows([token]))

            _after = _entry

        self.__record.shown.changed_tokens = [_changed]

    # -----------------------------------------------------------------------

    def show_removed(self, tokens: list) -> None:
        """Put in the record the tokens which were removed together: they have no more rows.

        :param tokens: (list of str) The removed tokens

        """
        self.__record.shown.changed_tokens = [swappChangedToken(_token, "", list()) for _token in tokens]

    # -----------------------------------------------------------------------
    # The form of an action
    # -----------------------------------------------------------------------

    def show_resources(self) -> None:
        """Put in the record what SPPAS and the computer provide to open, import or create a dictionary.

        What they do not provide is disabled in the forms.

        """
        _loading = self.__model.get_loading()
        _languages = _loading.get_langlist()
        _has_file_chooser = self.__model.get_provision().has_file_chooser()

        self.__record.shown.resources = swappResources(_languages, _has_file_chooser)

        _created = self.__record.creation_form.source.choice
        _created.set_provided(_loading.has_fillers(), len(_languages))

        if self.__has_phonemes() is False:
            self.__record.import_form.source.choice.disable_ipa()

    # -----------------------------------------------------------------------

    def get_form(self, task: str) -> swappActionForm | swappCriteriaForm:
        """Return the form of an action, with what the user can choose in it.

        The first time a form is asked for, its fields are empty, or have their
        default values. Then, it is asked for again while the user fills it in:
        what they wrote is put back in the fields.

        :param task: (str) The task of the action
        :raises: sppasIOError: The dictionary, its state or its history cannot be read
        :return: (swappActionForm|swappCriteriaForm)

        """
        _action = tailorphon_actions.get(task)

        # The page sends all its fields, even the ones of another form: an empty form is shown at first.
        _is_first = self.__record.task == _action.get_form_task()

        if action_names.criteria in _action.get_given():
            return self.__get_criteria_form(_is_first)

        return self.__get_action_form(_action.get_given(), _is_first)

    # -----------------------------------------------------------------------

    def show_form(self, task: str, form: swappActionForm | swappCriteriaForm | swappFileForm) -> None:
        """Put in the record the form of an action.

        :param task: (str) The task of the action
        :param form: (swappActionForm|swappCriteriaForm|swappFileForm) Its form

        """
        self.__record.shown.set_form(task, form)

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

        _has_pronunciations = self.__model.get_search().has_pronunciations(result.get_search().task)

        _found = swappFound(result.get_search(), result.get_rows(), result.get_nb_rows(), result.is_counted())
        _found.set_accepted(_accepted)
        _found.set_has_pronunciations(_has_pronunciations)

        # Online, the file is downloaded: the user only chooses its name.
        _found.get_form().file.set_has_path(swapp_settings.served_locally)

        self.__record.shown.result = _found

    # -----------------------------------------------------------------------

    def show_written(self, filename: str) -> None:
        """Put in the record a file which was written for the user, and the address it is downloaded at.

        :param filename: (str) Name of the file, with its path

        """
        _address = self.__model.get_provision().get_address(filename)
        self.__record.shown.written = swappWrittenFile(filename, _address)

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
            self.__record.shown.error = swappNoRules()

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

    def __has_phonemes(self) -> bool:
        """Return True if SPPAS provides the phonemes, which IPA requires (bool)."""
        return len(self.__model.get_consultation().get_phonemes()) > 0

    # -----------------------------------------------------------------------

    def __get_action_form(self, given: tuple, is_first: bool) -> swappActionForm:
        """Return the form of an action, with what the user can choose in it.

        :param given: (tuple of str) The names of what the action is given
        :param is_first: (bool) The form is asked for the first time
        :raises: sppasIOError: The dictionary, its state or its history cannot be read
        :return: (swappActionForm)

        """
        _consultation = self.__model.get_consultation()
        _form = self.__record.get_action_form()

        if is_first is True:
            _form = swappActionForm()

        # There is at least one field to write a pronunciation of a new token.
        if action_names.pronunciations in given:
            if self.__record.is_one_more() is True or len(_form.pronunciations) == 0:
                _form.add_pronunciation()

        # The keyboard of a pronunciation has the phonemes of the dictionary.
        for _name in (action_names.pronunciations, action_names.pronunciation, action_names.replacement):
            if _name in given:
                _form.phonemes = _consultation.get_dictionary_phonemes()

        # The dictionary is not read when there is nothing to look for in it.
        if action_names.variant in given and len(_form.token.value) > 0:
            _form.variants = _consultation.look_up(_form.token.value)

        if action_names.rank in given:
            _history = self.__model.get_folder().read_history()
            _form.removed = _history.get_removed()

        if action_names.rules_language in given:
            self.__set_languages(_form)

        # The units of the syllables are disabled, and not removed, when the dictionary has none.
        if action_names.ngrams in given and _consultation.is_syllabified() is False:
            _form.unit.choice.disable_syllabic()

        if action_names.thresholds in given:
            _thresholds = self.__model.get_verification().get_default_thresholds()
            _form.thresholds = {_name: str(_thresholds[_name]) for _name in _thresholds}

        if action_names.exported in given:
            # Online, the file is downloaded: the user only chooses its name.
            _form.file.set_has_path(swapp_settings.served_locally)

            if self.__has_phonemes() is False:
                _form.encoding.choice.disable_ipa()

        return _form

    # -----------------------------------------------------------------------

    def __get_criteria_form(self, is_first: bool) -> swappCriteriaForm:
        """Return the form of the criteria, with one line at least, and what a criterion can be made of.

        :param is_first: (bool) The form is asked for the first time
        :raises: sppasIOError: The dictionary cannot be read
        :return: (swappCriteriaForm)

        """
        _form = self.__record.get_criteria_form()

        if is_first is True:
            _form = swappCriteriaForm()

        # A criterion can bear on the syllables only if the dictionary has some.
        _is_syllabified = self.__model.get_consultation().is_syllabified()
        _form.columns = swappCriteria.get_columns(_is_syllabified)
        _form.functions = swappCriteria.get_functions()

        if self.__record.is_one_more() is True or len(_form.lines) == 0:
            _form.add_line()

        if _form.kept_prons.choice.is_chosen() is False:
            _form.kept_prons.choice.choose_default()

        return _form

    # -----------------------------------------------------------------------

    def __set_languages(self, form: swappActionForm) -> None:
        """Set the languages SPPAS syllabifies, and choose the one of the dictionary by default, if it is one of them.

        :param form: (swappActionForm) The form
        :raises: sppasIOError: The state of the dictionary cannot be read

        """
        _state = self.__model.get_folder().read_state()
        _language = _state.get_language()
        _languages = self.__model.get_consultation().get_syll_langlist()

        if _language in _languages:
            _languages.remove(_language)
            _languages.insert(0, _language)

        form.languages = _languages

        if len(form.rules_language.value) == 0 and len(_languages) > 0:
            form.rules_language.value = _languages[0]
