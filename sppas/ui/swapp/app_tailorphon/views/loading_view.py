"""
:filename: sppas.ui.swapp.app_tailorphon.views.loading_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The actions to import a dictionary, to open one and to create one.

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

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui.swapp.nodes import swappToggleSection
from sppas.ui.swapp.services.files.files_view import MSG_BROWSE

from ..models.actions import tailorphon_actions
from ..records.field import swappField
from ..tailorphon_exc import swappNoLanguage
from ..tailorphon_exc import swappNoPhonemes
from ..tailorphon_msg import MSG_CHOOSE_LANGUAGE
from ..tailorphon_msg import MSG_CREATE_CHOICE
from ..tailorphon_msg import MSG_CREATE_CODE
from ..tailorphon_msg import MSG_CREATE_CODE_HELP
from ..tailorphon_msg import MSG_CREATE_DICTIONARY
from ..tailorphon_msg import MSG_CREATE_LANGUAGE
from ..tailorphon_msg import MSG_CREATE_SECOND_LANGUAGE
from ..tailorphon_msg import MSG_CREATED_SOURCES
from ..tailorphon_msg import MSG_IMPORT_DICTIONARY
from ..tailorphon_msg import MSG_IMPORT_SOURCE
from ..tailorphon_msg import MSG_ERRORS
from ..tailorphon_msg import MSG_IMPORTED_SOURCES
from ..tailorphon_msg import MSG_LANGUAGE
from ..tailorphon_msg import MSG_LANGUAGE_CHOICES
from ..tailorphon_msg import MSG_LANGUAGE_CODE
from ..tailorphon_msg import MSG_LANGUAGE_OF_DICTIONARY
from ..tailorphon_msg import MSG_MENU_ACTIONS
from ..tailorphon_msg import MSG_OPEN_DICTIONARY

from .base_part_view import swappBasePartView
from .nodes.tags import swappTailorphonTags

# ---------------------------------------------------------------------------


class swappLoadingView(swappBasePartView):
    """The forms to import a dictionary, to open one of SPPAS and to create one.

    Each form is a group of fields, always in the page, and hidden until the user
    clicks its button in the menu.

        - import: what the file is written in, X-SAMPA or IPA, and the language, which
          is one of SPPAS or a new one with its code;
        - open: the language of the dictionary;
        - create: what the dictionary is created from, and the code of its language.

    When a dictionary could not be loaded, its form is shown again with what the user
    gave. What is not available is disabled, and a text says why.

    """

    def create_import(self) -> TagNode:
        """Return the action to import a dictionary, a file the user gives.

        What is imported, the language the dictionary is written for, and the
        button. A dictionary in IPA can't be chosen while the phonemes are
        missing, and it is said why. The language is one of SPPAS, none being
        chosen beforehand, or a new one, with its code: the user says which
        with a toggle group of Whakerexa, and the field of the other is
        disabled. The button opens the window which chooses the file, and the
        dictionary is loaded at once. Without this window, the user gives the
        file in the section of the files, over this action, and the button
        loads it. The files of an aligned corpus are always given in this
        section. The button is disabled until a language is given, and it is
        said why.

        :return: (TagNode)

        """
        _form = self._record.import_form
        _panel = self.__create_panel(tailorphon_actions.import_dictionary.get_name(), "tailorphon_import_panel",
                                     MSG_IMPORT_DICTIONARY)
        self.__append_imported_sources(_panel)
        self.__append_language_choice(_panel)

        _select = swappTailorphonTags.append_select(_panel, _form.language, MSG_LANGUAGE)
        swappTailorphonTags.append_option(_select, "", MSG_CHOOSE_LANGUAGE)
        self.__append_languages(_select, _form.language.value)

        _input = swappTailorphonTags.append_input(_panel, _form.code, MSG_LANGUAGE_CODE)

        # Only one of the two fields is used: a language of SPPAS, or the code of a new one.
        if _form.origin.choice.is_new() is True:
            _select.add_attribute("disabled", None)
        else:
            _input.add_attribute("disabled", None)

        self.__append_import_button(_panel)

        return _panel

    # -----------------------------------------------------------------------

    def create_open(self) -> TagNode:
        """Return the action to open a dictionary of SPPAS.

        The language, to find its dictionary among the resources of SPPAS, and
        the button.

        :return: (TagNode)

        """
        _panel = self.__create_panel(tailorphon_actions.open.get_name(), "tailorphon_open_panel", MSG_OPEN_DICTIONARY)
        _select = swappTailorphonTags.append_select(_panel, self._record.open_language, MSG_LANGUAGE)
        self.__append_languages(_select, self._record.open_language.value)

        _action = tailorphon_actions.open
        _name = _action.get_name()
        _text = MSG_MENU_ACTIONS[_name]
        _button = swappTailorphonTags.create_task_button(_panel.identifier, None, _text, _action.get_other_task())
        _panel.append_child(_button)

        return _panel

    # -----------------------------------------------------------------------

    def create_creation(self) -> TagNode:
        """Return the action to create a dictionary.

        What it is created from, what this choice requires, the code of the new
        dictionary with what it is for, and the button. The language whose
        dictionary it is created from is hidden, with its label, until the
        choice of the user requires it, and so is the one whose dictionary is
        merged with it. What requires more dictionaries than SPPAS provides is
        disabled, and so are the fillers when its resources have none.

        :return: (TagNode)

        """
        _form = self._record.creation_form
        _source = _form.source.choice
        _panel = self.__create_panel(tailorphon_actions.create.get_name(), "tailorphon_create_panel",
                                     MSG_CREATE_DICTIONARY)
        _select = swappTailorphonTags.append_select(_panel, _form.source, MSG_CREATE_CHOICE)
        swappTailorphonTags.append_choices(_select, _form.source, MSG_CREATED_SOURCES)

        # A language is only required to read its dictionary.
        self.__append_created_language(_panel, _form.language, MSG_CREATE_LANGUAGE, _form.language.value,
                                       _source.requires_language())

        # The two languages which are merged are different ones at first.
        _second_language = _form.second_language.value
        _languages = self._shown.resources.get_languages()
        if len(_second_language) == 0 and len(_languages) > 1:
            _second_language = _languages[1]

        self.__append_created_language(_panel, _form.second_language, MSG_CREATE_SECOND_LANGUAGE, _second_language,
                                       _source.requires_two_languages())

        _input = swappTailorphonTags.append_input(_panel, _form.code, MSG_CREATE_CODE)
        _input.add_attribute("aria-describedby", "tailorphon_create_code_help")

        _help = HTMLNode(_panel.identifier, None, "p", value=MSG_CREATE_CODE_HELP,
                         attributes={"id": "tailorphon_create_code_help"})
        _panel.append_child(_help)

        _action = tailorphon_actions.create
        _name = _action.get_name()
        _text = MSG_MENU_ACTIONS[_name]
        _button = swappTailorphonTags.create_task_button(_panel.identifier, None, _text, _action.get_other_task())
        _panel.append_child(_button)

        return _panel

    # -----------------------------------------------------------------------
    # Private: what the actions share
    # -----------------------------------------------------------------------

    def __create_panel(self, task: str, identifier: str, legend: str) -> TagNode:
        """Return the group of the fields of an action, hidden unless the user asked for it.

        :param task: (str) The task of the action of the menu
        :param identifier: (str) Identifier of the group
        :param legend: (str) What the action does
        :return: (TagNode)

        """
        _panel = swappTailorphonTags.create_fieldset(self._parent, identifier, legend)

        if task not in (self._shown.asked, self._shown.form_task):
            _panel.add_attribute("hidden", None)

        return _panel

    # -----------------------------------------------------------------------

    def __append_languages(self, select: TagNode, chosen: str) -> None:
        """Append the languages SPPAS provides a dictionary for.

        :param select: (TagNode) The field the language is chosen in
        :param chosen: (str) The language the user chose, empty if none

        """
        for _language in self._shown.resources.get_languages():
            swappTailorphonTags.append_option(select, _language, _language, _language == chosen)

    # -----------------------------------------------------------------------
    # Private: the action to import a dictionary
    # -----------------------------------------------------------------------

    def __append_imported_sources(self, panel: TagNode) -> None:
        """Append the choice of what is imported, and why a dictionary in IPA can't be chosen.

        :param panel: (TagNode) The group of the fields of the action

        """
        _source = self._record.import_form.source
        _select = swappTailorphonTags.append_select(panel, _source, MSG_IMPORT_SOURCE)
        swappTailorphonTags.append_choices(_select, _source, MSG_IMPORTED_SOURCES)

        if _source.choice.is_ipa_enabled() is False:
            _select.add_attribute("aria-describedby", "tailorphon_import_source_state")

            _state = HTMLNode(panel.identifier, None, "p", value=MSG_ERRORS[swappNoPhonemes],
                              attributes={"id": "tailorphon_import_source_state"})
            panel.append_child(_state)

    # -----------------------------------------------------------------------

    def __append_language_choice(self, panel: TagNode) -> None:
        """Append the choice between a language of SPPAS and a new one.

        :param panel: (TagNode) The group of the fields of the action

        """
        _origin = self._record.import_form.origin
        _group = swappToggleSection(panel.identifier, None, _origin.name, MSG_LANGUAGE_OF_DICTIONARY)
        panel.append_child(_group)

        for _value in _origin.choice.get_values():
            _group.append_choice(_origin.name + "_" + _value, _value, MSG_LANGUAGE_CHOICES[_value],
                                 _value == _origin.choice.chosen, {"form": "tailorphon_form"})

    # -----------------------------------------------------------------------

    def __append_import_button(self, panel: TagNode) -> None:
        """Append why the button is disabled, hidden when it is not, and the button.

        :param panel: (TagNode) The group of the fields of the action

        """
        _form = self._record.import_form
        _state = HTMLNode(panel.identifier, None, "p", value=MSG_ERRORS[swappNoLanguage],
                          attributes={"id": "tailorphon_import_state"})
        panel.append_child(_state)

        # The button opens the window to choose the file, if there is one, or it loads the files which were
        # already given.
        _action = tailorphon_actions.import_dictionary
        _name = _action.get_name()
        _text = MSG_MENU_ACTIONS[_name]
        _has_window = self._shown.resources.has_file_chooser()

        if _has_window is True and _form.source.choice.is_corpus() is False:
            _text = MSG_BROWSE

        _button = swappTailorphonTags.create_task_button(panel.identifier, "tailorphon_import_button", _text,
                                                         _action.get_other_task())
        panel.append_child(_button)

        # What the button says depends on what is imported: the script writes one or the other when the user
        # chooses it.
        if _has_window is True:
            _button.add_attribute("data-window", MSG_BROWSE)
            _button.add_attribute("data-section", MSG_MENU_ACTIONS[_name])

        # The text is always in the page: the script shows it or hides it when the user chooses a
        # language.
        if _form.has_language() is True:
            _state.add_attribute("hidden", None)
        else:
            _button.add_attribute("disabled", None)
            _button.add_attribute("aria-describedby", "tailorphon_import_state")

    # -----------------------------------------------------------------------
    # Private: the action to create a dictionary
    # -----------------------------------------------------------------------

    def __append_created_language(self, panel: TagNode, field: swappField, label: str, chosen: str,
                                  required: bool) -> None:
        """Append the choice of a language whose dictionary is read, hidden when it is not required.

        :param panel: (TagNode) The group of the fields of the action
        :param field: (swappField) The field of the record
        :param label: (str) What is chosen in the field
        :param chosen: (str) The language the field shows, empty for the first one
        :param required: (bool) What the user chose to create the dictionary from requires this language

        """
        _identifier = field.name + "_field"
        _div = TagNode(panel.identifier, _identifier, "div", attributes={"id": _identifier})

        if required is False:
            _div.add_attribute("hidden", None)

        panel.append_child(_div)

        _select = swappTailorphonTags.append_select(_div, field, label)
        self.__append_languages(_select, chosen)
