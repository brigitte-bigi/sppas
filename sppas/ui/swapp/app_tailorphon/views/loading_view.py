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

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui.swapp.nodes import swappToggleSection
from sppas.ui.swapp.services.files.files_view import MSG_BROWSE

from ..models.actions import tailorphon_actions
from ..tailorphon_extras import tailorphon_extras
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
        loads it. The files of a phonetized corpus are always given in this
        section. The button is disabled until a language is given, and it is
        said why.

        :return: (TagNode)

        """
        _source, _language, _code = self.__get_given(MSG_IMPORTED_SOURCES)
        _panel = self.__create_panel(tailorphon_actions.import_dictionary.get_name(), "tailorphon_import_panel",
                                     MSG_IMPORT_DICTIONARY)
        self.__append_imported_sources(_panel, _source)
        self.__append_language_choice(_panel, _code is not None)

        _select = swappTailorphonTags.append_select(_panel, "tailorphon_import_language", MSG_LANGUAGE)
        swappTailorphonTags.append_option(_select, "", MSG_CHOOSE_LANGUAGE)
        self.__append_languages(_select, _language)

        # Only one of the two fields is used: a language of SPPAS, or the code of a new one.
        if _code is None:
            _input = swappTailorphonTags.append_input(_panel, "tailorphon_import_code", MSG_LANGUAGE_CODE)
            _input.add_attribute("disabled", None)
        else:
            _select.add_attribute("disabled", None)
            swappTailorphonTags.append_input(_panel, "tailorphon_import_code", MSG_LANGUAGE_CODE, _code)

        self.__append_import_button(_panel, len(_language) > 0 or _code not in (None, ""), _source == "corpus")

        return _panel

    # -----------------------------------------------------------------------

    def create_open(self) -> TagNode:
        """Return the action to open a dictionary of SPPAS.

        The language, to find its dictionary among the resources of SPPAS, and
        the button.

        :return: (TagNode)

        """
        _panel = self.__create_panel(tailorphon_actions.open.get_name(), "tailorphon_open_panel", MSG_OPEN_DICTIONARY)
        _select = swappTailorphonTags.append_select(_panel, "tailorphon_open_language", MSG_LANGUAGE)
        self.__append_languages(_select, "")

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
        _source, _language, _code = self.__get_given(MSG_CREATED_SOURCES)
        if _code is None:
            _code = ""

        _panel = self.__create_panel(tailorphon_actions.create.get_name(), "tailorphon_create_panel",
                                     MSG_CREATE_DICTIONARY)
        self.__append_created_sources(_panel, _source)

        # A language is only required to read its dictionary.
        self.__append_created_language(_panel, "tailorphon_create_language", MSG_CREATE_LANGUAGE, _language,
                                       _source in ("language", "two_languages"))

        # The two languages which are merged are different ones at first.
        _second_language = self._record.second_language
        _languages = self._extras[tailorphon_extras.resources]["languages"]
        if len(_second_language) == 0 and len(_languages) > 1:
            _second_language = _languages[1]

        self.__append_created_language(_panel, "tailorphon_create_second_language", MSG_CREATE_SECOND_LANGUAGE,
                                       _second_language, _source == "two_languages")

        _input = swappTailorphonTags.append_input(_panel, "tailorphon_create_code", MSG_CREATE_CODE, _code)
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

    def __get_given(self, sources: dict) -> tuple:
        """Return what the user gave to an action, when it is this one they did.

        :param sources: (dict) What can be chosen in the form of this action
        :return: (tuple) What is loaded, a language of SPPAS, and the code of a new one, which is None if there is none

        """
        # The record has the values of a single form: the other ones have to be empty.
        if self._record.source in sources:
            return self._record.source, self._record.language, self._record.code

        return "", "", None

    # -----------------------------------------------------------------------

    def __create_panel(self, task: str, identifier: str, legend: str) -> TagNode:
        """Return the group of the fields of an action, hidden unless the user asked for it.

        :param task: (str) The task of the action of the menu
        :param identifier: (str) Identifier of the group
        :param legend: (str) What the action does
        :return: (TagNode)

        """
        _panel = swappTailorphonTags.create_fieldset(self._parent, identifier, legend)

        if task not in (self._extras[tailorphon_extras.asked], self._extras.get(tailorphon_extras.form, "")):
            _panel.add_attribute("hidden", None)

        return _panel

    # -----------------------------------------------------------------------

    def __append_languages(self, select: TagNode, chosen: str) -> None:
        """Append the languages SPPAS provides a dictionary for.

        :param select: (TagNode) The field the language is chosen in
        :param chosen: (str) The language the user chose, empty if none

        """
        for _language in self._extras[tailorphon_extras.resources]["languages"]:
            swappTailorphonTags.append_option(select, _language, _language, _language == chosen)

    # -----------------------------------------------------------------------
    # Private: the action to import a dictionary
    # -----------------------------------------------------------------------

    def __append_imported_sources(self, panel: TagNode, chosen: str) -> None:
        """Append the choice of what is imported, and why a dictionary in IPA can't be chosen.

        :param panel: (TagNode) The group of the fields of the action
        :param chosen: (str) What the user chose, empty if nothing

        """
        _phonemes = self._extras[tailorphon_extras.resources]["phonemes"]
        _select = swappTailorphonTags.append_select(panel, "tailorphon_import_source", MSG_IMPORT_SOURCE)
        for _source in MSG_IMPORTED_SOURCES:
            swappTailorphonTags.append_option(_select, _source, MSG_IMPORTED_SOURCES[_source], _source == chosen,
                                              _source != "ipa" or _phonemes is True)

        if _phonemes is False:
            _select.add_attribute("aria-describedby", "tailorphon_import_source_state")

            _state = HTMLNode(panel.identifier, None, "p", value=MSG_ERRORS["no_phonemes"],
                              attributes={"id": "tailorphon_import_source_state"})
            panel.append_child(_state)

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_language_choice(panel: TagNode, new_language: bool) -> None:
        """Append the choice between a language of SPPAS and a new one.

        :param panel: (TagNode) The group of the fields of the action
        :param new_language: (bool) The user chose a new one

        """
        _chosen = "sppas"

        if new_language is True:
            _chosen = "new"

        _group = swappToggleSection(panel.identifier, None, "tailorphon_import_choice", MSG_LANGUAGE_OF_DICTIONARY)
        panel.append_child(_group)

        for _choice in MSG_LANGUAGE_CHOICES:
            _group.append_choice("tailorphon_import_choice_" + _choice, _choice, MSG_LANGUAGE_CHOICES[_choice],
                                 _choice == _chosen, {"form": "tailorphon_form"})

    # -----------------------------------------------------------------------

    def __append_import_button(self, panel: TagNode, has_language: bool, is_corpus: bool) -> None:
        """Append why the button is disabled, hidden when it is not, and the button.

        :param panel: (TagNode) The group of the fields of the action
        :param has_language: (bool) The user gave a language, or the code of a new one
        :param is_corpus: (bool) The user chose to import a phonetized corpus

        """
        _state = HTMLNode(panel.identifier, None, "p", value=MSG_ERRORS["no_language"],
                          attributes={"id": "tailorphon_import_state"})
        panel.append_child(_state)

        # The button opens the window to choose the file, if there is one, or it loads the files which were
        # already given.
        _action = tailorphon_actions.import_dictionary
        _name = _action.get_name()
        _text = MSG_MENU_ACTIONS[_name]
        _has_window = self._extras[tailorphon_extras.resources]["file_chooser"]

        if _has_window is True and is_corpus is False:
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
        if has_language is True:
            _state.add_attribute("hidden", None)
        else:
            _button.add_attribute("disabled", None)
            _button.add_attribute("aria-describedby", "tailorphon_import_state")

    # -----------------------------------------------------------------------
    # Private: the action to create a dictionary
    # -----------------------------------------------------------------------

    def __append_created_language(self, panel: TagNode, name: str, label: str, chosen: str, required: bool) -> None:
        """Append the choice of a language whose dictionary is read, hidden when it is not required.

        :param panel: (TagNode) The group of the fields of the action
        :param name: (str) Name of the field
        :param label: (str) What is chosen in the field
        :param chosen: (str) The language the field shows, empty for the first one
        :param required: (bool) What the user chose to create the dictionary from requires this language

        """
        _identifier = name + "_field"
        _field = TagNode(panel.identifier, _identifier, "div", attributes={"id": _identifier})

        if required is False:
            _field.add_attribute("hidden", None)

        panel.append_child(_field)

        _select = swappTailorphonTags.append_select(_field, name, label)
        self.__append_languages(_select, chosen)

    # -----------------------------------------------------------------------

    def __append_created_sources(self, panel: TagNode, chosen: str) -> None:
        """Append the choice of what the dictionary is created from.

        :param panel: (TagNode) The group of the fields of the action
        :param chosen: (str) What the user chose, empty if nothing

        """
        _resources = self._extras[tailorphon_extras.resources]
        _relevant = {
            "empty": True,
            "fillers": _resources["fillers"],
            "language": len(_resources["languages"]) >= 1,
            "two_languages": len(_resources["languages"]) >= 2
        }
        _select = swappTailorphonTags.append_select(panel, "tailorphon_create_choice", MSG_CREATE_CHOICE)
        for _source in MSG_CREATED_SOURCES:
            swappTailorphonTags.append_option(_select, _source, MSG_CREATED_SOURCES[_source], _source == chosen,
                                              _relevant[_source])
