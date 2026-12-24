"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_panels.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The parts of the page of the Tailorphon application.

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
import html
import os

from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.core.config import separators
from sppas.src.analysis.dictpronstats import FAR_MORE
from sppas.src.analysis.dictpronstats import FEWER
from sppas.src.analysis.dictpronstats import MORE
from sppas.ui import _

from ..nodes.dialogs.hdialog import MSG_ACTION_NO
from ..nodes.dialogs.hdialog import MSG_ACTION_YES
from ..services.files.files_view import MSG_BROWSE

from .tailorphon_consultation import MSG_NO_TOKEN
from .tailorphon_consultation import UNIT_PHONEMES
from .tailorphon_consultation import UNIT_SYLLABLES
from .tailorphon_consultation import UNIT_SYLLABLE_CLASSES
from .tailorphon_consultation import UNIT_SYLLABLE_STRUCTURES
from .tailorphon_record import ANSWER_NO
from .tailorphon_record import ANSWER_YES
from .tailorphon_record import DOMAINS
from .tailorphon_record import FIELD_ANSWER
from .tailorphon_record import FIELD_ASKING_TASK
from .tailorphon_record import FIELD_IMPORT_CHOICE
from .tailorphon_record import FIELD_IMPORT_CODE
from .tailorphon_record import FIELD_IMPORT_LANGUAGE
from .tailorphon_record import FIELD_N
from .tailorphon_record import FIELD_NAME
from .tailorphon_record import FIELD_NEW_PRONUNCIATION
from .tailorphon_record import FIELD_OPEN_LANGUAGE
from .tailorphon_record import FIELD_PATH
from .tailorphon_record import FIELD_PRONUNCIATION
from .tailorphon_record import FIELD_PRONUNCIATIONS
from .tailorphon_record import FIELD_RANK
from .tailorphon_record import FIELD_RESULT_N
from .tailorphon_record import FIELD_RESULT_TASK
from .tailorphon_record import FIELD_RESULT_THRESHOLDS
from .tailorphon_record import FIELD_RESULT_TOKEN
from .tailorphon_record import FIELD_RESULT_UNIT
from .tailorphon_record import FIELD_RULES_LANGUAGE
from .tailorphon_record import FIELD_THRESHOLDS
from .tailorphon_record import FIELD_TOKEN
from .tailorphon_record import FIELD_UNIT
from .tailorphon_record import LANGUAGE_NEW
from .tailorphon_record import LANGUAGE_OF_SPPAS
from .tailorphon_record import TASK_IMPORT
from .tailorphon_record import TASK_OPEN
from .tailorphon_record import TASK_CREATE
from .tailorphon_record import TASK_SAVE
from .tailorphon_record import TASK_EXPORT
from .tailorphon_record import TASK_TAILOR
from .tailorphon_record import TASK_TAILOR_FILE
from .tailorphon_record import TASK_LOOK_UP
from .tailorphon_record import TASK_EXTRACT
from .tailorphon_record import TASK_SYLLABIFY
from .tailorphon_record import TASK_REWRITE
from .tailorphon_record import TASK_DISTRIBUTION
from .tailorphon_record import TASK_HOMOPHONES
from .tailorphon_record import TASK_MINIMAL_PAIRS
from .tailorphon_record import TASK_ORTHOGRAPHIC_NEIGHBORS
from .tailorphon_record import TASK_PRONUNCIATION_NEIGHBORS
from .tailorphon_record import TASK_ADD_TOKEN
from .tailorphon_record import TASK_REMOVE_TOKEN
from .tailorphon_record import TASK_REMOVE_TOKENS
from .tailorphon_record import TASK_ADD_PRONUNCIATION
from .tailorphon_record import TASK_CHANGE_PRONUNCIATION
from .tailorphon_record import TASK_REMOVE_PRONUNCIATION
from .tailorphon_record import TASK_REMOVE_PRONUNCIATIONS
from .tailorphon_record import TASK_RESTORE
from .tailorphon_record import TASK_SAVE_RESULT
from .tailorphon_record import TASK_SUSPICIOUS
from .tailorphon_record import TASK_WITHOUT_PRONUNCIATION
from .tailorphon_record import TASK_SUGGEST
from .tailorphon_record import TASK_WRITE_RULE
from .tailorphon_record import TASK_APPLY_RULES
from .tailorphon_record import TASK_MISSING_TOKENS
from .tailorphon_record import TASK_FAKED_SPELLINGS
from .tailorphon_record import TASK_CHOSEN_VARIANTS
from .tailorphon_record import TASKS_WITH_FORM
from .tailorphon_record import TASKS_WITH_NEXT_FORM

# ---------------------------------------------------------------------------

# The section of the files, where the container of the provision of files is placed.
ID_FILES = "tailorphon_files_panel"

# The form which carries the record of Tailorphon: every field of the page belongs to it.
ID_FORM = "tailorphon_form"

# The section of the criteria.
ID_CRITERIA = "tailorphon_criteria"

# The actions on the dictionary, just above its table, and the form of the one the user asked for.
ID_ACTION_BAR = "tailorphon_action_bar"
ID_ACTION_FORM = "tailorphon_action_form"

# The button of the action, in its form.
ID_SUBMIT = "tailorphon_action_submit"

# The button to write one more pronunciation of a new token.
ID_ONE_MORE = "tailorphon_one_more"

# What is added to the identifier of the field of a pronunciation, for its KeyPiano.
ID_PIANO = "{:s}_piano"

# The table which shows the dictionary, and the footer of the dictionary.
ID_DICTIONARY = "tailorphon_dictionary_table"
ID_FOOTER = "tailorphon_dictionary_footer"

# The dialog of a result.
ID_RESULT_DIALOG = "tailorphon_result_dialog"

# The dialog which asks a question before something is replaced.
ID_CONFIRMATION_DIALOG = "tailorphon_confirmation_dialog"

# The actions to import a dictionary, to open one and to create one, which their button of the menu shows.
ID_IMPORT_PANEL = "tailorphon_import_panel"
ID_IMPORT_BUTTON = "tailorphon_import_button"
ID_IMPORT_STATE = "tailorphon_import_state"
ID_OPEN_STATE = "tailorphon_open_state"
ID_OPEN_PANEL = "tailorphon_open_panel"
ID_CREATE_PANEL = "tailorphon_create_panel"

# The fields of the action to import a dictionary, by the name the page sends
# them under, which is also the identifier of the field; the one of a choice is
# followed by its value.
ID_IMPORT_LANGUAGE = FIELD_IMPORT_LANGUAGE
ID_IMPORT_CODE = FIELD_IMPORT_CODE
ID_IMPORT_CHOICE = FIELD_IMPORT_CHOICE + "_{:s}"

# The field of the action to open a dictionary, by the name the page sends
# it under, which is also the identifier of the field.
ID_OPEN_LANGUAGE = FIELD_OPEN_LANGUAGE

# The field of the action to create a dictionary, by the name the page sends
# it under, which is also the identifier of the field.
ID_CREATE_CHOICE = "tailorphon_create_choice"

# The legend of the action to create a dictionary, which names its field.
ID_CREATE_LEGEND = "tailorphon_create_legend"

