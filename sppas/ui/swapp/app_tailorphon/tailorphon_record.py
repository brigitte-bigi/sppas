"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_record.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What one request of Tailorphon holds, and what is to be shown.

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

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError

from sppas.ui.swapp.services.process import PROCESS_FIELD

from .models.action_names import action_names
from .models.actions import tailorphon_actions
from .models.answer import swappAnswer
from .models.choice import swappChoice
from .models.criteria import swappCriteria
from .models.encoding import swappEncoding
from .models.exported import swappExported
from .models.kept_prons import swappKeptProns
from .models.logic_bool import swappLogicBool
from .models.restoration import swappRestoration
from .models.search import swappSearch
from .records.action_form import swappActionForm
from .records.choice_field import swappChoiceField
from .records.creation_form import swappCreationForm
from .records.criteria_form import swappCriteriaForm
from .records.field import swappField
from .records.field_group import swappFieldGroup
from .records.file_form import swappFileForm
from .records.import_form import swappImportForm
from .records.result_form import swappResultForm
from .records.shown import swappShown

# ---------------------------------------------------------------------------


class swappTailorphonRecord:
    """What a request transmits, and what has to be shown in return.

    The server keeps nothing between two requests. The page then transmits everything
    which is required: the task to do, what the user gave to it, and the state of the
    session, which is whether a dictionary is open, the name of its folder, the name of
    the running process, and what the table shows. This class is the only one which knows
    the fields of the page: the other ones only call its methods.

    The fields are objects, grouped by form. The view writes the HTML with them: it never
    writes the name of a field.

    The controllers then put what has to be shown in the swappShown of the record, where
    the view reads it.

    """

    def __init__(self):
        """Create a record with nothing in it."""
        self.__data = dict()
        self.__open = False
        self.__task = ""
        self.__logic_bool = swappLogicBool()
        self.__logic_bool.choose_default()
        self.__shown = swappShown()

        # The state of the session, which the page transmits at each request.
        self.__dictionary = swappField("tailorphon_dictionary")
        self.__deposit_folder = swappField("tailorphon_deposit_folder")
        self.__process = swappField(PROCESS_FIELD)
        self.__shown_task = swappField("tailorphon_shown_task")

        # The forms to load a dictionary, and the one of a result.
        self.__import_form = swappImportForm()
        self.__open_language = swappField("tailorphon_open_language")
        self.__creation_form = swappCreationForm()
        self.__result_form = swappResultForm()

        # What the user answers to a question, and what the task which asked it transmits.
        self.__answer = swappChoiceField("tailorphon_answer", swappAnswer())
        self.__restoration = swappChoiceField("tailorphon_choice", swappRestoration())
        self.__asking_task = swappField("tailorphon_asking_task")
        self.__carried_source = swappField("tailorphon_carried_source")
        self.__carried_language = swappField("tailorphon_carried_language")
        self.__carried_second_language = swappField("tailorphon_carried_second_language")
        self.__carried_code = swappField("tailorphon_carried_code")
        self.__carried_rank = swappField("tailorphon_carried_rank")

        # The search which found the result the dialog shows, and the file which was just written.
        self.__result_task = swappField("tailorphon_result_task")
        self.__result_params = swappFieldGroup("tailorphon_result_")
        self.__written_file = swappField("tailorphon_written_file")

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in a new record with what a page sent.

        The task is the value of event_bake, or the one of event_name when
        the action leaves the page the same; it is empty when there is none.
        When the user answered a question, it is the task which asked it, with
        what this task carried.

        :param data: (dict) What a page sent
        :raises: sppasTypeError: The given data is not a dictionary

        """
        if isinstance(data, dict) is False:
            raise sppasTypeError(data, "dict")

        self.__data = dict(data)
        for _field in (self.__dictionary, self.__deposit_folder, self.__process, self.__shown_task, self.__answer,
                       self.__restoration, self.__asking_task, self.__carried_source, self.__carried_language,
                       self.__carried_second_language, self.__carried_code, self.__carried_rank,
                       self.__result_task, self.__written_file):
            _field.parse(data)

        self.__result_form.parse(data)
        self.set_open(self.__dictionary.value == "open")

        # The page only transmits the task of an action: anything else is the same as none.
        if tailorphon_actions.has(self.__shown_task.value) is False:
            self.__shown_task.value = ""

        # The user answered a question: the task is not the one of the clicked button, but the one which
        # asked the question.
        if self.__answer.choice.is_chosen() is True or self.__restoration.choice.is_chosen() is True:
            self.__task = self.__asking_task.value
            self.__parse_carried()

            return

        self.__task = swappTailorphonRecord.__read("event_bake", data)
        if len(self.__task) == 0:
            self.__task = swappTailorphonRecord.__read("event_name", data)

        # Two buttons do the same search: they only differ in the way the criteria are combined.
        if tailorphon_actions.has(self.__task) is True:
            _action = tailorphon_actions.get(self.__task)
            if action_names.criteria in _action.get_given() and self.__task == _action.get_other_task():
                self.__task = _action.get_name()
                self.__logic_bool.choose_or()

        # The page sends the fields of all its forms: only the ones of the task are read.
        if self.__task == tailorphon_actions.import_dictionary.get_other_task():
            self.__import_form.parse(data)

        elif self.__task == tailorphon_actions.create.get_other_task():
            self.__creation_form.parse(data)

        elif len(self.get_form()) == 0:
            self.__open_language.parse(data)

    # -----------------------------------------------------------------------
    # What the page is to transmit
    # -----------------------------------------------------------------------

    def serialize_page(self) -> dict:
        """Return what the page transmits, whatever its dialogs.

        :return: (dict) One entry per name of field, each of them a string

        """
        _data = dict()

        if self.__open is True:
            _data[self.__dictionary.name] = "open"

        for _field in (self.__deposit_folder, self.__shown_task):
            if len(_field.value) > 0:
                _data[_field.name] = _field.value

        return _data

    # -----------------------------------------------------------------------

    def serialize_question(self) -> dict:
        """Return what the dialog of a question transmits: the task the answer is for, and what it carries.

        It is the task which asks the question, except for the removal of the
        tokens which were found.

        :return: (dict) One entry per name of field, each of them a string

        """
        _code = self.get_code()
        _data = {self.__asking_task.name: self.__task, self.__carried_language.name: self.get_language()}

        if _code is not None:
            _data[self.__carried_code.name] = _code

        if self.get_source().is_chosen() is True:
            _data[self.__carried_source.name] = self.get_source().chosen

        if len(self.get_second_language()) > 0:
            _data[self.__carried_second_language.name] = self.get_second_language()

        # What is exported is the lexicon: a question is only asked for this one.
        if self.__task == tailorphon_actions.export.get_name():
            _exported = self.get_action_form().exported
            _data[_exported.name] = _exported.value

        # The token the user has to choose the pronunciations of is not the one the form then shows.
        if self.__task == tailorphon_actions.restore.get_name():
            _data[self.__carried_rank.name] = str(self.get_rank())

        # The dictionary is created with what a search found: the answer has to say which one.
        if self.__task == tailorphon_actions.create_from_result.get_name():
            _data.update(self.__serialize_search(self.get_result_search()))

        # The tokens are found by an action and removed by another one, which the answer asks for.
        if self.__task == tailorphon_actions.remove_tokens.get_name():
            _data[self.__asking_task.name] = tailorphon_actions.remove_found_tokens.get_name()
            _data.update(self.__result_params.serialize(self.get_search().params.serialize()))

        return _data

    # -----------------------------------------------------------------------

    def serialize_result(self) -> dict:
        """Return what the dialog of a result transmits: the search which found it, and what it was given.

        :return: (dict) One entry per name of field, each of them a string

        """
        return self.__serialize_search(self.__shown.result.get_search())

    # -----------------------------------------------------------------------

    def serialize_written_file(self, name: str) -> dict:
        """Return what the page sends to be asked for whole, once a file was written for the user.

        :param name: (str) The name of the file, without its path
        :return: (dict) The task which wrote it, and its name, by name of field

        """
        return {"event_bake": self.__task, self.__written_file.name: name}

    # -----------------------------------------------------------------------
    # What is to be shown
    # -----------------------------------------------------------------------

    def get_shown(self) -> swappShown:
        """Return what has to be shown: the controllers fill it in, and the view reads it (swappShown)."""
        return self.__shown

    # -----------------------------------------------------------------------
    # The fields and the forms
    # -----------------------------------------------------------------------

    def get_import_form(self) -> swappImportForm:
        """Return the form to import a dictionary (swappImportForm)."""
        return self.__import_form

    # -----------------------------------------------------------------------

    def get_open_language(self) -> swappField:
        """Return the field of the language whose dictionary is opened (swappField)."""
        return self.__open_language

    # -----------------------------------------------------------------------

    def get_creation_form(self) -> swappCreationForm:
        """Return the form to create a dictionary (swappCreationForm)."""
        return self.__creation_form

    # -----------------------------------------------------------------------

    def get_action_form(self) -> swappActionForm:
        """Return the form of an action on the dictionary, filled in with what the page sent.

        It is a new one each time: the controller then adds to it what the user
        can choose.

        :return: (swappActionForm)

        """
        _form = swappActionForm()
        _form.parse(self.__data)

        return _form

    # -----------------------------------------------------------------------

    def get_criteria_form(self) -> swappCriteriaForm:
        """Return the form of the criteria, filled in with what the page sent, a new one each time.

        :return: (swappCriteriaForm)

        """
        _form = swappCriteriaForm()
        _form.parse(self.__data)

        return _form

    # -----------------------------------------------------------------------

    def get_saving_form(self) -> swappFileForm:
        """Return the form to save the dictionary in a new file, filled in with what the page sent.

        It is a new one each time.

        :return: (swappFileForm)

        """
        _path = swappField("tailorphon_dictionary_path")
        _name = swappField("tailorphon_dictionary_name")
        _form = swappFileForm(_path, _name)
        _form.parse(self.__data)

        return _form

    # -----------------------------------------------------------------------

    def get_answer_field(self) -> swappChoiceField:
        """Return the field of the answer to a question (swappChoiceField)."""
        return self.__answer

    # -----------------------------------------------------------------------

    def get_restoration_field(self) -> swappChoiceField:
        """Return the field of what is done of the pronunciations of a token to restore (swappChoiceField)."""
        return self.__restoration

    # -----------------------------------------------------------------------
    # The task
    # -----------------------------------------------------------------------

    def get_task(self) -> str:
        """Return the task the request asks for, empty if none (str)."""
        return self.__task

    # -----------------------------------------------------------------------

    def get_sent_task(self) -> str:
        """Return the task as the page sends it, empty if none.

        It is not the task itself when one of the criteria is enough.

        :return: (str)

        """
        if self.__logic_bool.is_or() is True:
            return tailorphon_actions.get(self.__task).get_other_task()

        return self.__task

    # -----------------------------------------------------------------------

    def get_form(self) -> str:
        """Return the action whose form the request asks for, empty if none (str)."""
        # The buttons of the menu to open and to create a dictionary have no task of their own to ask for a
        # form: this is what they do.
        if self.__task in (tailorphon_actions.open.get_name(), tailorphon_actions.create.get_name()):
            return self.__task

        for _action in tailorphon_actions.get_all():
            _form_tasks = (_action.get_form_task(), _action.get_next_form_task())
            if _action.has_form() is True and self.__task in _form_tasks:
                return _action.get_name()

        return ""

    # -----------------------------------------------------------------------

    def is_one_more(self) -> bool:
        """Return True if the request asks again for a form, once the user wrote in it (bool)."""
        _form = self.get_form()
        if len(_form) == 0:
            return False

        _action = tailorphon_actions.get(_form)

        return self.__task == _action.get_next_form_task()

    # -----------------------------------------------------------------------

    def get_answer(self) -> bool | None:
        """Return the answer of the user to a question.

        :return: (bool|None) True for yes, False for no, None when no question was asked

        """
        if self.__answer.choice.is_yes() is True:
            return True

        if self.__answer.choice.is_no() is True:
            return False

        return None

    # -----------------------------------------------------------------------

    def get_restoration(self) -> swappRestoration:
        """Return what the user chose to restore a token the dictionary has with other pronunciations.

        :return: (swappRestoration) Nothing is chosen when it was not asked

        """
        return self.__restoration.choice

    # -----------------------------------------------------------------------
    # The session
    # -----------------------------------------------------------------------

    def is_open(self) -> bool:
        """Return True if a dictionary is open (bool)."""
        return self.__open

    # -----------------------------------------------------------------------

    def set_open(self, is_open: bool) -> None:
        """Set whether a dictionary is open.

        :param is_open: (bool) True if a dictionary is open
        :raises: sppasTypeError: The given value is not a boolean

        """
        if isinstance(is_open, bool) is False:
            raise sppasTypeError(is_open, "bool")

        self.__open = is_open

    # -----------------------------------------------------------------------

    def get_deposit_folder(self) -> str:
        """Return the name of the folder of the session, empty if none (str)."""
        return self.__deposit_folder.value

    # -----------------------------------------------------------------------

    def set_deposit_folder(self, folder: str) -> None:
        """Set the name of the folder of the session.

        :param folder: (str) The name of the folder, without its path
        :raises: sppasTypeError: The given folder is not a string

        """
        self.__deposit_folder.value = folder

    # -----------------------------------------------------------------------

    def get_process(self) -> str:
        """Return the name of the long process the page follows, empty if none (str)."""
        return self.__process.value

    # -----------------------------------------------------------------------

    def set_process(self, process: str) -> None:
        """Set the name of the long process the page follows.

        :param process: (str) The name of the process, empty if none
        :raises: sppasTypeError: The given process is not a string

        """
        self.__process.value = process

    # -----------------------------------------------------------------------

    def get_shown_task(self) -> str:
        """Return the task which gave what the table shows, empty if it is the dictionary alone (str)."""
        return self.__shown_task.value

    # -----------------------------------------------------------------------

    def set_shown_task(self, task: str) -> None:
        """Set the task which gave what the table shows.

        :param task: (str) The task, empty if the table shows the dictionary alone
        :raises: sppasTypeError: The given task is not a string
        :raises: sppasKeyError: No action has this task

        """
        if isinstance(task, str) is False:
            raise sppasTypeError(task, "str")

        if len(task) > 0 and tailorphon_actions.has(task) is False:
            raise sppasKeyError("actions", task)

        self.__shown_task.value = task

    # -----------------------------------------------------------------------
    # What the task carries
    # -----------------------------------------------------------------------

    def get_source(self) -> swappChoice:
        """Return what is imported, or what the dictionary to create is created from.

        :return: (swappImportedSource|swappCreatedSource) Nothing is chosen when the task is another one

        """
        if self.__task == tailorphon_actions.import_dictionary.get_other_task():
            return self.__import_form.source.choice

        return self.__creation_form.source.choice

    # -----------------------------------------------------------------------

    def get_language(self) -> str:
        """Return the language the task carries.

        :return: (str) The code of a language of SPPAS, empty if none, or for a new one

        """
        if self.__task == tailorphon_actions.import_dictionary.get_other_task():
            return self.__import_form.language.value

        if self.__task == tailorphon_actions.create.get_other_task():
            return self.__creation_form.language.value

        # The result has its pronunciations: no dictionary is read.
        if self.__task == tailorphon_actions.create_from_result.get_name():
            return ""

        if self.__task == tailorphon_actions.syllabify.get_name():
            return self.get_action_form().rules_language.value

        return self.__open_language.value

    # -----------------------------------------------------------------------

    def get_second_language(self) -> str:
        """Return the language whose dictionary is merged with the one of get_language(), empty if none (str)."""
        return self.__creation_form.second_language.value

    # -----------------------------------------------------------------------

    def get_code(self) -> str | None:
        """Return the code of the new language the task carries.

        :return: (str|None) Empty if the user did not give it, None if the language is one of SPPAS

        """
        if self.__task == tailorphon_actions.import_dictionary.get_other_task():
            return self.__import_form.get_new_code()

        # A dictionary is always created for a new language.
        if self.__task == tailorphon_actions.create.get_other_task():
            return self.__creation_form.code.value

        if self.__task == tailorphon_actions.create_from_result.get_name():
            return self.__result_form.code.value.strip()

        return None

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token the task carries, empty if none (str)."""
        return self.get_action_form().token.value

    # -----------------------------------------------------------------------

    def get_pronunciation(self) -> str:
        """Return the pronunciation the task carries, empty if none (str)."""
        return self.get_action_form().pronunciation.value

    # -----------------------------------------------------------------------

    def get_new_pronunciation(self) -> str:
        """Return the new pronunciation the task carries, empty if none (str)."""
        return self.get_action_form().new_pronunciation.value

    # -----------------------------------------------------------------------

    def get_pronunciations(self) -> list:
        """Return the pronunciations of the new token the task carries (list of str)."""
        return [_field.value for _field in self.get_action_form().pronunciations]

    # -----------------------------------------------------------------------

    def get_rank(self) -> int:
        """Return the rank of the token to restore, 0 if the task carries no integer (int)."""
        if self.__restoration.choice.is_chosen() is True:
            return swappTailorphonRecord.__get_integer(self.__carried_rank)

        return swappTailorphonRecord.__get_integer(self.get_action_form().rank)

    # -----------------------------------------------------------------------

    def get_criteria(self) -> swappCriteria:
        """Return the criteria the task carries (swappCriteria)."""
        return self.get_criteria_form().get_criteria(self.__logic_bool)

    # -----------------------------------------------------------------------

    def get_kept_prons(self) -> swappKeptProns:
        """Return which pronunciations of the extracted tokens are kept (swappKeptProns)."""
        return self.get_criteria_form().kept_prons.choice

    # -----------------------------------------------------------------------

    def get_search(self) -> swappSearch:
        """Return the search the task asks for, with what its form gives.

        :raises: sppasKeyError: The task is not the one of a search
        :return: (swappSearch)

        """
        _search = swappSearch(self.__task)
        _names = tailorphon_actions.get(self.__task).get_given()
        _form = self.get_action_form()

        if action_names.token in _names:
            _search.params.token = _form.token.value

        if action_names.ngrams in _names:
            _search.params.n = swappTailorphonRecord.__get_integer(_form.n)
            _search.params.unit = _form.unit.choice

        if action_names.thresholds in _names:
            _search.params.parse({_name: _form.thresholds[_name].value for _name in _form.thresholds})

        if action_names.criteria in _names:
            _search.params.criteria = self.get_criteria()

        # A removed token is removed with all its pronunciations: only the extraction has this choice.
        if self.__task == tailorphon_actions.extract.get_name():
            _search.params.kept_prons = self.get_kept_prons()

        return _search

    # -----------------------------------------------------------------------

    def get_result_task(self) -> str:
        """Return the task which found the result to save, to create a dictionary with, or to remove.

        :return: (str) Empty if none

        """
        # The user was asked to confirm the removal of the tokens this task found.
        if self.__task == tailorphon_actions.remove_found_tokens.get_name():
            return tailorphon_actions.remove_tokens.get_name()

        return self.__result_task.value

    # -----------------------------------------------------------------------

    def get_result_search(self) -> swappSearch:
        """Return the search which found the result, with what it was given.

        :raises: sppasKeyError: The page transmits no task, or it is not the one of a search
        :return: (swappSearch)

        """
        _search = swappSearch(self.get_result_task())
        _search.params.parse(self.__result_params.parse(self.__data))

        return _search

    # -----------------------------------------------------------------------

    def get_path(self) -> str:
        """Return the path of the file the user gives, empty if none (str)."""
        _form = self.__get_file_form()
        if _form is None:
            return ""

        return _form.get_given_path()

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the file the user gives, empty if none (str)."""
        _form = self.__get_file_form()
        if _form is None:
            return ""

        return _form.get_given_name()

    # -----------------------------------------------------------------------

    def get_exported(self) -> swappExported:
        """Return what is exported (swappExported)."""
        return self.get_action_form().exported.choice

    # -----------------------------------------------------------------------

    def get_encoding(self) -> swappEncoding:
        """Return how the phonemes are exported (swappEncoding)."""
        return self.get_action_form().encoding.choice

    # -----------------------------------------------------------------------

    def get_written_file(self) -> str:
        """Return the name of the file which was just written for the user, empty if none (str)."""
        return self.__written_file.value

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __parse_carried(self) -> None:
        """Fill in the form of the task which asked a question with what this task carried."""
        _source = self.__carried_source.value
        _language = self.__carried_language.value
        _code = self.__carried_code.value

        if self.__task == tailorphon_actions.import_dictionary.get_other_task():
            # Without any code, the language is one of SPPAS.
            if self.__carried_code.name not in self.__data:
                _code = None

            self.__import_form.fill(_source, _language, _code)

        elif self.__task == tailorphon_actions.create.get_other_task():
            self.__creation_form.fill(_source, _language, self.__carried_second_language.value, _code)

        elif self.__task == tailorphon_actions.create_from_result.get_name():
            self.__result_form.code.value = _code

        else:
            self.__open_language.value = _language

    # -----------------------------------------------------------------------

    def __serialize_search(self, search: swappSearch) -> dict:
        """Return what the page transmits to name a search: its task, and what it was given.

        :param search: (swappSearch) The search
        :return: (dict) One entry per name of field, each of them a string

        """
        _data = {self.__result_task.name: search.task}
        _data.update(self.__result_params.serialize(search.params.serialize()))

        return _data

    # -----------------------------------------------------------------------

    def __get_file_form(self) -> swappFileForm | None:
        """Return the fields of the file the task writes, None if it writes none (swappFileForm|None)."""
        if self.__task == tailorphon_actions.save.get_other_task():
            return self.get_saving_form()

        if self.__task == tailorphon_actions.save_result.get_name():
            return self.__result_form.file

        if self.__task == tailorphon_actions.export.get_name():
            return self.get_action_form().file

        return None

    # -----------------------------------------------------------------------

    @staticmethod
    def __read(name: str, data: dict) -> str:
        """Return what the page sent under a name which is not the one of a field, like the one of an event.

        :param name: (str) The name
        :param data: (dict) What the page sent
        :return: (str) Empty if it is absent or is not a string

        """
        _field = swappField(name)
        _field.parse(data)

        return _field.value

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_integer(field: swappField) -> int:
        """Return the value of a field as an integer.

        :param field: (swappField) The field
        :return: (int) 0 if it is not an integer

        """
        try:
            return int(field.value)
        except ValueError:
            return 0

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    shown = property(get_shown, None)
    import_form = property(get_import_form, None)
    open_language = property(get_open_language, None)
    creation_form = property(get_creation_form, None)
    answer_field = property(get_answer_field, None)
    restoration_field = property(get_restoration_field, None)
    task = property(get_task, None)
    open = property(is_open, set_open)
    deposit_folder = property(get_deposit_folder, set_deposit_folder)
    process = property(get_process, set_process)
    shown_task = property(get_shown_task, set_shown_task)
    source = property(get_source, None)
    language = property(get_language, None)
    second_language = property(get_second_language, None)
    code = property(get_code, None)
