"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_createpanel.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The action to create a dictionary of the Tailorphon application.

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

from sppas.ui import _

from ..types.tailorphon_created import swappCreatedSources
from ..types.tailorphon_fields import swappFields
from ..types.tailorphon_identifiers import swappIdentifiers
from ..types.tailorphon_menuactions import swappMenuActions
from ..types.tailorphon_origin import swappDictionaryOrigin
from ..types.tailorphon_resources import swappResources
from ..types.tailorphon_tasks import swappTasks

from .tailorphon_choicefield import swappChoiceField
from .tailorphon_fieldset import swappFieldset
from .tailorphon_taskbutton import swappTaskButton

# ---------------------------------------------------------------------------

MSG_CREATE_DICTIONARY = _("Create a dictionary")
MSG_CREATE_CHOICE = _("Initial content of the dictionary")
MSG_CREATE_LANGUAGE = _("Copy the entries of the dictionary of this language")
MSG_CREATE_CODE = _("Code of the new dictionary")
MSG_CREATE_CODE_HELP = _(
    "This code gives its name to the file: with the code abc, the file is abc.dict. "
    "At most 8 characters: letters without accent, digits and _. "
    "It must be different from the codes of the languages of SPPAS.")

# ---------------------------------------------------------------------------


class swappCreateDictionaryPanel(swappFieldset):
    """The action to create a dictionary.

    What it is created from, what this choice requires, the code of the new
    dictionary with what it is for, and the button. The language whose
    dictionary it is created from is hidden, with its label, until this
    choice is the one of the user.
    The fields belong to the form which carries the record of Tailorphon.
    What requires more dictionaries than SPPAS provides is disabled, and so
    are the fillers when its resources have none. The action is hidden until
    the user asks for it with the menu.

    """

    # What holds the language a dictionary is created from, with its label.
    LANGUAGE_FIELD_ID = "tailorphon_create_language_field"

    # The text which says what the code of a new dictionary is for, and what it can be.
    CODE_HELP_ID = "tailorphon_create_code_help"

    def __init__(self, parent: str, resources: swappResources, origin: swappDictionaryOrigin, shown: bool):
        """Create the action to create a dictionary.

        :param parent: (str) Identifier of the node the panel is appended to
        :param resources: (swappResources) What SPPAS provides
        :param origin: (swappDictionaryOrigin) What the user gave
        :param shown: (bool) The user asked for it with the menu

        """
        super(swappCreateDictionaryPanel, self).__init__(parent, swappIdentifiers.CREATE_PANEL,
                                                         MSG_CREATE_DICTIONARY)
        if shown is False:
            self.add_attribute("hidden", None)

        self.__append_sources(resources, origin.get_source())
        self.__append_languages(resources.get_languages(), origin)
        _code = self.append_input(swappFields.CREATE_CODE, MSG_CREATE_CODE, origin.get_code())
        _code.add_attribute("aria-describedby", swappCreateDictionaryPanel.CODE_HELP_ID)
        self.append_child(HTMLNode(self.identifier, None, "p", value=MSG_CREATE_CODE_HELP,
                                   attributes={"id": swappCreateDictionaryPanel.CODE_HELP_ID}))
        self.append_child(swappTaskButton(self.identifier, None, swappMenuActions().get_text(swappTasks.CREATE),
                                          swappTasks.CREATE_DICTIONARY))

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_sources(self, resources: swappResources, chosen: str) -> None:
        """Append the choice of what the dictionary is created from.

        :param resources: (swappResources) What SPPAS provides
        :param chosen: (str) The one which is chosen, empty if none

        """
        _sources = swappCreatedSources()
        _choice = self.append_select(swappFields.CREATE_CHOICE, MSG_CREATE_CHOICE)
        for _source in _sources:
            _relevant = len(resources.get_languages()) >= _sources.get_nb_languages(_source)
            if _source == swappCreatedSources.FILLERS:
                _relevant = resources.has_fillers()
            _choice.append_choice(_source, _sources.get_text(_source), _source == chosen, _relevant)

    # -----------------------------------------------------------------------

    def __append_languages(self, languages: list, origin: swappDictionaryOrigin) -> None:
        """Append the languages of SPPAS whose dictionary the new one can be created from.

        :param languages: (list of str) The languages SPPAS provides a dictionary for
        :param origin: (swappDictionaryOrigin) What the user gave

        """
        _field = TagNode(self.identifier, swappCreateDictionaryPanel.LANGUAGE_FIELD_ID, "div",
                         attributes={"id": swappCreateDictionaryPanel.LANGUAGE_FIELD_ID})
        if origin.get_source() != swappCreatedSources.LANGUAGE:
            _field.add_attribute("hidden", None)
        self.append_child(_field)

        _field.append_child(HTMLNode(_field.identifier, None, "label", value=MSG_CREATE_LANGUAGE,
                                     attributes={"for": swappFields.CREATE_LANGUAGE}))
        _choice = swappChoiceField(_field.identifier, swappFields.CREATE_LANGUAGE)
        _choice.append_values(languages, origin.get_language())
        _field.append_child(_choice)