MSG_MENU = _("Menu of Tailorphon")
MSG_IMPORT_DICTIONARY = _("Import a dictionary")
MSG_OPEN_DICTIONARY = _("Open a dictionary")
MSG_CREATE_DICTIONARY = _("Create a dictionary")
MSG_LANGUAGE = _("Language")
MSG_LANGUAGE_OF_DICTIONARY = _("Language of the dictionary")
MSG_LANGUAGE_OF_SPPAS = _("A language of SPPAS")
MSG_LANGUAGE_NEW = _("A new language")
MSG_CHOOSE_LANGUAGE = _("Choose a language")
MSG_LANGUAGE_CODE = _("Code of the new language")
MSG_IMPORT = _("Import")
MSG_OPEN = _("Open")
MSG_CREATE = _("Create")
MSG_SAVE = _("Save")
MSG_EXPORT = _("Export")
MSG_PRONUNCIATIONS = _("The tokens and their pronunciations")
MSG_SYLLABIFIED = _("The tokens and their pronunciations, syllabified")
MSG_TOKEN = _("Token")
MSG_PRONUNCIATION = _("Pronunciation")
MSG_SYLLABLES = _("Syllables")
MSG_SYLLABLE_CLASSES = _("Syllable classes")
MSG_SYLLABLE_STRUCTURES = _("Syllable structures")
MSG_SAVED = _("{:s} — what you see is saved")
MSG_NOT_SAVED = _("{:s} — what you see is not saved")

# What a new dictionary is created from, in the order of the choice, each with
# the number of languages SPPAS has to provide a dictionary for.
NEW_DICTIONARIES = (
    (_("empty"), 0),
    (_("with the fillers only"), 0),
    (_("from the dictionary of a language"), 1),
    (_("by merging two languages"), 2),
    (_("by merging several dictionaries"), 1),
    (_("by importing a dictionary in IPA"), 0),
    (_("from a phonetized corpus"), 0)
)

MSG_ACTION_BAR = _("Actions on the dictionary")

# The name of each functional domain.
MSG_DOMAINS = {
    "consultation": _("Consultation"),
    "modification": _("Modification"),
    "verification": _("Verification"),
    "suggestion": _("Suggestion"),
    "rules": _("Phonological rules"),
    "corpus": _("Corpus")
}

# What each action on the dictionary does.
MSG_ACTIONS = {
    TASK_LOOK_UP: _("Look up a token"),
    TASK_EXTRACT: _("Extract the tokens that meet criteria"),
    TASK_SYLLABIFY: _("Syllabify the dictionary"),
    TASK_REWRITE: _("See the pronunciations in a representation or by a phonetic feature"),
    TASK_DISTRIBUTION: _("Compute a distribution"),
    TASK_HOMOPHONES: _("Find the homophones"),
    TASK_MINIMAL_PAIRS: _("Find the minimal pairs"),
    TASK_ORTHOGRAPHIC_NEIGHBORS: _("Look up the orthographic neighbors of a token"),
    TASK_PRONUNCIATION_NEIGHBORS: _("Look up the pronunciation neighbors of a token"),
    TASK_ADD_TOKEN: _("Add a token"),
    TASK_REMOVE_TOKEN: _("Remove a token"),
    TASK_REMOVE_TOKENS: _("Remove the tokens that meet criteria"),
    TASK_ADD_PRONUNCIATION: _("Add a pronunciation to a token"),
    TASK_CHANGE_PRONUNCIATION: _("Change a pronunciation of a token"),
    TASK_REMOVE_PRONUNCIATION: _("Remove a pronunciation of a token"),
    TASK_REMOVE_PRONUNCIATIONS: _("Remove the pronunciations that meet criteria"),
    TASK_RESTORE: _("Restore a token"),
    TASK_SUSPICIOUS: _("Find the suspicious pronunciations"),
    TASK_WITHOUT_PRONUNCIATION: _("Find the words of the lexicon that have no pronunciation"),
    TASK_SUGGEST: _("Obtain suggested pronunciations for a token"),
    TASK_WRITE_RULE: _("Write a phonological rule"),
    TASK_APPLY_RULES: _("Add the pronunciations the rules produce"),
    TASK_MISSING_TOKENS: _("Find the tokens of the corpus that are not in the dictionary"),
    TASK_FAKED_SPELLINGS: _("Add the faked spellings that occur often"),
    TASK_CHOSEN_VARIANTS: _("Find the variants the alignment chose")
}

MSG_N = _("n")
MSG_UNIT = _("Unit")
MSG_UNITS = {
    UNIT_PHONEMES: _("phonemes"),
    UNIT_SYLLABLES: _("syllables"),
    UNIT_SYLLABLE_CLASSES: _("syllable classes"),
    UNIT_SYLLABLE_STRUCTURES: _("syllable structures")
}
MSG_THRESHOLDS = {
    FEWER: _("Fewer phonemes than characters, times"),
    MORE: _("More phonemes than characters, times"),
    FAR_MORE: _("More phonemes than characters, second level, times")
}
MSG_LOOK_UP = _("Look up")
MSG_COMPUTE = _("Compute")
MSG_SYLLABIFY = _("Syllabify")
MSG_RULES_LANGUAGE = _("Language whose rules are applied")

# The button of each action which changes the dictionary.
MSG_CHANGES = {
    TASK_ADD_TOKEN: _("Add the token"),
    TASK_REMOVE_TOKEN: _("Remove the token"),
    TASK_ADD_PRONUNCIATION: _("Add the pronunciation"),
    TASK_CHANGE_PRONUNCIATION: _("Change the pronunciation"),
    TASK_REMOVE_PRONUNCIATION: _("Remove the pronunciation"),
    TASK_RESTORE: _("Restore the token")
}
MSG_ONE_MORE = _("Add a pronunciation")
MSG_NUMBERED_PRONUNCIATION = _("Pronunciation {:d}")
MSG_NEW_PRONUNCIATION = _("New pronunciation")
MSG_REMOVED_TOKENS = _("The removed tokens")
MSG_NO_LANGUAGE = _("Choose the language of the dictionary, or give a new one.")
MSG_FILE_WRITTEN = _("The file was written: {:s}")
MSG_FILE_READY = _("The file is ready. Download it:")
MSG_RANK = _("Rank")
MSG_REMOVED_TOKEN = _("{:s} (rank {:d})")
MSG_PHONEMES = _("Phonemes")
MSG_DELETE_PHONEME = _("Delete the last phoneme")
MSG_CLEAR_PRONUNCIATION = _("Clear the pronunciation")
MSG_FIND = _("Find")

# The n of a distribution the form shows at first.
DEFAULT_N = 2

# What the table of each result shows.
MSG_RESULTS = {
    TASK_LOOK_UP: _("The token looked up"),
    TASK_DISTRIBUTION: _("The distribution"),
    TASK_HOMOPHONES: _("The homophones"),
    TASK_MINIMAL_PAIRS: _("The minimal pairs"),
    TASK_ORTHOGRAPHIC_NEIGHBORS: _("The orthographic neighbors of the token"),
    TASK_PRONUNCIATION_NEIGHBORS: _("The pronunciation neighbors of the token"),
    TASK_SUSPICIOUS: _("The suspicious pronunciations")
}
MSG_GIVEN = _("{:s}: {:s}")
MSG_NOTHING_FOUND = _("Nothing was found.")
MSG_TOO_MANY = _("{:d} minimal pairs were found. They are too many to be shown.")
MSG_TOO_LARGE = _("They cannot be saved: their file would be too large to be downloaded.")
MSG_SAVE_RESULT = _("Save the result")
MSG_PATH = _("Path")
MSG_NAME = _("Name")

