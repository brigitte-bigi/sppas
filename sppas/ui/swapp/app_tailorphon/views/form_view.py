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

from ..tailorphon_msg import MSG_ACTIONS
from ..tailorphon_msg import MSG_BUTTONS
from ..tailorphon_msg import MSG_COLUMNS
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

    It has the fields the action requires, filled with what the controller proposes,
    and the button which does the action. There is a single form in the page at a
    time: the one of the last action the user asked for.

    Some forms have to be updated while the user is filling them: to write one more
    pronunciation, or to choose a pronunciation of the token which was just written.
    These fields and buttons have the attribute data-asks: the script of the page
    asks again for the form, with the task this attribute gives.

    The form of the extraction is not here: see swappCriteriaView.

    """

    def create(self) -> TagNode:
        """Return the form of the action the record says to show (TagNode)."""
        _task = self._extras["form"]
        # It is not an action of the page: this form is shown when an imported dictionary is saved for the
        # first time.
        if _task == "save_as":
            return self.__create_save_as()
        _form = swappTailorphonTags.create_fieldset(self._parent, "tailorphon_action_form", MSG_ACTIONS[_task])
        if _task == "syllabify":
            self.__append_rules_language(_form)
        elif _task == "distribution":
            self.__append_ngrams(_form)
        elif _task == "suspicious_pronunciations":
            self.__append_thresholds(_form)
        elif _task == "restore":
            self.__append_removed_tokens(_form)
        else:
            self.__append_token(_form, _task)
        _button = swappTailorphonTags.create_task_button(_form.identifier, "tailorphon_action_submit",
                                                         MSG_BUTTONS[_task], _task)
        # No token was removed: there is nothing to choose.
        if _task == "restore" and len(self._extras["proposed"]["removed"]) == 0:
            _button.add_attribute("disabled", None)
        _form.append_child(_button)
        return _form

    # -----------------------------------------------------------------------
    # Private: the form of each action
    # -----------------------------------------------------------------------

    def __create_save_as(self) -> TagNode:
        """Return the form to save an imported dictionary: the path and the name of its file (TagNode)."""
        _form = swappTailorphonTags.create_fieldset(self._parent, "tailorphon_action_form", MSG_SAVE_DICTIONARY)
        swappTailorphonTags.append_input(_form, "tailorphon_dictionary_path", MSG_PATH)
        swappTailorphonTags.append_input(_form, "tailorphon_dictionary_name", MSG_NAME)
        _form.append_child(swappTailorphonTags.create_task_button(_form.identifier, "tailorphon_action_submit",
                                                                  MSG_MENU_ACTIONS["save"], "save_as"))
        return _form

    # -----------------------------------------------------------------------

    def __append_rules_language(self, form: TagNode) -> None:
        """Append the choice of the language whose rules are applied, the first one being chosen.

        :param form: (TagNode) The form

        """
        _select = swappTailorphonTags.append_select(form, "tailorphon_rules_language", MSG_RULES_LANGUAGE)
        for _i, _language in enumerate(self._extras["proposed"]["languages"]):
            swappTailorphonTags.append_option(_select, _language, _language, _i == 0)

    # -----------------------------------------------------------------------

    def __append_ngrams(self, form: TagNode) -> None:
        """Append the n of the n-grams, and the choice of their unit.

        :param form: (TagNode) The form

        """
        swappTailorphonTags.append_input(form, "tailorphon_n", MSG_N, "2", "number")
        _select = swappTailorphonTags.append_select(form, "tailorphon_unit", MSG_UNIT)
        # The units of the syllables are disabled, and not removed, when the dictionary is not
        # syllabified.
        for _unit in MSG_UNITS:
            swappTailorphonTags.append_option(_select, _unit, MSG_UNITS[_unit],
                                              relevant=_unit in self._extras["proposed"]["units"])

    # -----------------------------------------------------------------------

    def __append_thresholds(self, form: TagNode) -> None:
        """Append the thresholds a pronunciation is suspicious with.

        :param form: (TagNode) The form

        """
        _thresholds = self._extras["proposed"]["thresholds"]
        for _name in MSG_THRESHOLDS:
            swappTailorphonTags.append_input(form, "tailorphon_threshold_" + _name, MSG_THRESHOLDS[_name],
                                             str(_thresholds[_name]), "number")

    # -----------------------------------------------------------------------

    def __append_removed_tokens(self, form: TagNode) -> None:
        """Append the removed tokens, and the choice of the one to restore.

        The same token can be there twice: each one is named with its rank.

        :param form: (TagNode) The form

        """
        _rows = list()
        for _rank, (_token, _pronunciations) in enumerate(self._extras["proposed"]["removed"], 1):
            for _pronunciation in _pronunciations:
                _rows.append((_token, _pronunciation, str(_rank)))
        _div = TagNode(form.identifier, None, "div", attributes={"class": "scrolled-panel"})
        form.append_child(_div)
        _div.append_child(swappTableNode(_div.identifier, MSG_REMOVED_TOKENS,
                                         (MSG_COLUMNS["token"], MSG_COLUMNS["pronunciation"], MSG_RANK), _rows))
        _select = swappTailorphonTags.append_select(form, "tailorphon_rank", MSG_COLUMNS["token"])
        for _rank, (_token, _pronunciations) in enumerate(self._extras["proposed"]["removed"], 1):
            swappTailorphonTags.append_option(_select, str(_rank), MSG_REMOVED_TOKEN.format(_token, _rank))

    # -----------------------------------------------------------------------

    def __append_token(self, form: TagNode, task: str) -> None:
        """Append the token an action is given, and its pronunciations if the action bears on them.

        :param form: (TagNode) The form
        :param task: (str) The task of the action

        """
        _proposed = self._extras["proposed"]
        _token = swappTailorphonTags.append_input(form, "tailorphon_token", MSG_COLUMNS["token"], _proposed["token"])
        if task == "add_token":
            self.__append_pronunciations(form)
        elif task == "add_pronunciation":
            form.append_child(swappPronunciationNode(form.identifier, "tailorphon_pronunciation",
                                                     MSG_COLUMNS["pronunciation"], _proposed["pronunciation"],
                                                     _proposed["phonemes"]))
        elif task in ("change_pronunciation", "remove_pronunciation"):
            # The pronunciations to choose are the ones of the token: the form is asked for again when the
            # token changes.
            _token.add_attribute("data-asks", task + "_next_form")
            _select = swappTailorphonTags.append_select(form, "tailorphon_pronunciation", MSG_COLUMNS["pronunciation"])
            for _variant in _proposed["variants"]:
                swappTailorphonTags.append_option(_select, _variant, _variant, _variant == _proposed["pronunciation"])
        if task == "change_pronunciation":
            form.append_child(swappPronunciationNode(form.identifier, "tailorphon_new_pronunciation",
                                                     MSG_NEW_PRONUNCIATION, _proposed["new_pronunciation"],
                                                     _proposed["phonemes"]))

    # -----------------------------------------------------------------------

    def __append_pronunciations(self, form: TagNode) -> None:
        """Append the pronunciations of a new token, and the button to write one more.

        :param form: (TagNode) The form

        """
        _proposed = self._extras["proposed"]
        for _i, _pronunciation in enumerate(_proposed["pronunciations"], 1):
            _label = MSG_COLUMNS["pronunciation"]
            # The fields need distinct labels for a screen reader.
            if _i > 1:
                _label = MSG_NUMBERED_PRONUNCIATION.format(_i)
            form.append_child(swappPronunciationNode(form.identifier, "tailorphon_pronunciations_{:d}".format(_i),
                                                     _label, _pronunciation, _proposed["phonemes"]))
        form.append_child(HTMLNode(form.identifier, "tailorphon_one_more", "button", value=MSG_ONE_MORE_PRONUNCIATION,
                                   attributes={"id": "tailorphon_one_more", "type": "button",
                                               "data-asks": "add_token_next_form"}))
