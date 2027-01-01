"""
:filename: sppas.ui.swapp.app_tailorphon.views.form_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form of an action.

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

from ..models.action_names import action_names
from ..models.actions import tailorphon_actions
from ..models.columns import tailorphon_columns
from ..tailorphon_exc import swappNoIPA
from ..tailorphon_msg import MSG_ACTIONS
from ..tailorphon_msg import MSG_BUTTONS
from ..tailorphon_msg import MSG_COLUMNS
from ..tailorphon_msg import MSG_ENCODING
from ..tailorphon_msg import MSG_ENCODINGS
from ..tailorphon_msg import MSG_ERRORS
from ..tailorphon_msg import MSG_EXPORTED
from ..tailorphon_msg import MSG_EXPORTED_CHOICES
from ..tailorphon_msg import MSG_MENU_ACTIONS
from ..tailorphon_msg import MSG_N
from ..tailorphon_msg import MSG_NAME
from ..tailorphon_msg import MSG_NEW_PRONUNCIATION
from ..tailorphon_msg import MSG_NUMBERED_PRONUNCIATION
from ..tailorphon_msg import MSG_ONE_MORE_PRONUNCIATION
from ..tailorphon_msg import MSG_PATH
from ..tailorphon_msg import MSG_RANK
from ..tailorphon_msg import MSG_REMOVED_TOKEN
from ..tailorphon_msg import MSG_REMOVED_TOKENS
from ..tailorphon_msg import MSG_RULES_LANGUAGE
from ..tailorphon_msg import MSG_SAVE_DICTIONARY
from ..tailorphon_msg import MSG_THRESHOLDS
from ..tailorphon_msg import MSG_UNIT
from ..tailorphon_msg import MSG_UNITS

from .base_part_view import swappBasePartView
from .nodes.pronunciation_node import swappPronunciationNode
from .nodes.table_node import swappTableNode
from .nodes.tags import swappTailorphonTags

# ---------------------------------------------------------------------------


class swappFormView(swappBasePartView):
    """The form of an action on the dictionary.

    It has the fields the action requires, as the controller filled them in, and the
    button which does the action. There is a single form in the page at a
    time: the one of the last action the user asked for.

    Some forms have to be updated while the user is filling them: to write one more
    pronunciation, to choose a pronunciation of the token which was just written, or
    to export the lexicon, which requires no file, instead of the dictionary.
    These fields and buttons have the attribute data-asks: the script of the page
    asks again for the form, with the task this attribute gives.

    The form of the extraction is not here: see swappCriteriaView.

    """

    def create(self) -> TagNode:
        """Return the form of the action the record says to show (TagNode)."""
        _task = self._shown.form_task

        # It is not an action of the page: this form is shown when an imported or a created dictionary is
        # saved for the first time.
        if _task == tailorphon_actions.save.get_other_task():
            return self.__create_save_as()

        _form = swappTailorphonTags.create_fieldset(self._parent, "tailorphon_action_form", MSG_ACTIONS[_task])
        _fields = {
            action_names.token: self.__append_token,
            action_names.pronunciations: self.__append_pronunciations,
            action_names.pronunciation: self.__append_pronunciation,
            action_names.variant: self.__append_variants,
            action_names.replacement: self.__append_replacement,
            action_names.rank: self.__append_removed_tokens,
            action_names.rules_language: self.__append_rules_language,
            action_names.ngrams: self.__append_ngrams,
            action_names.thresholds: self.__append_thresholds,
            action_names.exported: self.__append_exported
        }
        _action = tailorphon_actions.get(_task)
        for _name in _action.get_given():
            _fields[_name](_form)

        _button = swappTailorphonTags.create_task_button(_form.identifier, "tailorphon_action_submit",
                                                         MSG_BUTTONS[_task], _task)

        # No token was removed: there is nothing to choose.
        if action_names.rank in _action.get_given() and \
                len(self._shown.form.removed) == 0:
            _button.add_attribute("disabled", None)

        _form.append_child(_button)

        return _form

    # -----------------------------------------------------------------------
    # Private: the form of each action
    # -----------------------------------------------------------------------

    def __create_save_as(self) -> TagNode:
        """Return the form to save an imported or a created dictionary: the path and the name of its file (TagNode)."""
        _form = swappTailorphonTags.create_fieldset(self._parent, "tailorphon_action_form", MSG_SAVE_DICTIONARY)
        swappTailorphonTags.append_input(_form, self._shown.form.path, MSG_PATH)
        swappTailorphonTags.append_input(_form, self._shown.form.name, MSG_NAME)

        _action = tailorphon_actions.save
        _name = _action.get_name()
        _text = MSG_MENU_ACTIONS[_name]
        _button = swappTailorphonTags.create_task_button(_form.identifier, "tailorphon_action_submit", _text,
                                                         _action.get_other_task())
        _form.append_child(_button)

        return _form

    # -----------------------------------------------------------------------

    def __append_exported(self, form: TagNode) -> None:
        """Append the choice of what is exported and, for the dictionary, its file and its encoding.

        :param form: (TagNode) The form

        """
        _action = tailorphon_actions.get(self._shown.form_task)
        _exported = self._shown.form.exported
        _file = self._shown.form.file

        _select = swappTailorphonTags.append_select(form, _exported, MSG_EXPORTED)
        _select.add_attribute("data-asks", _action.get_next_form_task())
        swappTailorphonTags.append_choices(_select, _exported, MSG_EXPORTED_CHOICES)

        # The place and the name of the lexicon are the ones of its language: the user has nothing to give.
        if _exported.choice.is_lexicon() is True:
            return

        if _file.has_path() is True:
            swappTailorphonTags.append_input(form, _file.path, MSG_PATH)

        swappTailorphonTags.append_input(form, _file.name, MSG_NAME)

        self.__append_encodings(form)

    # -----------------------------------------------------------------------

    def __append_encodings(self, form: TagNode) -> None:
        """Append the choice of the phoneme encoding, and why IPA can't be chosen, if so.

        :param form: (TagNode) The form

        """
        _encoding = self._shown.form.encoding
        _select = swappTailorphonTags.append_select(form, _encoding, MSG_ENCODING)
        swappTailorphonTags.append_choices(_select, _encoding, MSG_ENCODINGS)

        if _encoding.choice.is_ipa_enabled() is False:
            _select.add_attribute("aria-describedby", "tailorphon_export_encoding_state")

            _state = HTMLNode(form.identifier, None, "p", value=MSG_ERRORS[swappNoIPA],
                              attributes={"id": "tailorphon_export_encoding_state"})
            form.append_child(_state)

    # -----------------------------------------------------------------------

    def __append_rules_language(self, form: TagNode) -> None:
        """Append the choice of the language whose rules are applied.

        :param form: (TagNode) The form

        """
        _field = self._shown.form.rules_language
        _select = swappTailorphonTags.append_select(form, _field, MSG_RULES_LANGUAGE)
        for _language in self._shown.form.languages:
            swappTailorphonTags.append_option(_select, _language, _language, _language == _field.value)

    # -----------------------------------------------------------------------

    def __append_ngrams(self, form: TagNode) -> None:
        """Append the n of the n-grams, and the choice of their unit.

        :param form: (TagNode) The form

        """
        swappTailorphonTags.append_input(form, self._shown.form.n, MSG_N, "number")

        _unit = self._shown.form.unit
        _select = swappTailorphonTags.append_select(form, _unit, MSG_UNIT)
        swappTailorphonTags.append_choices(_select, _unit, MSG_UNITS)

    # -----------------------------------------------------------------------

    def __append_thresholds(self, form: TagNode) -> None:
        """Append the thresholds a pronunciation is suspicious with.

        :param form: (TagNode) The form

        """
        _thresholds = self._shown.form.thresholds
        for _name in MSG_THRESHOLDS:
            swappTailorphonTags.append_input(form, _thresholds[_name], MSG_THRESHOLDS[_name], "number")

    # -----------------------------------------------------------------------

    def __append_removed_tokens(self, form: TagNode) -> None:
        """Append the removed tokens, and the choice of the one to restore.

        The same token can be there twice: each one is named with its rank.

        :param form: (TagNode) The form

        """
        _rows = list()
        for _rank, (_token, _pronunciations) in enumerate(self._shown.form.removed, 1):
            for _pronunciation in _pronunciations:
                _rows.append((_token, _pronunciation, str(_rank)))

        _div = TagNode(form.identifier, None, "div", attributes={"class": "scrolled-panel"})
        form.append_child(_div)

        _token_column = MSG_COLUMNS[tailorphon_columns.token]
        _pronunciation_column = MSG_COLUMNS[tailorphon_columns.pronunciation]
        _columns = (_token_column, _pronunciation_column, MSG_RANK)

        _table = swappTableNode(_div.identifier, MSG_REMOVED_TOKENS, _columns, _rows)
        _div.append_child(_table)

        _select = swappTailorphonTags.append_select(form, self._shown.form.rank, MSG_COLUMNS[tailorphon_columns.token])
        for _rank, (_token, _pronunciations) in enumerate(self._shown.form.removed, 1):
            _text = MSG_REMOVED_TOKEN.format(_token, _rank)
            swappTailorphonTags.append_option(_select, str(_rank), _text)

    # -----------------------------------------------------------------------

    def __append_token(self, form: TagNode) -> None:
        """Append the token an action is given.

        :param form: (TagNode) The form

        """
        _token = swappTailorphonTags.append_input(form, self._shown.form.token, MSG_COLUMNS[tailorphon_columns.token])

        # The pronunciations to choose are the ones of the token: the form is asked for again when the token
        # changes.
        _action = tailorphon_actions.get(self._shown.form_task)
        if action_names.variant in _action.get_given():
            _token.add_attribute("data-asks", _action.get_next_form_task())

    # -----------------------------------------------------------------------

    def __append_pronunciation(self, form: TagNode) -> None:
        """Append a new pronunciation of the token.

        :param form: (TagNode) The form

        """
        _field = swappPronunciationNode(form.identifier, self._shown.form.pronunciation,
                                        MSG_COLUMNS[tailorphon_columns.pronunciation], self._shown.form.phonemes)
        form.append_child(_field)

    # -----------------------------------------------------------------------

    def __append_variants(self, form: TagNode) -> None:
        """Append the choice of one of the pronunciations of the token.

        :param form: (TagNode) The form

        """
        _field = self._shown.form.pronunciation
        _select = swappTailorphonTags.append_select(form, _field, MSG_COLUMNS[tailorphon_columns.pronunciation])
        for _token, _variant in self._shown.form.variants:
            swappTailorphonTags.append_option(_select, _variant, _variant, _variant == _field.value)

    # -----------------------------------------------------------------------

    def __append_replacement(self, form: TagNode) -> None:
        """Append the pronunciation which replaces the chosen one.

        :param form: (TagNode) The form

        """
        _field = swappPronunciationNode(form.identifier, self._shown.form.new_pronunciation, MSG_NEW_PRONUNCIATION,
                                        self._shown.form.phonemes)
        form.append_child(_field)

    # -----------------------------------------------------------------------

    def __append_pronunciations(self, form: TagNode) -> None:
        """Append the pronunciations of a new token, and the button to write one more.

        :param form: (TagNode) The form

        """
        for _i, _field in enumerate(self._shown.form.pronunciations, 1):
            _label = MSG_COLUMNS[tailorphon_columns.pronunciation]

            # The fields need distinct labels for a screen reader.
            if _i > 1:
                _label = MSG_NUMBERED_PRONUNCIATION.format(_i)

            _node = swappPronunciationNode(form.identifier, _field, _label, self._shown.form.phonemes)
            form.append_child(_node)

        _action = tailorphon_actions.get(self._shown.form_task)
        _one_more = HTMLNode(form.identifier, "tailorphon_one_more", "button", value=MSG_ONE_MORE_PRONUNCIATION)
        _one_more.add_attribute("id", "tailorphon_one_more")
        _one_more.add_attribute("type", "button")
        _one_more.add_attribute("data-asks", _action.get_next_form_task())
        form.append_child(_one_more)