# ---------------------------------------------------------------------------


class swappTailorphonMenu(TagNode):
    """The menu of Tailorphon, which is not the nav of swapp.

    Five actions: the one to import a dictionary, which stands anywhere on
    the disk, and which shows the section of the files, where the user gives
    it, and the form to know its language; the one to open a dictionary of
    SPPAS, which shows the form to know its language; the one to create a
    dictionary, which shows the form to know what it is created from; the
    one to save the dictionary; and the one to export it, which shows the
    form to know how to export it. An action that is not relevant is
    disabled. The menu is the form which carries the record of Tailorphon,
    named for a screen reader, and the row of the buttons, a wrap-panel of
    Whakerexa. The browser does not validate the fields of this form, which
    are the ones of every action: the server says what is refused. Each
    button says what it does and holds the icon of Whakerexa it asks for by
    its name.

    A button which shows a part of the page is a disclosure button: it names
    that part, and says whether it is shown. A second click hides it, and
    sends nothing. The buttons to open a dictionary and to create one ask for
    their form with event_name: it is answered alone, and the page stays the
    same. So does the one to save the dictionary, which is answered with a
    dialog. The one to import a dictionary shows the section of the files: it
    is answered with the page.

    """

    def __init__(self, parent: str, relevant: list, asked: str, explained: bool):
        """Create the menu.

        :param parent: (str) Identifier of the node the menu is appended to
        :param relevant: (list of str) The tasks of the actions which are relevant
        :param asked: (str) The task the user asked for, empty if none
        :param explained: (bool) The page says why no dictionary can be opened, in the node ID_OPEN_STATE

        """
        super(swappTailorphonMenu, self).__init__(parent, ID_FORM, "form",
                                                  attributes={"id": ID_FORM, "method": "post",
                                                              "class": "wrap-panel", "aria-label": MSG_MENU,
                                                              "novalidate": None})

        self.append_child(swappTailorphonMenu.__action(self.identifier, TASK_IMPORT, "import", MSG_IMPORT,
                                                       ID_FILES + " " + ID_IMPORT_PANEL, relevant, asked))
        _open = swappTailorphonMenu.__action(self.identifier, TASK_OPEN, "open", MSG_OPEN,
                                             ID_OPEN_PANEL, relevant, asked)
        if explained is True:
            _open.add_attribute("aria-describedby", ID_OPEN_STATE)
        self.append_child(_open)
        self.append_child(swappTailorphonMenu.__action(self.identifier, TASK_CREATE, "add", MSG_CREATE,
                                                       ID_CREATE_PANEL, relevant, asked))
        self.append_child(swappTailorphonMenu.__action(self.identifier, TASK_SAVE, "save", MSG_SAVE,
                                                       "", relevant, asked))
        self.append_child(swappTailorphonMenu.__action(self.identifier, TASK_EXPORT, "export", MSG_EXPORT,
                                                       "", relevant, asked))

    # -----------------------------------------------------------------------

    @staticmethod
    def __action(parent: str, task: str, icon: str, text: str, controls: str, relevant: list, asked: str) -> HTMLNode:
        """Return the button of an action, disabled when it is not relevant.

        :param parent: (str) Identifier of the node the button is appended to
        :param task: (str) The task the button sends
        :param icon: (str) The name of the icon of Whakerexa the button holds
        :param text: (str) What the button says
        :param controls: (str) Identifiers of the parts of the page the button shows, empty if none
        :param relevant: (list of str) The tasks of the actions which are relevant
        :param asked: (str) The task the user asked for, empty if none
        :return: (HTMLNode)

        """
        _event = "event_bake"
        if task in (TASK_OPEN, TASK_CREATE, TASK_SAVE):
            _event = "event_name"
        _attributes = {"class": "action-button", "type": "submit", "name": _event, "value": task,
                       "data-icon": icon}
        if len(controls) > 0:
            _attributes["aria-controls"] = controls
            _attributes["aria-expanded"] = "false"
            if task == asked:
                _attributes["aria-expanded"] = "true"
        if (task in relevant) is False:
            _attributes["disabled"] = None
        return HTMLNode(parent, None, "button", value=text, attributes=_attributes)

# ---------------------------------------------------------------------------


class swappWrittenFile(TagNode):
    """What the dialog of the information says of a file written for the user.

    Its name, with its path, when the server is the local one; otherwise, the
    link which downloads it.

    """

    def __init__(self, parent: str, filename: str, address: str):
        """Create what is said of a file.

        :param parent: (str) Identifier of the node this one is appended to
        :param filename: (str) Name of the file, with its path
        :param address: (str) The address it is downloaded at, empty when the server is the local one

        """
        super(swappWrittenFile, self).__init__(parent, None, "div")

        if len(address) == 0:
            self.append_child(HTMLNode(self.identifier, None, "p",
                                       value=html.escape(MSG_FILE_WRITTEN.format(filename))))
        else:
            _name = html.escape(os.path.basename(filename), quote=True)
            self.append_child(HTMLNode(self.identifier, None, "p", value=MSG_FILE_READY))
            _p = TagNode(self.identifier, None, "p")
            _p.append_child(HTMLNode(_p.identifier, None, "a", value=_name,
                                     attributes={"href": html.escape(address, quote=True), "download": _name}))
            self.append_child(_p)

# ---------------------------------------------------------------------------


class swappConfirmationDialog(TagNode):
    """The question asked before something is replaced.

    The question, which names the dialog for a screen reader, and two
    buttons, "yes" and "no". The task which asks it, and what this task
    carried, are sent again with the answer. Its fields and its buttons
    belong to the form which carries the record of Tailorphon.

    """

    def __init__(self, parent: str, question: str, task: str, carried: dict):
        """Create the dialog of a question.

        :param parent: (str) Identifier of the node the dialog is appended to
        :param question: (str) What is asked
        :param task: (str) The task which asks it
        :param carried: (dict) What this task carried, by name of field

        """
        super(swappConfirmationDialog, self).__init__(parent, ID_CONFIRMATION_DIALOG, "dialog",
                                                      attributes={"id": ID_CONFIRMATION_DIALOG,
                                                                  "role": "alertdialog", "class": "hidden-alert",
                                                                  "aria-labelledby": ID_CONFIRMATION_DIALOG + "_p"})
        self.append_child(HTMLNode(self.identifier, None, "p", value=html.escape(question),
                                   attributes={"id": ID_CONFIRMATION_DIALOG + "_p"}))

        _fields = dict(carried)
        _fields[FIELD_ASKING_TASK] = task
        for _name in _fields:
            self.append_child(EmptyNode(self.identifier, None, "input",
                                        attributes={"type": "hidden", "form": ID_FORM, "name": _name,
                                                    "value": html.escape(_fields[_name], quote=True)}))

        for _answer, _text in ((ANSWER_YES, MSG_ACTION_YES), (ANSWER_NO, MSG_ACTION_NO)):
            self.append_child(HTMLNode(self.identifier, None, "button", value=_text,
                                       attributes={"type": "submit", "form": ID_FORM, "name": FIELD_ANSWER,
                                                   "value": _answer, "data-icon": _answer}))

