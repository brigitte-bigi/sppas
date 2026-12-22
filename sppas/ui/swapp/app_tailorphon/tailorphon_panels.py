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

from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from ..nodes import swappProgressBar
from ..swapp_base.swapp_process import PROCESS_FIELD

from .tailorphon_record import FIELD_OPEN_LANGUAGE
from .tailorphon_record import TASK_IMPORT
from .tailorphon_record import TASK_OPEN
from .tailorphon_record import TASK_CREATE
from .tailorphon_record import TASK_EXPORT
from .tailorphon_record import TASK_TAILOR

# ---------------------------------------------------------------------------

# The section of the files, where the container of the provision of files is placed.
ID_FILES = "tailorphon_files_panel"

# The form which carries the record of Tailorphon: every field of the page belongs to it.
ID_FORM = "tailorphon_form"

# The section of the criteria.
ID_CRITERIA = "tailorphon_criteria"

# The actions to open a dictionary and to create one, which their button of the menu shows.
ID_OPEN_PANEL = "tailorphon_open_panel"
ID_CREATE_PANEL = "tailorphon_create_panel"

# The field of the action to open a dictionary, by the name the page sends
# it under, which is also the identifier of the field.
ID_OPEN_LANGUAGE = FIELD_OPEN_LANGUAGE

# The field of the action to create a dictionary, by the name the page sends
# it under, which is also the identifier of the field.
ID_CREATE_CHOICE = "tailorphon_create_choice"

MSG_MENU = _("Menu of Tailorphon")
MSG_OPEN_DICTIONARY = _("Open a dictionary")
MSG_CREATE_DICTIONARY = _("Create a dictionary")
MSG_LANGUAGE = _("Language")
MSG_IMPORT = _("Import")
MSG_OPEN = _("Open")
MSG_CREATE = _("Create")
MSG_EXPORT = _("Export")
MSG_NEW_DICTIONARY = _("A new dictionary")
MSG_PRONUNCIATIONS = _("The tokens and their pronunciations")
MSG_TOKEN = _("Token")
MSG_PRONUNCIATION = _("Pronunciation")
MSG_SAVED = _("{:s} — what you see is saved")
MSG_NOT_SAVED = _("{:s} — what you see is not saved")

# What a new dictionary is created from, in the order of the choice.
MSG_NEW_DICTIONARIES = (
    _("empty"),
    _("with the fillers only"),
    _("from the dictionary of a language"),
    _("by merging two languages"),
    _("by merging several dictionaries"),
    _("by importing a dictionary in IPA"),
    _("from a phonetized corpus")
)

# ---------------------------------------------------------------------------


