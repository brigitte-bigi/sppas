"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The view of the Tailorphon application.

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

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import HTMLTree
from whakerpy.htmlmaker import TagNode

from sppas.core.config import sg
from sppas.ui import _

from ..services.process import swappProcessManager
from ..services.process import swappProgressDialog
from ..swapp_base.swapp_view import swappBaseView
from ..swapp_core.swappsg import swapp_settings

from .nodes.forms.tailorphon_actionforms import swappActionForms
from .nodes.tailorphon_actionbar import swappActionBar
from .nodes.tailorphon_confirmationdialog import swappConfirmationDialog
from .nodes.tailorphon_createpanel import swappCreateDictionaryPanel
from .nodes.tailorphon_criteriasection import swappCriteriaSection
from .nodes.tailorphon_dictionarytable import swappDictionaryTable
from .nodes.tailorphon_footer import swappDictionaryFooter
from .nodes.tailorphon_hiddenfield import swappHiddenField
from .nodes.tailorphon_importpanel import swappImportDictionaryPanel
from .nodes.tailorphon_menu import swappTailorphonMenu
from .nodes.tailorphon_openpanel import swappOpenDictionaryPanel
from .nodes.tailorphon_resultdialog import swappResultDialog
from .nodes.tailorphon_resulttable import swappResultTable
from .nodes.tailorphon_writtenfile import swappWrittenFile
from .tailorphon_record import swappTailorphonRecord
from .types.tailorphon_created import swappCreatedSources
from .types.tailorphon_enumeration import swappEnumeration
from .types.tailorphon_identifiers import swappIdentifiers
from .types.tailorphon_imported import swappImportedSources
from .types.tailorphon_origin import swappDictionaryOrigin
from .types.tailorphon_produced import swappProducedFile
from .types.tailorphon_shown import swappShown
from .types.tailorphon_tasks import swappTasks

# ---------------------------------------------------------------------------

MSG_HEADER = f"SPPAS {sg.__release__} » " + _("Tailorphon")
MSG_INTRO = _("Tailorphon shows a pronunciation dictionary as tokens and their pronunciations, "
              "and lets you tailor them: check those already listed, choose among suggested ones, "
              "and adapt the dictionary to your corpus.")

# The script of the page, filled in with the folder of the scripts, and the identifier of the section of the files.
BODY_SCRIPT = """
        import {{ TailorphonManager }} from '/{js}sppas.js';
        import SwappFiles from '/{js}swapp_files.js';

        // The two managers drive the page of Tailorphon and the container of
        // the provision of files: they are started when the page shows them,
        // and not while it shows the help.
        if (document.getElementById('{section}') !== null) {{
            const swappFiles = new SwappFiles();
            swappFiles.handleSwappFilesOnLoad();
            const tailorphonManager = new TailorphonManager();
            tailorphonManager.handleTailorphonManagerOnLoad();
        }}
"""

# ---------------------------------------------------------------------------