# ---------------------------------------------------------------------------


class swappImportDictionaryPanel(TagNode):
    """The action to import a dictionary, a file the user gives.

    The language the dictionary is written for, and the button. The language
    is one of SPPAS, none being chosen beforehand, or a new one, with its
    code: the user says which with a toggle group of Whakerexa, and the field
    of the other is disabled. The button opens the window which
    chooses the file, and the dictionary is loaded at once. Without this
    window, the user gives the file in the section of the files, over this
    action, and the button loads it. The button is disabled until a language
    is given, and it is said why. The fields belong to the form which carries
    the record of Tailorphon. The action is hidden until the user asks for it
    with the menu.

    """

    def __init__(self, parent: str, languages: list, shown: bool, given: dict, browsing: bool):
        """Create the action to import a dictionary.

        :param parent: (str) Identifier of the node the panel is appended to
        :param languages: (list of str) The languages SPPAS provides a dictionary for
        :param shown: (bool) The user asked for it with the menu
        :param given: (dict) What the user gave: "new", True for a new language, "language", the one of SPPAS,
            and "code", the one of the new one. Empty if nothing was given
        :param browsing: (bool) The button opens the window which chooses the file

        """
        super(swappImportDictionaryPanel, self).__init__(parent, ID_IMPORT_PANEL, "fieldset",
                                                         attributes={"id": ID_IMPORT_PANEL})
        if shown is False:
            self.add_attribute("hidden", None)
        self.append_child(HTMLNode(self.identifier, None, "legend", value=MSG_IMPORT_DICTIONARY))

        _new = given.get("new", False)
        _language = given.get("language", "")
        self.__append_choice(_new)
        _code = given.get("code", "")
        self.__append_languages(languages, _language, _new)
        self.__append_field(ID_IMPORT_CODE, MSG_LANGUAGE_CODE, _code, _new is False)
        self.__append_button(browsing, len(_language) > 0 or len(_code) > 0)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_button(self, browsing: bool, has_language: bool) -> None:
        """Append why the button is disabled, hidden when it is not, and the button.

        :param browsing: (bool) The button opens the window which chooses the file
        :param has_language: (bool) The user gave the language

        """
        _state = HTMLNode(self.identifier, None, "p", value=MSG_NO_LANGUAGE, attributes={"id": ID_IMPORT_STATE})
        self.append_child(_state)
        _text = MSG_IMPORT
        if browsing is True:
            _text = MSG_BROWSE
        _button = HTMLNode(self.identifier, None, "button", value=_text,
                           attributes={"id": ID_IMPORT_BUTTON, "type": "submit", "form": ID_FORM,
                                       "name": "event_name", "value": TASK_TAILOR_FILE})
        self.append_child(_button)
        if has_language is True:
            _state.add_attribute("hidden", None)
        else:
            _button.add_attribute("disabled", None)
            _button.add_attribute("aria-describedby", ID_IMPORT_STATE)

    # -----------------------------------------------------------------------

    def __append_choice(self, new: bool) -> None:
        """Append the choice between a language of SPPAS and a new one.

        :param new: (bool) The choice is a new one

        """
        _group = TagNode(self.identifier, None, "section",
                         attributes={"class": "toggle-group", "role": "radiogroup",
                                     "aria-label": MSG_LANGUAGE_OF_DICTIONARY})
        self.append_child(_group)

        for _value, _text, _checked in ((LANGUAGE_OF_SPPAS, MSG_LANGUAGE_OF_SPPAS, new is False),
                                        (LANGUAGE_NEW, MSG_LANGUAGE_NEW, new is True)):
            _identifier = ID_IMPORT_CHOICE.format(_value)
            _label = TagNode(_group.identifier, None, "label", attributes={"class": "menuitem", "for": _identifier})
            _group.append_child(_label)
            _attributes = {"type": "radio", "id": _identifier, "name": FIELD_IMPORT_CHOICE, "form": ID_FORM,
                           "value": _value}
            if _checked is True:
                _attributes["checked"] = None
            _label.append_child(EmptyNode(_label.identifier, None, "input", attributes=_attributes))
            _label.append_child(HTMLNode(_label.identifier, None, "span", value=_text))

    # -----------------------------------------------------------------------

    def __append_languages(self, languages: list, chosen: str, disabled: bool) -> None:
        """Append the languages of SPPAS, after the text which asks to choose one.

        :param languages: (list of str) The languages SPPAS provides a dictionary for
        :param chosen: (str) The one which is chosen, empty if none
        :param disabled: (bool) The choice is a new language

        """
        self.append_child(HTMLNode(self.identifier, None, "label", value=MSG_LANGUAGE,
                                   attributes={"for": ID_IMPORT_LANGUAGE}))
        _select = TagNode(self.identifier, ID_IMPORT_LANGUAGE, "select",
                          attributes={"id": ID_IMPORT_LANGUAGE, "name": ID_IMPORT_LANGUAGE, "form": ID_FORM})
        if disabled is True:
            _select.add_attribute("disabled", None)
        self.append_child(_select)

        _select.append_child(HTMLNode(_select.identifier, None, "option", value=MSG_CHOOSE_LANGUAGE,
                                      attributes={"value": ""}))
        for _code in languages:
            _attributes = {"value": _code}
            if _code == chosen:
                _attributes["selected"] = None
            _select.append_child(HTMLNode(_select.identifier, None, "option", value=_code, attributes=_attributes))

    # -----------------------------------------------------------------------

    def __append_field(self, identifier: str, text: str, value: str, disabled: bool) -> None:
        """Append a field of the new language, after its label.

        :param identifier: (str) The identifier of the field, which is also its name
        :param text: (str) The text of its label
        :param value: (str) What the user wrote in it
        :param disabled: (bool) The choice is a language of SPPAS

        """
        self.append_child(HTMLNode(self.identifier, None, "label", value=text, attributes={"for": identifier}))
        _attributes = {"type": "text", "id": identifier, "name": identifier, "form": ID_FORM,
                       "value": html.escape(value, quote=True)}
        if disabled is True:
            _attributes["disabled"] = None
        self.append_child(EmptyNode(self.identifier, None, "input", attributes=_attributes))

# ---------------------------------------------------------------------------