class swappTailorphonMenu(TagNode):
    """The menu of Tailorphon, which is not the nav of swapp.

    Four actions: the one to import a dictionary, which stands anywhere on
    the disk, and which the user chooses in the file chooser of the machine;
    the one to open a dictionary of SPPAS, which shows the form to
    know its language; the one to create a dictionary, which shows the form
    to know what it is created from; and the one to export it, which shows
    the box to know how to export it. An action that is not relevant is
    disabled. The menu is the form which carries the record of Tailorphon,
    named for a screen reader, and the row of the buttons, a wrap-panel of
    Whakerexa. Each button says what it does and holds the icon of Whakerexa
    it asks for by its name.

    A button which shows a part of the page is a disclosure button: it names
    that part, and says whether it is shown. A second click hides it.

    """

    def __init__(self, parent: str, relevant: list, asked: str):
        """Create the menu.

        :param parent: (str) Identifier of the node the menu is appended to
        :param relevant: (list of str) The tasks of the actions which are relevant
        :param asked: (str) The task the user asked for, empty if none

        """
        super(swappTailorphonMenu, self).__init__(parent, ID_FORM, "form",
                                                  attributes={"id": ID_FORM, "method": "post",
                                                              "class": "wrap-panel", "aria-label": MSG_MENU})

        self.append_child(swappTailorphonMenu.__action(self.identifier, TASK_IMPORT, "import", MSG_IMPORT,
                                                       "", relevant, asked))
        self.append_child(swappTailorphonMenu.__action(self.identifier, TASK_OPEN, "open", MSG_OPEN,
                                                       ID_OPEN_PANEL, relevant, asked))
        self.append_child(swappTailorphonMenu.__action(self.identifier, TASK_CREATE, "add", MSG_CREATE,
                                                       ID_CREATE_PANEL, relevant, asked))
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
        :param controls: (str) Identifier of the part of the page the button shows, empty if none
        :param relevant: (list of str) The tasks of the actions which are relevant
        :param asked: (str) The task the user asked for, empty if none
        :return: (HTMLNode)

        """
        _attributes = {"class": "action-button", "type": "submit", "name": "event_bake", "value": task,
                       "data-icon": icon}
        if len(controls) > 0:
            _attributes["aria-controls"] = controls
            _attributes["aria-expanded"] = "false"
            if task == asked:
                # The part is shown: the button sends no task, which hides it.
                _attributes["value"] = ""
                _attributes["aria-expanded"] = "true"
        if (task in relevant) is False:
            _attributes["disabled"] = None
        return HTMLNode(parent, None, "button", value=text, attributes=_attributes)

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
                                   attributes={"type": "submit", "form": ID_FORM, "name": "event_bake",
                                               "value": TASK_TAILOR}))

# ---------------------------------------------------------------------------


class swappCreateDictionaryPanel(TagNode):
    """The action to create a dictionary.

    What the new dictionary is created from, and the button. Its field
    belongs to the form which carries the record of Tailorphon. It is hidden
    until the user asks for it with the menu.

    """

    def __init__(self, parent: str, shown: bool):
        """Create the action to create a dictionary.

        :param parent: (str) Identifier of the node the panel is appended to
        :param shown: (bool) The user asked for it with the menu

        """
        super(swappCreateDictionaryPanel, self).__init__(parent, ID_CREATE_PANEL, "fieldset",
                                                         attributes={"id": ID_CREATE_PANEL})
        if shown is False:
            self.add_attribute("hidden", None)
        self.append_child(HTMLNode(self.identifier, None, "legend", value=MSG_CREATE_DICTIONARY))

        self.append_child(HTMLNode(self.identifier, None, "label", value=MSG_NEW_DICTIONARY,
                                   attributes={"for": ID_CREATE_CHOICE}))
        _choice = TagNode(self.identifier, ID_CREATE_CHOICE, "select",
                          attributes={"id": ID_CREATE_CHOICE, "name": ID_CREATE_CHOICE, "form": ID_FORM})
        self.append_child(_choice)
        for _text in MSG_NEW_DICTIONARIES:
            _choice.append_child(HTMLNode(_choice.identifier, None, "option", value=_text))

        self.append_child(HTMLNode(self.identifier, None, "button", value=MSG_CREATE,
                                   attributes={"type": "submit", "form": ID_FORM}))

# ---------------------------------------------------------------------------


class swappLoadingPanel(TagNode):
    """The progress of the loading.

    The progress bar, named for a screen reader by what it measures, the
    loading of the file it names; the name of the process, which the page
    follows.

    """

    def __init__(self, parent: str, loading: str, process: str):
        """Create the progress of the loading.

        :param parent: (str) Identifier of the node the panel is appended to
        :param loading: (str) What is loading
        :param process: (str) The name of the process, which the page follows

        """
        super(swappLoadingPanel, self).__init__(parent, None, "div")

        _said = html.escape(loading, quote=True)
        _progress = swappProgressBar(self.identifier)
        _progress.set_header(_said)
        _bar = _progress.get_node()
        _bar.get_child("percent_progress").add_attribute("aria-label", _said)
        self.append_child(_bar)

        self.append_child(EmptyNode(self.identifier, None, "input",
                                    attributes={"type": "hidden", "form": ID_FORM, "name": PROCESS_FIELD,
                                                "value": html.escape(process, quote=True)}))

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


class swappActionForm(TagNode):
    """The form of the action asked for in the menu.

    It is shown when the action is given something: a token, a
    pronunciation, the thresholds, n and the unit, the pronunciations or the
    faked spellings the user chooses, the options of the saving; then its
    button.

    """

    def __init__(self, parent: str):
        """Create the form of the action asked for.

        :param parent: (str) Identifier of the node the form is appended to
        :raises: NotImplementedError

        """
        raise NotImplementedError

# ---------------------------------------------------------------------------


class swappPronunciationField(TagNode):
    """A field where the user writes a pronunciation, and the KeyPiano under it.

    The KeyPiano of Whakerexa has one key per phoneme of the language,
    written in X-SAMPA; a key appends its phoneme, with '-' between two
    phonemes.

    """

    def __init__(self, parent: str):
        """Create the field of a pronunciation.

        :param parent: (str) Identifier of the node the field is appended to
        :raises: NotImplementedError

        """
        raise NotImplementedError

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

        # A dictionary has hundreds of thousands of rows: they are written in
        # the body of the table, and not as one node per cell.
        _written = list()
        for _row in rows:
            _cells = '<th scope="row">' + html.escape(_row[0]) + "</th>"
            for _value in _row[1:]:
                _cells += "<td>" + html.escape(_value) + "</td>"
            _written.append("<tr>" + _cells + "</tr>")
        self.append_child(HTMLNode(self.identifier, None, "tbody", value="\n".join(_written)))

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
        super(swappDictionaryFooter, self).__init__(parent, None, "p")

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