class swappTailorphonView(swappBaseView):
    """View class responsible for populating the page of Tailorphon.

    It builds the page from a record: the menu, the section of the files, the
    actions to import a dictionary, to open one and to create one, the section
    of the criteria, the form of the action asked for, the actions on the
    dictionary, then, at the same place, the text that says what Tailorphon
    does or the dictionary, and the footer of the dictionary. While a long
    process goes, its progress is shown over the page. It decides nothing:
    what it shows was decided before it was called.

    """

    def __init__(self, tree: HTMLTree):
        """Initialize and populate the Tailorphon view structure.

        :param tree: (HTMLTree) An existing HTML tree to populate
        :raises: TypeError: tree is not an instance of HTMLTree

        """
        if isinstance(tree, HTMLTree) is False:
            raise TypeError("swappTailorphonView: tree must be an instance of HTMLTree. "
                            "Got {} instead.".format(type(tree)))
        # The footer of the dictionary is created when the base view populates
        # the footer of the page, and the section of the files with the main content.
        self.__footer = None
        self.__files = None
        super(swappTailorphonView, self).__init__(tree, MSG_HEADER)

    # -----------------------------------------------------------------------
    # Populate the tree
    # -----------------------------------------------------------------------

    def _populate_head_css(self, *args, **kwargs):
        """Override. Add the sheet of the KeyPiano of Whakerexa, and the one of Tailorphon."""
        super()._populate_head_css(*args, **kwargs)
        self._htree.head.link("stylesheet", swapp_settings.wexa_statics + "css/extras/keypiano.css",
                              link_type="text/css")
        self._htree.head.link("stylesheet", swapp_settings.css + "app_tailorphon.css", link_type="text/css")

    # -----------------------------------------------------------------------

    def _populate_body_header(self):
        """Override. Populate the header area of the page."""
        self.append_responsive_menu_button(self._htree.body_header)

    # -----------------------------------------------------------------------

    def _form_id(self) -> str:
        """Override. Return the identifier of the form which carries the record of the app."""
        return swappIdentifiers.FORM

    # -----------------------------------------------------------------------

    def _populate_body_footer(self, *args, **kwargs):
        """Override. Append the footer of the dictionary to the one of swapp."""
        super()._populate_body_footer(*args, **kwargs)
        self.__footer = swappDictionaryFooter(self._htree.body_footer.identifier)
        self._htree.body_footer.append_child(self.__footer)

    # -----------------------------------------------------------------------

    def populate_body_script(self):
        """Override. Populate the script body section."""
        self._htree.body_script.add_attribute("type", "module")
        self._htree.body_script.set_value(BODY_SCRIPT.format(js=swapp_settings.js, section=swappIdentifiers.FILES))

    # -----------------------------------------------------------------------
    # Update the tree -- for baking the page
    # -----------------------------------------------------------------------

    def populate_tree_content(self, record: swappTailorphonRecord) -> None:
        """Populate the main content of the page, as the record says it.

        The menu stands at the top, with why no dictionary can be opened when
        it is so, then the section of the files, which the
        action to import a dictionary uses, then the actions to import a
        dictionary, to open one and to create one; each is hidden until the
        user asks for it with the menu. The section of the criteria follows,
        hidden until the user asks for an action which is given some, then the
        form of the action asked for, if it has one, and the
        actions on the dictionary, hidden while there is none. Then stands the
        text that says what Tailorphon does, or the dictionary. The progress
        of a long process is over them. What was refused or failed is said
        in the dialog of the errors, what the user has to know of an action
        which is done, in the one of the information, and what is asked before
        something is replaced, in a dialog of its own. A file which was written
        for the user is said in the dialog of the information, and the result
        it was written with stays in its dialog. The container of the provision of
        files is placed by populate_files().

        :param record: (swappTailorphonRecord) What is to be shown
        :raises: TypeError: The given record is not a swappTailorphonRecord

        """
        if isinstance(record, swappTailorphonRecord) is False:
            raise TypeError("swappTailorphonView: record must be an instance of swappTailorphonRecord. "
                            "Got {} instead.".format(type(record)))

        _shown = record.get_to_be_shown()
        _main = self._htree.body_main
        self.append_alert_dialogs(_main)
        self.__populate_messages(record)
        if _shown.has(swappShown.RESULT) is True:
            _main.append_child(swappResultDialog(_main.identifier, _shown.get(swappShown.RESULT)))

        self.__populate_menu(record)
        if _shown.has(swappShown.QUESTION) is True:
            _main.append_child(self.__create_question(record))
        self.__populate_panels(record)
        self.__populate_action(record)
        _main.append_child(swappActionBar(_main.identifier, _shown.get(swappShown.RELEVANT),
                                          _shown.get(swappShown.ASKED), record.is_open()))

        if _shown.has(swappShown.PRONUNCIATIONS) is True:
            _main.append_child(self.get_table(record))
        else:
            _main.append_child(HTMLNode(_main.identifier, None, "p", value=MSG_INTRO))
        if _shown.has(swappShown.PROGRESS) is True:
            _main.append_child(self.get_progress(record))
        self.get_footer(record)

    # -----------------------------------------------------------------------

    def get_table(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the table of the dictionary, alone, with the columns the record says to show.

        :param record: (swappTailorphonRecord) What is to be shown, among it PRONUNCIATIONS
        :return: (HTMLNode) The table, which is not appended to the page

        """
        return swappDictionaryTable(self._htree.body_main.identifier,
                                    record.get_to_be_shown().get(swappShown.PRONUNCIATIONS),
                                    record.get_shown_task() == swappTasks.SYLLABIFY)

    # -----------------------------------------------------------------------

    def get_progress(self, record: swappTailorphonRecord) -> swappProgressDialog:
        """Return the dialog of the progress of a long process, alone.

        It holds what the page sends once the process has ended: the task,
        under the name of the event which asks for what the process gave.

        :param record: (swappTailorphonRecord) What is to be shown, among it PROGRESS
        :raises: OSError: The file of the process exists, and it can't be read
        :return: (swappProgressDialog) The dialog, which is not appended to the page

        """
        _running = record.get_to_be_shown().get(swappShown.PROGRESS)
        _manager = swappProcessManager(self._htree.body_main.identifier, swappIdentifiers.FORM)
        _dialog = _manager.container(record.get_process(), _running.get_label())
        _place = _dialog.get_place()
        _place.append_child(swappHiddenField(_place.identifier, _running.get_event(), record.get_sent_task()))

        return _dialog

    # -----------------------------------------------------------------------

    def get_dialog(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the dialog the record says to show, alone.

        It is the one of the question asked before something is replaced, the
        one of the information when a file was written for the user, or the
        one of what an action found, and the page stays the same.

        :param record: (swappTailorphonRecord) What is to be shown, among it QUESTION, WRITTEN or RESULT
        :return: (HTMLNode) The dialog, which is not appended to the page

        """
        _shown = record.get_to_be_shown()
        if _shown.has(swappShown.QUESTION) is True:
            return self.__create_question(record)
        if _shown.has(swappShown.WRITTEN) is True:
            return self.__create_information(_shown.get(swappShown.WRITTEN))

        return swappResultDialog(self._htree.body_main.identifier, _shown.get(swappShown.RESULT))

    # -----------------------------------------------------------------------

    def get_form(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the form the user asked for, alone.

        It is the one to open a dictionary, the one to create a dictionary, the
        section of the criteria, or the one of another action on the
        dictionary, and the page stays the same.

        :param record: (swappTailorphonRecord) What is to be shown, among it FORM
        :return: (HTMLNode) The form, which is not appended to the page

        """
        _shown = record.get_to_be_shown()
        _parent = self._htree.body_main.identifier
        _task = _shown.get(swappShown.FORM)
        if _task == swappTasks.OPEN:
            return swappOpenDictionaryPanel(_parent, _shown.get(swappShown.RESOURCES).get_languages(), True)
        if _task == swappTasks.CREATE:
            return swappCreateDictionaryPanel(_parent, _shown.get(swappShown.RESOURCES), swappDictionaryOrigin(),
                                              True)

        _proposed = None
        if _shown.has(swappShown.PROPOSED) is True:
            _proposed = _shown.get(swappShown.PROPOSED)
        if _task == swappTasks.EXTRACT:
            return swappCriteriaSection(_parent, _task, _proposed)

        return swappActionForms.create(_parent, _task, _proposed)

    # -----------------------------------------------------------------------

    def get_rows(self, record: swappTailorphonRecord) -> str:
        """Return the rows of the token which changed, alone.

        :param record: (swappTailorphonRecord) What is to be shown, among it ROWS
        :return: (str) The rows in HTML, empty if the token was removed

        """
        return swappResultTable.write_rows(record.get_to_be_shown().get(swappShown.ROWS).get_rows())

    # -----------------------------------------------------------------------

    def get_footer(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the footer of the dictionary, alone, with the state the record says to show, if any.

        :param record: (swappTailorphonRecord) What is to be shown
        :return: (HTMLNode) The footer

        """
        _shown = record.get_to_be_shown()
        if _shown.has(swappShown.STATE) is True:
            _state = _shown.get(swappShown.STATE)
            self.__footer.set_state(_state.get_filename(), _state.is_saved())
        else:
            self.__footer.set_state("", False)

        return self.__footer

    # -----------------------------------------------------------------------

    def populate_files(self, container: HTMLNode) -> None:
        """Place the container of the provision of files in the section of the files.

        The section is hidden when its container is: it has nothing to say.

        :param container: (HTMLNode) The container the service of the files built

        """
        self.__files.append_child(container)
        if container.has_attribute("hidden") is True:
            self.__files.set_attribute("hidden", None)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __populate_messages(self, record: swappTailorphonRecord) -> None:
        """Fill in the dialogs of the errors and of the information with what the record says.

        :param record: (swappTailorphonRecord) What is to be shown

        """
        _shown = record.get_to_be_shown()
        for _key in (swappShown.ERROR, swappShown.INFO):
            if _shown.has(_key) is True:
                _dialog = self._htree.body_main.get_child(_key + "_dialog")
                _dialog.append_child(HTMLNode(_dialog.identifier, None, "p", value=html.escape(_shown.get(_key))))
        if _shown.has(swappShown.WRITTEN) is True:
            _dialog = self._htree.body_main.get_child("info_dialog")
            _dialog.append_child(swappWrittenFile(_dialog.identifier, _shown.get(swappShown.WRITTEN)))

    # -----------------------------------------------------------------------

    def __populate_menu(self, record: swappTailorphonRecord) -> None:
        """Append the menu, with what the page transmits, and why no dictionary can be opened, if so.

        :param record: (swappTailorphonRecord) What is to be shown

        """
        _shown = record.get_to_be_shown()
        _main = self._htree.body_main
        _explained = _shown.has(swappShown.WHY_NOT_OPEN)
        _menu = swappTailorphonMenu(_main.identifier, _shown.get(swappShown.RELEVANT), _shown.get(swappShown.ASKED),
                                    _explained)
        _main.append_child(_menu)
        if _explained is True:
            _main.append_child(HTMLNode(_main.identifier, None, "p", value=_shown.get(swappShown.WHY_NOT_OPEN),
                                        attributes={"id": swappIdentifiers.OPEN_STATE}))
        _carried = record.serialize_page()
        for _name in _carried:
            _menu.append_child(swappHiddenField(_menu.identifier, _name, _carried[_name]))

    # -----------------------------------------------------------------------

    def __populate_panels(self, record: swappTailorphonRecord) -> None:
        """Append the section of the files, and the actions to import a dictionary, to open one and to create one.

        :param record: (swappTailorphonRecord) What is to be shown

        """
        _shown = record.get_to_be_shown()
        _main = self._htree.body_main
        _asked = _shown.get(swappShown.ASKED)
        _resources = _shown.get(swappShown.RESOURCES)

        self.__files = TagNode(_main.identifier, swappIdentifiers.FILES, "section",
                               attributes={"id": swappIdentifiers.FILES})
        if _asked != swappTasks.IMPORT or _resources.has_file_chooser() is True:
            self.__files.add_attribute("hidden", None)
        _main.append_child(self.__files)

        _imported = swappTailorphonView.__get_origin(record, swappImportedSources())
        _main.append_child(swappImportDictionaryPanel(_main.identifier, _resources, _imported,
                                                      _asked == swappTasks.IMPORT))
        _main.append_child(swappOpenDictionaryPanel(_main.identifier, _resources.get_languages(),
                                                    _asked == swappTasks.OPEN))
        _created = swappTailorphonView.__get_origin(record, swappCreatedSources())
        _main.append_child(swappCreateDictionaryPanel(_main.identifier, _resources, _created,
                                                      _asked == swappTasks.CREATE))

    # -----------------------------------------------------------------------

    def __populate_action(self, record: swappTailorphonRecord) -> None:
        """Append the section of the criteria, and the form of the action asked for, if it has one.

        :param record: (swappTailorphonRecord) What is to be shown

        """
        _shown = record.get_to_be_shown()
        _main = self._htree.body_main
        _form = ""
        if _shown.has(swappShown.FORM) is True:
            _form = _shown.get(swappShown.FORM)
        if _form != swappTasks.EXTRACT:
            _main.append_child(swappCriteriaSection(_main.identifier))
        if len(_form) > 0:
            _main.append_child(self.get_form(record))

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_origin(record: swappTailorphonRecord, sources: swappEnumeration) -> swappDictionaryOrigin:
        """Return what the user gave, if it is one of the given sources.

        :param record: (swappTailorphonRecord) What is to be shown, among it ORIGIN
        :param sources: (swappEnumeration) What is imported, or what a dictionary is created from
        :return: (swappDictionaryOrigin) An empty one if the user gave another one, or none

        """
        _origin = record.get_to_be_shown().get(swappShown.ORIGIN)
        if _origin.get_source() in sources:
            return _origin

        return swappDictionaryOrigin()

    # -----------------------------------------------------------------------

    def __create_question(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the dialog of the question, with the task which asks it and what this task carried.

        :param record: (swappTailorphonRecord) What is to be shown, among it QUESTION
        :return: (HTMLNode) The dialog, which is not appended to the page

        """
        return swappConfirmationDialog(self._htree.body_main.identifier,
                                       record.get_to_be_shown().get(swappShown.QUESTION),
                                       record.serialize_question())

    # -----------------------------------------------------------------------

    def __create_information(self, produced: swappProducedFile) -> HTMLNode:
        """Return the dialog of the information of the page, which says that a file was written.

        :param produced: (swappProducedFile) The file
        :return: (HTMLNode) The dialog, which is not appended to the page

        """
        _dialogs = TagNode(self._htree.body_main.identifier, None, "div")
        self.append_alert_dialogs(_dialogs)
        _dialog = _dialogs.get_child("info_dialog")
        _dialog.append_child(swappWrittenFile(_dialog.identifier, produced))

        return _dialog
