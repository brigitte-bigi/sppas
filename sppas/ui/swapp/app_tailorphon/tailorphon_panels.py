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

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from .tailorphon_record import TASK_OPEN
from .tailorphon_record import TASK_EXPORT

# ---------------------------------------------------------------------------

# The section of the files, where the container of the provision of files is placed.
ID_FILES = "tailorphon_files_panel"

# The form which carries the record of Tailorphon: every field of the page belongs to it.
ID_FORM = "tailorphon_form"

# The section of the criteria.
ID_CRITERIA = "tailorphon_criteria"

# The fields of the action to open a dictionary, by the name the page sends
# them under, which is also the identifier of the field.
ID_OPEN_CHOICE = "tailorphon_open_choice"
ID_OPEN_LANGUAGE = "tailorphon_open_language"

MSG_MENU = _("Menu of Tailorphon")
MSG_OPEN_DICTIONARY = _("Open a dictionary")
MSG_WHAT_TO_OPEN = _("What to open")
MSG_LANGUAGE = _("Language")
MSG_OPEN = _("Open")
MSG_EXPORT = _("Export")
MSG_DICTIONARY_OF_LANGUAGE = _("The dictionary of a language")
MSG_NEW_DICTIONARY = _("A new dictionary")

# What a new dictionary is created from, in the order of the choice.
MSG_NEW_DICTIONARIES = (
    _("empty"),
    _("with the fillers only"),
    _("from the dictionary of a language"),
    _("by merging two languages"),
    _("by merging several dictionaries"),
    _("by importing a dictionary in IPA"),
    _("from a phonetized corpus"),
    _("with the words of a lexicon and their pronunciations from a dictionary"),
    _("with the tokens of a dictionary that have at least one pronunciation meeting criteria")
)

# The actions of the menu, one group per functional domain: each action
# with its task, and what the menu says of it.
MENU = (
    (_("Consultation"), (
        ("look_up", _("Look up a token")),
        ("extract", _("Extract the tokens that meet criteria")),
        ("export_tokens", _("Export the extracted tokens")),
        ("syllabify", _("Syllabify the dictionary")),
        ("rewrite", _("See the pronunciations in a representation or by a phonetic feature")),
        ("export_table", _("Export the table to CSV")),
        ("distribution", _("Compute a distribution")),
        ("export_distribution", _("Export the distribution to CSV")),
        ("homophones", _("Find the homophones")),
        ("minimal_pairs", _("Find the minimal pairs")),
        ("orthographic_neighbors", _("Look up the orthographic neighbors of a token")),
        ("pronunciation_neighbors", _("Look up the pronunciation neighbors of a token"))
    )),
    (_("Modification"), (
        ("add_token", _("Add a token")),
        ("remove_token", _("Remove a token")),
        ("remove_tokens", _("Remove the tokens that meet criteria")),
        ("add_pronunciation", _("Add a pronunciation to a token")),
        ("change_pronunciation", _("Change a pronunciation of a token")),
        ("remove_pronunciation", _("Remove a pronunciation of a token")),
        ("remove_pronunciations", _("Remove the pronunciations that meet criteria")),
        ("restore", _("Restore a token"))
    )),
    (_("Verification"), (
        ("suspicious", _("Find the suspicious pronunciations")),
        ("words_without_pronunciation", _("Find the words of the lexicon that have no pronunciation"))
    )),
    (_("Suggestion"), (
        ("suggest", _("Obtain suggested pronunciations for a token")),
        ("add_token_with_kept_pronunciations", _("Add the token with the pronunciations kept"))
    )),
    (_("Phonological rules"), (
        ("write_rule", _("Write a phonological rule")),
        ("apply_rules", _("Add the pronunciations the rules produce"))
    )),
    (_("Corpus"), (
        ("missing_tokens", _("Find the tokens of the corpus that are not in the dictionary")),
        ("add_faked_spellings", _("Add the faked spellings that occur often")),
        ("chosen_variants", _("Find the variants the alignment chose"))
    )),
    (_("Saving and exporting"), (
        ("save", _("Save the dictionary")),
        ("to_ipa", _("Convert the dictionary to IPA")),
        ("lexicon", _("Create the lexicon"))
    ))
)

# ---------------------------------------------------------------------------