class swappOpenDictionaryPanel(TagNode):
    """The action to open a dictionary of SPPAS.

    The language, to find its dictionary among the resources of SPPAS, and
    the button. Its fields belong to the form which carries the record of
    Tailorphon. It is hidden until the user asks for it with the menu.

    """

    def __init__(self, parent: str, languages: list, shown: bool):
        """Create the action to open a dictionary.

        :param parent: (str) Identifier of the node the panel is appended to
        :param languages: (list of str) The languages SPPAS provides a dictionary for
        :param shown: (bool) The user asked for it with the menu

        """
        super(swappOpenDictionaryPanel, self).__init__(parent, ID_OPEN_PANEL, "fieldset",
                                                       attributes={"id": ID_OPEN_PANEL})
        if shown is False:
            self.add_attribute("hidden", None)
        self.append_child(HTMLNode(self.identifier, None, "legend", value=MSG_OPEN_DICTIONARY))

        self.append_child(HTMLNode(self.identifier, None, "label", value=MSG_LANGUAGE,
                                   attributes={"for": ID_OPEN_LANGUAGE}))
        _language = TagNode(self.identifier, ID_OPEN_LANGUAGE, "select",
                            attributes={"id": ID_OPEN_LANGUAGE, "name": ID_OPEN_LANGUAGE, "form": ID_FORM})
        self.append_child(_language)
        for _code in languages:
            _language.append_child(HTMLNode(_language.identifier, None, "option", value=_code,
                                            attributes={"value": _code}))

        self.append_child(HTMLNode(self.identifier, None, "button", value=MSG_OPEN,
                                   attributes={"type": "submit", "form": ID_FORM, "name": "event_name",
                                               "value": TASK_TAILOR}))

# ---------------------------------------------------------------------------


class swappCreateDictionaryPanel(TagNode):
    """The action to create a dictionary.

    What the new dictionary is created from, and the button. The legend names
    the field, which belongs to the form which carries the record of
    Tailorphon. What requires more dictionaries than SPPAS provides is
    disabled. It is hidden until the user asks for it with the menu.

    """

    def __init__(self, parent: str, languages: list, shown: bool):
        """Create the action to create a dictionary.

        :param parent: (str) Identifier of the node the panel is appended to
        :param languages: (list of str) The languages SPPAS provides a dictionary for
        :param shown: (bool) The user asked for it with the menu

        """
        super(swappCreateDictionaryPanel, self).__init__(parent, ID_CREATE_PANEL, "fieldset",
                                                         attributes={"id": ID_CREATE_PANEL})
        if shown is False:
            self.add_attribute("hidden", None)
        self.append_child(HTMLNode(self.identifier, None, "legend", value=MSG_CREATE_DICTIONARY,
                                   attributes={"id": ID_CREATE_LEGEND}))

        _choice = TagNode(self.identifier, ID_CREATE_CHOICE, "select",
                          attributes={"id": ID_CREATE_CHOICE, "name": ID_CREATE_CHOICE, "form": ID_FORM,
                                      "aria-labelledby": ID_CREATE_LEGEND})
        self.append_child(_choice)
        for _text, _required in NEW_DICTIONARIES:
            _option = HTMLNode(_choice.identifier, None, "option", value=_text)
            if len(languages) < _required:
                _option.add_attribute("disabled", None)
            _choice.append_child(_option)

        self.append_child(HTMLNode(self.identifier, None, "button", value=MSG_CREATE,
                                   attributes={"type": "submit", "form": ID_FORM}))

# ---------------------------------------------------------------------------


class swappCriteriaSection(TagNode):
    """The section of the criteria, hidden until the user asks for it.

    The criteria, one line each; the action to add a criterion; and the two
    buttons that apply them, "Apply all" and "Apply any", which give
    logic_bool.

    """

    def __init__(self, parent: str):
        """Create the section of the criteria, hidden, with nothing in it.

        :param parent: (str) Identifier of the node the section is appended to

        """
        super(swappCriteriaSection, self).__init__(parent, ID_CRITERIA, "section",
                                                   attributes={"id": ID_CRITERIA, "hidden": None})

# ---------------------------------------------------------------------------


class swappCriterionLine(TagNode):
    """One criterion.

    What it bears on, named as the column of a table, a column that is not
    relevant being disabled; the function, in words, "is exactly" by
    default; its negation, by a switch; and the value.

    """

    def __init__(self, parent: str):
        """Create the line of one criterion.

        :param parent: (str) Identifier of the node the line is appended to
        :raises: NotImplementedError

        """
        raise NotImplementedError

# ---------------------------------------------------------------------------


class swappActionBar(TagNode):
    """The actions on the dictionary, just above its table.

    One button for each functional domain, then the actions of each domain,
    which are hidden until the user clicks the button of the domain. This
    button is a disclosure button: it names the actions it shows, and says
    whether they are shown. The actions of the domain of the one the user
    asked for stay shown. An action that is not relevant is disabled.

    The button of an action which is given something asks for its form, and
    the one of an action which is given nothing sends the task itself. Both
    are sent with event_name: the page stays the same.

    """

    def __init__(self, parent: str, relevant: list, domain: str, shown: bool):
        """Create the actions on the dictionary.

        :param parent: (str) Identifier of the node the actions are appended to
        :param relevant: (list of str) The tasks of the actions which are relevant
        :param domain: (str) The domain of the action the user asked for, one of DOMAINS, empty if none
        :param shown: (bool) A dictionary is open

        """
        super(swappActionBar, self).__init__(parent, ID_ACTION_BAR, "section",
                                             attributes={"id": ID_ACTION_BAR, "aria-label": MSG_ACTION_BAR})
        if shown is False:
            self.add_attribute("hidden", None)

        _domains = TagNode(self.identifier, None, "div", attributes={"class": "wrap-panel"})
        self.append_child(_domains)
        for _domain in DOMAINS:
            _expanded = "false"
            if _domain == domain:
                _expanded = "true"
            _domains.append_child(HTMLNode(_domains.identifier, None, "button", value=MSG_DOMAINS[_domain],
                                           attributes={"type": "button", "aria-expanded": _expanded,
                                                       "aria-controls": ID_ACTION_BAR + "_" + _domain}))
        for _domain in DOMAINS:
            self.__append_actions(_domain, relevant, _domain == domain)

    # -----------------------------------------------------------------------

    def __append_actions(self, domain: str, relevant: list, shown: bool) -> None:
        """Append the actions of a domain.

        :param domain: (str) The domain, one of DOMAINS
        :param relevant: (list of str) The tasks of the actions which are relevant
        :param shown: (bool) The user asked for one of them

        """
        _identifier = ID_ACTION_BAR + "_" + domain
        _section = TagNode(self.identifier, _identifier, "section",
                           attributes={"id": _identifier, "aria-label": MSG_DOMAINS[domain]})
        if shown is False:
            _section.add_attribute("hidden", None)
        self.append_child(_section)

        _actions = TagNode(_section.identifier, None, "div", attributes={"class": "wrap-panel"})
        _section.append_child(_actions)
        for _task in DOMAINS[domain]:
            _asked = _task
            if _task in TASKS_WITH_FORM:
                _asked = TASKS_WITH_FORM[_task]
            _button = HTMLNode(_actions.identifier, None, "button", value=MSG_ACTIONS[_task],
                               attributes={"type": "submit", "form": ID_FORM, "name": "event_name",
                                           "value": _asked})
            if (_task in relevant) is False:
                _button.add_attribute("disabled", None)
            _actions.append_child(_button)

# ---------------------------------------------------------------------------


