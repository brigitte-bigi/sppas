"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_importpanel.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The action to import a dictionary of the Tailorphon application.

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

from sppas.ui import _

from ...nodes import swappToggleSection
from ...services.files.files_view import MSG_BROWSE

from ..types.tailorphon_fields import swappFields
from ..types.tailorphon_identifiers import swappIdentifiers
from ..types.tailorphon_imported import swappImportedSources
from ..types.tailorphon_languagechoices import swappLanguageChoices
from ..types.tailorphon_menuactions import swappMenuActions
from ..types.tailorphon_origin import swappDictionaryOrigin
from ..types.tailorphon_resources import swappResources
from ..types.tailorphon_tasks import swappTasks

from .tailorphon_fieldset import swappFieldset
from .tailorphon_taskbutton import swappTaskButton

# ---------------------------------------------------------------------------

MSG_IMPORT_DICTIONARY = _("Import a dictionary")
MSG_IMPORT_SOURCE = _("What is imported")
MSG_NO_PHONEMES = _("SPPAS does not provide the phonemes: a dictionary in IPA cannot be imported.")
MSG_LANGUAGE = _("Language")
MSG_LANGUAGE_OF_DICTIONARY = _("Language of the dictionary")
MSG_CHOOSE_LANGUAGE = _("Choose a language")
MSG_LANGUAGE_CODE = _("Code of the new language")
MSG_NO_LANGUAGE = _("Choose the language of the dictionary, or give a new one.")

# ---------------------------------------------------------------------------


class swappImportDictionaryPanel(swappFieldset):
    """The action to import a dictionary, a file the user gives.

    What is imported, the language the dictionary is written for, and the
    button. A dictionary in IPA can't be chosen while the phonemes are
    missing, and it is said why. The language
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

    # The button, and the text which says why it is disabled.
    BUTTON_ID = "tailorphon_import_button"
    STATE_ID = "tailorphon_import_state"

    # The text which says why a dictionary in IPA can't be chosen.
    SOURCE_STATE_ID = "tailorphon_import_source_state"

    def __init__(self, parent: str, resources: swappResources, origin: swappDictionaryOrigin, shown: bool):
        """Create the action to import a dictionary.

        :param parent: (str) Identifier of the node the panel is appended to
        :param resources: (swappResources) What SPPAS and this machine provide
        :param origin: (swappDictionaryOrigin) What the user gave
        :param shown: (bool) The user asked for it with the menu

        """
        super(swappImportDictionaryPanel, self).__init__(parent, swappIdentifiers.IMPORT_PANEL,
                                                         MSG_IMPORT_DICTIONARY)
        if shown is False:
            self.add_attribute("hidden", None)

        self.__append_sources(origin.get_source(), resources.has_phonemes())
        self.__append_language_choice(origin.is_new_language())
        self.__append_languages(resources.get_languages(), origin)
        _code = self.append_input(swappFields.IMPORT_CODE, MSG_LANGUAGE_CODE, origin.get_code())
        if origin.is_new_language() is False:
            _code.add_attribute("disabled", None)
        self.__append_button(resources.has_file_chooser(), origin.has_language())

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_sources(self, chosen: str, phonemes: bool) -> None:
        """Append the choice of what is imported, and why a dictionary in IPA can't be chosen.

        :param chosen: (str) The one which is chosen, empty if none
        :param phonemes: (bool) SPPAS provides the phonemes

        """
        _sources = swappImportedSources()
        _choice = self.append_select(swappFields.IMPORT_SOURCE, MSG_IMPORT_SOURCE)
        for _source in _sources:
            _relevant = _source != swappImportedSources.IPA or phonemes is True
            _choice.append_choice(_source, _sources.get_text(_source), _source == chosen, _relevant)
        if phonemes is False:
            _choice.add_attribute("aria-describedby", swappImportDictionaryPanel.SOURCE_STATE_ID)
            self.append_child(HTMLNode(self.identifier, None, "p", value=MSG_NO_PHONEMES,
                                       attributes={"id": swappImportDictionaryPanel.SOURCE_STATE_ID}))

    # -----------------------------------------------------------------------

    def __append_language_choice(self, new_language: bool) -> None:
        """Append the choice between a language of SPPAS and a new one.

        :param new_language: (bool) The choice is a new one

        """
        _chosen = swappLanguageChoices.SPPAS
        if new_language is True:
            _chosen = swappLanguageChoices.NEW
        _choices = swappLanguageChoices()
        _group = swappToggleSection(self.identifier, None, swappFields.IMPORT_CHOICE, MSG_LANGUAGE_OF_DICTIONARY)
        self.append_child(_group)
        for _choice in _choices:
            _group.append_choice(swappFields.of(swappFields.IMPORT_CHOICE, _choice), _choice,
                                 _choices.get_text(_choice), _choice == _chosen, {"form": swappIdentifiers.FORM})

    # -----------------------------------------------------------------------

    def __append_languages(self, languages: list, origin: swappDictionaryOrigin) -> None:
        """Append the languages of SPPAS, after the text which asks to choose one.

        :param languages: (list of str) The languages SPPAS provides a dictionary for
        :param origin: (swappDictionaryOrigin) What the user gave

        """
        _choice = self.append_select(swappFields.IMPORT_LANGUAGE, MSG_LANGUAGE)
        if origin.is_new_language() is True:
            _choice.add_attribute("disabled", None)
        _choice.append_choice("", MSG_CHOOSE_LANGUAGE)
        _choice.append_values(languages, origin.get_language())

    # -----------------------------------------------------------------------

    def __append_button(self, browsing: bool, has_language: bool) -> None:
        """Append why the button is disabled, hidden when it is not, and the button.

        :param browsing: (bool) The button opens the window which chooses the file
        :param has_language: (bool) The user gave the language

        """
        _state = HTMLNode(self.identifier, None, "p", value=MSG_NO_LANGUAGE,
                          attributes={"id": swappImportDictionaryPanel.STATE_ID})
        self.append_child(_state)
        _text = swappMenuActions().get_text(swappTasks.IMPORT)
        if browsing is True:
            _text = MSG_BROWSE
        _button = swappTaskButton(self.identifier, swappImportDictionaryPanel.BUTTON_ID, _text,
                                  swappTasks.TAILOR_FILE)
        self.append_child(_button)
        if has_language is True:
            _state.add_attribute("hidden", None)
        else:
            _button.add_attribute("disabled", None)
            _button.add_attribute("aria-describedby", swappImportDictionaryPanel.STATE_ID)
