"""
:filename: sppas.ui.swapp.app_tailorphon.models.actions.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The actions of the Tailorphon application.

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

from sppas.ui.swapp.swapp_base.swapp_names import swappBaseNames

from .action import swappAction
from .action_names import action_names

# ---------------------------------------------------------------------------


class swappActions(swappBaseNames):
    """Every action of the page, in the order the page shows them.

    What is known of an action is written here, and nowhere else. The classes which
    need to know something of an action ask it, and do not compare its name: whether
    it is relevant, what its form asks for, or how it is done.

    To add an action, it is described here, its texts are added to the messages, and
    the operation which does it is given to the class of its kind.

    Each action is an attribute. It can't be modified, and none can be added.

    :example:
    >>> actions = swappActions()
    >>> actions.look_up.get_given()
    ("token",)
    >>> actions.get("tailor").get_name()
    "open"

    """

    def __init__(self):
        """Create the actions."""
        # Most of them only require that a dictionary is open.
        _open = (action_names.dictionary,)
        super().__init__(
            # The menu. The forms of the loadings are always in the page: they are not asked for.
            import_dictionary=swappAction("import", action_names.menu, action_names.loading,
                                          requirements=(action_names.local_server,), is_long=True,
                                          other_task="tailor_file"),
            open=swappAction("open", action_names.menu, action_names.loading, requirements=(action_names.reference,),
                             is_long=True, other_task="tailor"),
            create=swappAction("create", action_names.menu, action_names.loading, is_long=True,
                               other_task="create_dictionary"),
            save=swappAction("save", action_names.menu, action_names.saving, requirements=_open,
                             other_task="save_as"),
            export=swappAction("export", action_names.menu, action_names.saving, (action_names.exported,), _open,
                               is_long=True),
            # The domains of the action bar.
            look_up=swappAction("look_up", action_names.consultation, action_names.search, (action_names.token,),
                                _open),
            extract=swappAction("extract", action_names.consultation, action_names.search, (action_names.criteria,),
                                _open, is_long=True, other_task="extract_any"),
            syllabify=swappAction("syllabify", action_names.consultation, action_names.syllabification,
                                  (action_names.rules_language,), (action_names.dictionary, action_names.syllabifier),
                                  is_long=True),
            rewrite=swappAction("rewrite", action_names.consultation),
            distribution=swappAction("distribution", action_names.consultation, action_names.search,
                                     (action_names.ngrams,), _open, is_long=True),
            homophones=swappAction("homophones", action_names.consultation, action_names.search, requirements=_open,
                                   is_long=True),
            minimal_pairs=swappAction("minimal_pairs", action_names.consultation, action_names.search,
                                      requirements=_open, is_long=True),
            orthographic_neighbors=swappAction("orthographic_neighbors", action_names.consultation,
                                               action_names.search, (action_names.token,), _open, is_long=True),
            pronunciation_neighbors=swappAction("pronunciation_neighbors", action_names.consultation,
                                                action_names.search, (action_names.token,), _open, is_long=True),
            add_token=swappAction("add_token", action_names.modification, action_names.modification,
                                  (action_names.token, action_names.pronunciations), _open),
            remove_token=swappAction("remove_token", action_names.modification, action_names.modification,
                                     (action_names.token,), _open),
            remove_tokens=swappAction("remove_tokens", action_names.modification, action_names.search,
                                      (action_names.criteria,), _open, is_long=True,
                                      other_task="remove_tokens_any"),
            add_pronunciation=swappAction("add_pronunciation", action_names.modification, action_names.modification,
                                          (action_names.token, action_names.pronunciation), _open),
            change_pronunciation=swappAction("change_pronunciation", action_names.modification,
                                             action_names.modification,
                                             (action_names.token, action_names.variant, action_names.replacement),
                                             _open),
            remove_pronunciation=swappAction("remove_pronunciation", action_names.modification,
                                             action_names.modification, (action_names.token, action_names.variant),
                                             _open),
            remove_pronunciations=swappAction("remove_pronunciations", action_names.modification),
            restore=swappAction("restore", action_names.modification, action_names.modification, (action_names.rank,),
                                (action_names.dictionary, action_names.removed_token)),
            suspicious_pronunciations=swappAction("suspicious_pronunciations", action_names.verification,
                                                  action_names.search, (action_names.thresholds,), _open,
                                                  is_long=True),
            words_without_pronunciation=swappAction("words_without_pronunciation", action_names.verification),
            suggest=swappAction("suggest", action_names.suggestion),
            write_rule=swappAction("write_rule", action_names.rules),
            apply_rules=swappAction("apply_rules", action_names.rules),
            missing_tokens=swappAction("missing_tokens", action_names.corpus),
            faked_spellings=swappAction("faked_spellings", action_names.corpus),
            chosen_variants=swappAction("chosen_variants", action_names.corpus),
            # The dialog of a result.
            save_result=swappAction("save_result", kind=action_names.saving, requirements=_open),
            create_from_result=swappAction("create_from_result", kind=action_names.loading, requirements=_open,
                                           is_long=True),
            # The dialog which asks to confirm a removal.
            remove_found_tokens=swappAction("remove_found_tokens", kind=action_names.modification,
                                            requirements=_open, is_long=True)
        )

    # -----------------------------------------------------------------------

    def get_all(self) -> list:
        """Return the actions, in the order the page shows them (list of swappAction)."""
        _actions = list()
        for _value in vars(self).values():
            if isinstance(_value, swappAction) is True:
                _actions.append(_value)

        return _actions

    # -----------------------------------------------------------------------

    def get_group(self, group: str) -> list:
        """Return the actions whose button is in a part of the page, in the order it shows them.

        :param group: (str) The menu, or a domain of the action bar
        :return: (list of swappAction)

        """
        return [_action for _action in self.get_all() if _action.get_group() == group]

    # -----------------------------------------------------------------------

    def has(self, task: str) -> bool:
        """Return True if a task is the one of an action.

        :param task: (str) A task
        :return: (bool)

        """
        for _action in self.get_all():
            if _action.does(task) is True:
                return True

        return False

    # -----------------------------------------------------------------------

    def get(self, task: str) -> swappAction:
        """Return the action a task does.

        :param task: (str) A task
        :raises: sppasKeyError: No action has this task
        :return: (swappAction)

        """
        for _action in self.get_all():
            if _action.does(task) is True:
                return _action

        raise sppasKeyError("actions", task)

# ---------------------------------------------------------------------------


tailorphon_actions = swappActions()