class swappActionForm(TagNode):
    """The form of the action asked for in the menu or above the table.

    It is shown when the action is given something: a token, its
    pronunciations, the rank of a removed token, the language whose rules
    syllabify, n and the unit, or the thresholds; then its button, which sends
    the task with event_name, since the action leaves the page the same. Its
    fields belong to the form which carries the record of Tailorphon. The
    button to restore a token is disabled when none was removed.

    A part of the form with the attribute data-asks has the form asked for
    again: the button to write one more pronunciation, and the token whose
    pronunciations the user chooses among.

    """

    def __init__(self, parent: str, task: str, proposed: dict):
        """Create the form of the action asked for.

        :param parent: (str) Identifier of the node the form is appended to
        :param task: (str) The task of the action
        :param proposed: (dict) What the action proposes: for a distribution, "units" and "relevant_units"
            (list of str); to syllabify, "languages" (list of str) and "language", the one which is chosen (str);
            for the suspicious pronunciations, "thresholds" (dict); to change the dictionary,
            "token", "pronunciation" and "new" (str), "pronunciations", "variants" and "phonemes" (list of str),
            and "removed" (list of tuple), the ones the action needs
        :raises: NotImplementedError: The action has no form yet

        """
        if (task in TASKS_WITH_FORM) is False:
            raise NotImplementedError

        super(swappActionForm, self).__init__(parent, ID_ACTION_FORM, "fieldset",
                                              attributes={"id": ID_ACTION_FORM})
        self.append_child(HTMLNode(self.identifier, None, "legend", value=MSG_ACTIONS[task]))

        _text = MSG_LOOK_UP
        if task == TASK_SYLLABIFY:
            _text = MSG_SYLLABIFY
            self.__append_languages(proposed["languages"], proposed["language"])
        elif task == TASK_DISTRIBUTION:
            _text = MSG_COMPUTE
            self.__append_input(FIELD_N, MSG_N, "number", str(DEFAULT_N))
            self.__append_units(proposed["units"], proposed["relevant_units"])
        elif task == TASK_SUSPICIOUS:
            _text = MSG_FIND
            for _threshold in FIELD_THRESHOLDS:
                self.__append_input(FIELD_THRESHOLDS[_threshold], MSG_THRESHOLDS[_threshold], "number",
                                    str(proposed["thresholds"][_threshold]))
        elif task in MSG_CHANGES:
            _text = MSG_CHANGES[task]
            self.__append_change(task, proposed)
        else:
            self.__append_input(FIELD_TOKEN, MSG_TOKEN, "text", "")

        _button = HTMLNode(self.identifier, None, "button", value=_text,
                           attributes={"id": ID_SUBMIT, "type": "submit", "form": ID_FORM,
                                       "name": "event_name", "value": task})
        if task == TASK_RESTORE and len(proposed["removed"]) == 0:
            _button.add_attribute("disabled", None)
        self.append_child(_button)

    # -----------------------------------------------------------------------

    def __append_change(self, task: str, proposed: dict) -> None:
        """Append what an action which changes the dictionary is given.

        :param task: (str) The task of the action
        :param proposed: (dict) What the action proposes

        """
        if task == TASK_RESTORE:
            self.__append_removed(proposed["removed"])
            return

        self.__append_input(FIELD_TOKEN, MSG_TOKEN, "text", proposed["token"])
        if task in (TASK_CHANGE_PRONUNCIATION, TASK_REMOVE_PRONUNCIATION):
            self.get_child(FIELD_TOKEN).add_attribute("data-asks", TASKS_WITH_NEXT_FORM[task])
            self.__append_variants(proposed["variants"], proposed["pronunciation"])

        if task == TASK_ADD_TOKEN:
            self.__append_pronunciations(proposed["pronunciations"], proposed["phonemes"])
        elif task == TASK_ADD_PRONUNCIATION:
            self.append_child(swappPronunciationField(self.identifier, FIELD_PRONUNCIATION, MSG_PRONUNCIATION,
                                                      proposed["pronunciation"], proposed["phonemes"]))
        elif task == TASK_CHANGE_PRONUNCIATION:
            self.append_child(swappPronunciationField(self.identifier, FIELD_NEW_PRONUNCIATION,
                                                      MSG_NEW_PRONUNCIATION, proposed["new"], proposed["phonemes"]))

    # -----------------------------------------------------------------------

    def __append_pronunciations(self, pronunciations: list, phonemes: list) -> None:
        """Append the pronunciations of a new token, and the button to write one more.

        :param pronunciations: (list of str) What each field holds at first
        :param phonemes: (list of str) The phonemes of the dictionary

        """
        for _i, _pronunciation in enumerate(pronunciations, 1):
            _label = MSG_PRONUNCIATION
            if _i > 1:
                _label = MSG_NUMBERED_PRONUNCIATION.format(_i)
            self.append_child(swappPronunciationField(self.identifier, FIELD_PRONUNCIATIONS.format(_i), _label,
                                                      _pronunciation, phonemes))
        self.append_child(HTMLNode(self.identifier, ID_ONE_MORE, "button", value=MSG_ONE_MORE,
                                   attributes={"id": ID_ONE_MORE, "type": "button",
                                               "data-asks": TASKS_WITH_NEXT_FORM[TASK_ADD_TOKEN]}))

    # -----------------------------------------------------------------------

    def __append_variants(self, variants: list, chosen: str) -> None:
        """Append the choice of one of the pronunciations of a token.

        :param variants: (list of str) The pronunciations, none while the token is not known
        :param chosen: (str) The one the user chose, empty if none

        """
        self.append_child(HTMLNode(self.identifier, None, "label", value=MSG_PRONUNCIATION,
                                   attributes={"for": FIELD_PRONUNCIATION}))
        _choice = TagNode(self.identifier, FIELD_PRONUNCIATION, "select",
                          attributes={"id": FIELD_PRONUNCIATION, "name": FIELD_PRONUNCIATION, "form": ID_FORM})
        self.append_child(_choice)
        for _variant in variants:
            _option = HTMLNode(_choice.identifier, None, "option", value=html.escape(_variant),
                               attributes={"value": html.escape(_variant, quote=True)})
            if _variant == chosen:
                _option.add_attribute("selected", None)
            _choice.append_child(_option)

    # -----------------------------------------------------------------------

    def __append_removed(self, removed: list) -> None:
        """Append the removed tokens of the history, and the choice of the one to restore.

        The same token can be there twice: each one is named with its rank.

        :param removed: (list of tuple) A token, and the list of its pronunciations before the removal, in their rank

        """
        _rows = list()
        for _rank, (_token, _pronunciations) in enumerate(removed, 1):
            for _pronunciation in _pronunciations:
                _rows.append((_token, _pronunciation, str(_rank)))
        _div = TagNode(self.identifier, None, "div", attributes={"class": "scrolled-panel"})
        self.append_child(_div)
        _div.append_child(swappResultTable(_div.identifier, MSG_REMOVED_TOKENS,
                                           (MSG_TOKEN, MSG_PRONUNCIATION, MSG_RANK), _rows))

        self.append_child(HTMLNode(self.identifier, None, "label", value=MSG_TOKEN, attributes={"for": FIELD_RANK}))
        _choice = TagNode(self.identifier, FIELD_RANK, "select",
                          attributes={"id": FIELD_RANK, "name": FIELD_RANK, "form": ID_FORM})
        self.append_child(_choice)
        for _rank, (_token, _pronunciations) in enumerate(removed, 1):
            _choice.append_child(HTMLNode(_choice.identifier, None, "option",
                                          value=html.escape(MSG_REMOVED_TOKEN.format(_token, _rank)),
                                          attributes={"value": str(_rank)}))

    # -----------------------------------------------------------------------

    def __append_input(self, name: str, label: str, input_type: str, value: str) -> None:
        """Append a field the user writes in, with its label.

        :param name: (str) The name of the field, which is also its identifier
        :param label: (str) What the field is
        :param input_type: (str) "text" or "number"
        :param value: (str) What the field holds at first

        """
        self.append_child(HTMLNode(self.identifier, None, "label", value=label, attributes={"for": name}))
        _input = EmptyNode(self.identifier, name, "input",
                           attributes={"id": name, "type": input_type, "name": name, "form": ID_FORM,
                                       "value": html.escape(value, quote=True)})
        if input_type == "number":
            _input.add_attribute("step", "any")
        self.append_child(_input)

    # -----------------------------------------------------------------------

    def __append_languages(self, languages: list, chosen: str) -> None:
        """Append the choice of the language whose rules syllabify the dictionary.

        :param languages: (list of str) The languages SPPAS syllabifies, in the order they are proposed
        :param chosen: (str) The one which is chosen

        """
        self.append_child(HTMLNode(self.identifier, None, "label", value=MSG_RULES_LANGUAGE,
                                   attributes={"for": FIELD_RULES_LANGUAGE}))
        _choice = TagNode(self.identifier, FIELD_RULES_LANGUAGE, "select",
                          attributes={"id": FIELD_RULES_LANGUAGE, "name": FIELD_RULES_LANGUAGE, "form": ID_FORM})
        self.append_child(_choice)
        for _code in languages:
            _option = HTMLNode(_choice.identifier, None, "option", value=_code, attributes={"value": _code})
            if _code == chosen:
                _option.add_attribute("selected", None)
            _choice.append_child(_option)

    # -----------------------------------------------------------------------

    def __append_units(self, units: list, relevant: list) -> None:
        """Append the choice of the unit of a distribution.

        :param units: (list of str) The units
        :param relevant: (list of str) The ones which are relevant, the others being disabled

        """
        self.append_child(HTMLNode(self.identifier, None, "label", value=MSG_UNIT, attributes={"for": FIELD_UNIT}))
        _choice = TagNode(self.identifier, FIELD_UNIT, "select",
                          attributes={"id": FIELD_UNIT, "name": FIELD_UNIT, "form": ID_FORM})
        self.append_child(_choice)
        for _unit in units:
            _option = HTMLNode(_choice.identifier, None, "option", value=MSG_UNITS[_unit],
                               attributes={"value": _unit})
            if (_unit in relevant) is False:
                _option.add_attribute("disabled", None)
            _choice.append_child(_option)