class swappTailorphonMenu(TagNode):
    """The menu of Tailorphon, which is not the nav of swapp.

    Two actions: the one to open a dictionary, which shows the form to know
    what to open, and the one to export it, which shows the box to know how
    to export it. An action that is not relevant is disabled. The menu is a
    section, which holds the form which carries the record of Tailorphon.

    """

    def __init__(self, parent: str, relevant: list):
        """Create the menu.

        :param parent: (str) Identifier of the node the menu is appended to
        :param relevant: (list of str) The tasks of the actions which are relevant

        """
        super(swappTailorphonMenu, self).__init__(parent, None, "section", attributes={"aria-label": MSG_MENU})

        _form = TagNode(self.identifier, ID_FORM, "form", attributes={"id": ID_FORM, "method": "post"})
        self.append_child(_form)
        _form.append_child(swappTailorphonMenu.__action(_form.identifier, TASK_OPEN, MSG_OPEN, relevant))
        _form.append_child(swappTailorphonMenu.__action(_form.identifier, TASK_EXPORT, MSG_EXPORT, relevant))

    # -----------------------------------------------------------------------

    @staticmethod
    def __action(parent: str, task: str, text: str, relevant: list) -> HTMLNode:
        """Return the button of an action, disabled when it is not relevant.

        :param parent: (str) Identifier of the node the button is appended to
        :param task: (str) The task the button sends
        :param text: (str) What the button says
        :param relevant: (list of str) The tasks of the actions which are relevant
        :return: (HTMLNode)

        """
        _attributes = {"class": "menuitem", "type": "submit", "name": "event_bake", "value": task}
        if (task in relevant) is False:
            _attributes["disabled"] = None
        return HTMLNode(parent, None, "button", value=text, attributes=_attributes)

# ---------------------------------------------------------------------------


class swappOpenDictionaryPanel(TagNode):
    """The action to open a dictionary.

    What to open, the reference dictionary of a language or a new dictionary
    and what it is created from, the language, and the button. Its fields
    belong to the form which carries the record of Tailorphon. It is hidden
    until the user asks for it with the menu.

    """

    def __init__(self, parent: str, languages: list, shown: bool):
        """Create the action to open a dictionary.

        :param parent: (str) Identifier of the node the panel is appended to
        :param languages: (list of str) The languages SPPAS provides a dictionary for
        :param shown: (bool) The user asked for it with the menu

        """
        super(swappOpenDictionaryPanel, self).__init__(parent, None, "fieldset")
        if shown is False:
            self.add_attribute("hidden", None)
        self.append_child(HTMLNode(self.identifier, None, "legend", value=MSG_OPEN_DICTIONARY))

        self.append_child(HTMLNode(self.identifier, None, "label", value=MSG_WHAT_TO_OPEN,
                                   attributes={"for": ID_OPEN_CHOICE}))
        _choice = TagNode(self.identifier, ID_OPEN_CHOICE, "select",
                          attributes={"id": ID_OPEN_CHOICE, "name": ID_OPEN_CHOICE, "form": ID_FORM})
        self.append_child(_choice)
        _choice.append_child(HTMLNode(_choice.identifier, None, "option", value=MSG_DICTIONARY_OF_LANGUAGE,
                                      attributes={"selected": None}))
        _group = TagNode(_choice.identifier, None, "optgroup", attributes={"label": MSG_NEW_DICTIONARY})
        _choice.append_child(_group)
        for _text in MSG_NEW_DICTIONARIES:
            _group.append_child(HTMLNode(_group.identifier, None, "option", value=_text))

        self.append_child(HTMLNode(self.identifier, None, "label", value=MSG_LANGUAGE,
                                   attributes={"for": ID_OPEN_LANGUAGE}))
        _language = TagNode(self.identifier, ID_OPEN_LANGUAGE, "select",
                            attributes={"id": ID_OPEN_LANGUAGE, "name": ID_OPEN_LANGUAGE, "form": ID_FORM})
        self.append_child(_language)
        for _code in languages:
            _language.append_child(HTMLNode(_language.identifier, None, "option", value=_code,
                                            attributes={"value": _code}))

        self.append_child(HTMLNode(self.identifier, None, "button", value=MSG_OPEN,
                                   attributes={"type": "submit", "form": ID_FORM}))

# ---------------------------------------------------------------------------


class swappLoadingPanel(TagNode):
    """The progress of the loading.

    The progress bar, named for a screen reader by what it measures, the
    loading of the file it names; the name of the process, which the page
    follows.

    """

    def __init__(self, parent: str):
        """Create the progress of the loading.

        :param parent: (str) Identifier of the node the panel is appended to
        :raises: NotImplementedError

        """
        raise NotImplementedError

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
    has one row per pronunciation.

    """

    def __init__(self, parent: str):
        """Create the table.

        :param parent: (str) Identifier of the node the table is appended to
        :raises: NotImplementedError

        """
        raise NotImplementedError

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


class swappDictionaryFooter(TagNode):
    """The footer of the page.

    The name of the file of the dictionary, once it has one, and whether
    what the user sees is saved.

    """

    def __init__(self, parent: str):
        """Create the footer of the dictionary, with nothing in it.

        It says nothing while no dictionary is open.

        :param parent: (str) Identifier of the node the footer is appended to

        """
        super(swappDictionaryFooter, self).__init__(parent, None, "p")