# ---------------------------------------------------------------------------


class swappPronunciationField(TagNode):
    """A field where the user writes a pronunciation, and the KeyPiano under it.

    The KeyPiano of Whakerexa has one key per phoneme of the dictionary,
    written in X-SAMPA; a key appends its phoneme, with '-' between two
    phonemes. There is none when the dictionary has no phoneme yet.

    """

    def __init__(self, parent: str, name: str, label: str, pronunciation: str, phonemes: list):
        """Create the field of a pronunciation.

        :param parent: (str) Identifier of the node the field is appended to
        :param name: (str) The name of the field, which is also its identifier
        :param label: (str) What the field is
        :param pronunciation: (str) The pronunciation the field holds at first, empty if none
        :param phonemes: (list of str) The phonemes of the dictionary, one per key

        """
        super(swappPronunciationField, self).__init__(parent, None, "div")
        self.append_child(HTMLNode(self.identifier, None, "label", value=label, attributes={"for": name}))
        self.append_child(EmptyNode(self.identifier, name, "input",
                                    attributes={"id": name, "type": "text", "name": name, "form": ID_FORM,
                                                "value": html.escape(pronunciation, quote=True)}))
        if len(phonemes) > 0:
            self.__append_piano(name, phonemes)

    # -----------------------------------------------------------------------

    def __append_piano(self, name: str, phonemes: list) -> None:
        """Append the KeyPiano of the field.

        :param name: (str) The identifier of the field
        :param phonemes: (list of str) The phonemes, one per key

        """
        _piano = TagNode(self.identifier, None, "div",
                         attributes={"class": "wexa-key-piano", "id": ID_PIANO.format(name), "data-target": name,
                                     "data-key-sep": separators.phonemes,
                                     "data-backspace-label": MSG_DELETE_PHONEME,
                                     "data-clear-label": MSG_CLEAR_PRONUNCIATION})
        self.append_child(_piano)
        _keys = TagNode(_piano.identifier, None, "div",
                        attributes={"class": "wexa-key-piano-group", "data-mode": "free",
                                    "role": "group", "aria-label": MSG_PHONEMES})
        _piano.append_child(_keys)
        for _phoneme in phonemes:
            _keys.append_child(HTMLNode(_keys.identifier, None, "button", value=html.escape(_phoneme),
                                        attributes={"type": "button", "class": "wexa-key-piano-key",
                                                    "value": html.escape(_phoneme, quote=True)}))

# ---------------------------------------------------------------------------


class swappResultTable(TagNode):
    """The dictionary, or what the last action found in it.

    A table, with the rows and the columns the action gives; the dictionary
    has one row per pronunciation. The first cell of a row is its header.

    """

    def __init__(self, parent: str, caption: str, columns: tuple, rows: list):
        """Create the table.

        :param parent: (str) Identifier of the node the table is appended to
        :param caption: (str) What the table shows
        :param columns: (tuple of str) The names of the columns
        :param rows: (list of tuple) One value per column each

        """
        super(swappResultTable, self).__init__(parent, None, "table")
        self.append_child(HTMLNode(self.identifier, None, "caption", value=caption))

        _head = TagNode(self.identifier, None, "thead")
        self.append_child(_head)
        _names = TagNode(_head.identifier, None, "tr")
        _head.append_child(_names)
        for _column in columns:
            _names.append_child(HTMLNode(_names.identifier, None, "th", value=_column, attributes={"scope": "col"}))

        self.append_child(HTMLNode(self.identifier, None, "tbody", value=swappResultTable.write_rows(rows)))

    # -----------------------------------------------------------------------

    @staticmethod
    def write_rows(rows: list) -> str:
        """Return the rows of a table, in HTML.

        A dictionary has hundreds of thousands of rows: they are written in
        the body of the table, and not as one node per cell.

        :param rows: (list of tuple) One value per column each
        :return: (str) One row per line, empty if there is none

        """
        _written = list()
        for _row in rows:
            _cells = '<th scope="row">' + html.escape(_row[0]) + "</th>"
            for _value in _row[1:]:
                _cells += "<td>" + html.escape(_value) + "</td>"
            _written.append("<tr>" + _cells + "</tr>")

        return "\n".join(_written)

# ---------------------------------------------------------------------------


class swappResultDialog(TagNode):
    """What an action found, when it is not a dictionary.

    A modal dialog of Whakerexa, named by the summary of what the user asked
    for: the action, and what it was given. It holds the table of the result,
    or says that nothing was found, or how many minimal pairs were found when
    there are too many of them to be shown. It then has the path and the name
    of the file to save the result in, and the button which saves it, with
    what found it. Whakerexa gives it its button to close it.

    """

    def __init__(self, parent: str, task: str, given: dict, columns: tuple, rows: list, found: int, accepted: bool,
                 local: bool):
        """Create the dialog of a result.

        :param parent: (str) Identifier of the node the dialog is appended to
        :param task: (str) The task which found the result
        :param given: (dict) What the task was given: "token", "n" and "unit", or the thresholds
        :param columns: (tuple of str) The names of the columns
        :param rows: (list of tuple) One value per column each, empty when they are not shown
        :param found: (int) How many rows were found
        :param accepted: (bool) False when the file which would have them all is too large to be saved
        :param local: (bool) True if the user gives the path of the file, and not only its name

        """
        super(swappResultDialog, self).__init__(parent, ID_RESULT_DIALOG, "dialog",
                                                attributes={"id": ID_RESULT_DIALOG, "class": "hidden-alert",
                                                            "aria-labelledby": ID_RESULT_DIALOG + "_h"})
        _summary = swappResultDialog.get_summary(task, given)
        self.append_child(HTMLNode(self.identifier, None, "h2", value=html.escape(_summary),
                                   attributes={"id": ID_RESULT_DIALOG + "_h"}))

        if len(rows) > 0:
            _div = TagNode(self.identifier, None, "div", attributes={"class": "scrolled-panel"})
            self.append_child(_div)
            _div.append_child(swappResultTable(_div.identifier, MSG_RESULTS[task], columns, rows))
        else:
            _text = MSG_NOTHING_FOUND
            if found > 0:
                _text = MSG_TOO_MANY.format(found)
            elif task == TASK_LOOK_UP:
                _text = MSG_NO_TOKEN.format(given["token"])
            self.append_child(HTMLNode(self.identifier, None, "p", value=html.escape(_text)))

        self.__append_given(task, given)
        self.__append_file(accepted, local)

    # -----------------------------------------------------------------------

    def __append_given(self, task: str, given: dict) -> None:
        """Append what is sent to save the result: the task which found it, and what it was given.

        :param task: (str) The task
        :param given: (dict) What the task was given

        """
        _transmitted = {FIELD_RESULT_TASK: task}
        for _key, _name in (("token", FIELD_RESULT_TOKEN), ("n", FIELD_RESULT_N), ("unit", FIELD_RESULT_UNIT)):
            if _key in given:
                _transmitted[_name] = str(given[_key])
        for _threshold in FIELD_RESULT_THRESHOLDS:
            if _threshold in given:
                _transmitted[FIELD_RESULT_THRESHOLDS[_threshold]] = str(given[_threshold])

        for _name in _transmitted:
            self.append_child(EmptyNode(self.identifier, None, "input",
                                        attributes={"type": "hidden", "name": _name, "form": ID_FORM,
                                                    "value": html.escape(_transmitted[_name], quote=True)}))

    # -----------------------------------------------------------------------

    def __append_file(self, accepted: bool, local: bool) -> None:
        """Append the path and the name of the file to save the result in, and the button which saves it.

        :param accepted: (bool) False when the file would be too large: the button is disabled, and it is said
        :param local: (bool) True if the user gives the path of the file

        """
        _fieldset = TagNode(self.identifier, None, "fieldset")
        self.append_child(_fieldset)
        _fieldset.append_child(HTMLNode(_fieldset.identifier, None, "legend", value=MSG_SAVE_RESULT))
        if accepted is False:
            _fieldset.append_child(HTMLNode(_fieldset.identifier, None, "p", value=html.escape(MSG_TOO_LARGE)))

        _fields = {FIELD_NAME: MSG_NAME}
        if local is True:
            _fields = {FIELD_PATH: MSG_PATH, FIELD_NAME: MSG_NAME}
        for _name in _fields:
            _fieldset.append_child(HTMLNode(_fieldset.identifier, None, "label", value=_fields[_name],
                                            attributes={"for": _name}))
            _fieldset.append_child(EmptyNode(_fieldset.identifier, None, "input",
                                             attributes={"id": _name, "type": "text", "name": _name,
                                                         "form": ID_FORM, "value": ""}))

        _attributes = {"type": "submit", "form": ID_FORM, "name": "event_name", "value": TASK_SAVE_RESULT}
        if accepted is False:
            _attributes["disabled"] = None
        _fieldset.append_child(HTMLNode(_fieldset.identifier, None, "button", value=MSG_SAVE,
                                        attributes=_attributes))

    # -----------------------------------------------------------------------

    @staticmethod
    def get_summary(task: str, given: dict) -> str:
        """Return the summary of what the user asked for.

        :param task: (str) The task
        :param given: (dict) What the task was given
        :return: (str) The action, and what it was given, if anything

        """
        _written = list()
        if "token" in given:
            _written.append(given["token"])
        if "n" in given:
            _written.append(MSG_N + " = " + str(given["n"]))
        if "unit" in given:
            _written.append(MSG_UNITS[given["unit"]])
        for _threshold in FIELD_THRESHOLDS:
            if _threshold in given:
                _written.append(MSG_THRESHOLDS[_threshold] + " " + str(given[_threshold]))

        if len(_written) == 0:
            return MSG_ACTIONS[task]
        return MSG_GIVEN.format(MSG_ACTIONS[task], ", ".join(_written))

# ---------------------------------------------------------------------------


class swappColumnChooser(TagNode):
    """The visible columns of the table of the pronunciations in the representations.

    One box per column the phonemes provide, and the button that applies
    them. The table of the pronunciations written in the representations and
    by the phonetic features is then a SortaTable of Whakerexa.

    """

    def __init__(self, parent: str):
        """Create the choice of the visible columns.

        :param parent: (str) Identifier of the node the choice is appended to
        :raises: NotImplementedError

        """
        raise NotImplementedError

# ---------------------------------------------------------------------------


class swappDictionaryFooter(HTMLNode):
    """The footer of the page.

    The name of the file of the dictionary, once it has one, and whether
    what the user sees is saved.

    """

    def __init__(self, parent: str):
        """Create the footer of the dictionary, with nothing in it.

        :param parent: (str) Identifier of the node the footer is appended to

        """
        super(swappDictionaryFooter, self).__init__(parent, None, "p", attributes={"id": ID_FOOTER})

    # -----------------------------------------------------------------------

    def set_state(self, filename: str, saved: bool) -> None:
        """Set the name of the file, and whether what the user sees is saved.

        The footer is empty while no dictionary is open: there is no name then.

        :param filename: (str) The name of the file of the dictionary, empty if none is open
        :param saved: (bool) True if what the user sees is saved

        """
        _message = ""
        if len(filename) > 0:
            _message = MSG_NOT_SAVED
            if saved is True:
                _message = MSG_SAVED
            _message = _message.format(html.escape(filename))
        self.set_value(_message)
