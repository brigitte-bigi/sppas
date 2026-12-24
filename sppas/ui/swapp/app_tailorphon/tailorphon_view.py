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

from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import HTMLTree
from whakerpy.htmlmaker import TagNode

from sppas.core.config import sg
from sppas.ui import _

from ..swapp_core.swappsg import swapp_settings
from ..swapp_base.swapp_view import swappBaseView
from ..services.process import PROCESS_FIELD
from ..services.process import swappProcessManager
from ..services.process import swappProgressDialog

from .tailorphon_record import FIELD_ASKING_TASK
from .tailorphon_record import FIELD_CARRIED_CODE
from .tailorphon_record import FIELD_CARRIED_LANGUAGE
from .tailorphon_record import TASK_CREATE
from .tailorphon_record import TASK_OPEN
from .tailorphon_record import TASK_SYLLABIFY
from .tailorphon_record import swappTailorphonRecord
from .tailorphon_panels import ID_DICTIONARY
from .tailorphon_panels import ID_FILES
from .tailorphon_panels import ID_OPEN_STATE
from .tailorphon_panels import ID_FORM
from .tailorphon_panels import MSG_PRONUNCIATION
from .tailorphon_panels import MSG_PRONUNCIATIONS
from .tailorphon_panels import MSG_SYLLABIFIED
from .tailorphon_panels import MSG_SYLLABLES
from .tailorphon_panels import MSG_SYLLABLE_CLASSES
from .tailorphon_panels import MSG_SYLLABLE_STRUCTURES
from .tailorphon_panels import MSG_TOKEN
from .tailorphon_panels import swappTailorphonMenu
from .tailorphon_panels import swappConfirmationDialog
from .tailorphon_panels import swappWrittenFile
from .tailorphon_panels import swappImportDictionaryPanel
from .tailorphon_panels import swappOpenDictionaryPanel
from .tailorphon_panels import swappCreateDictionaryPanel
from .tailorphon_panels import swappActionForm
from .tailorphon_panels import swappActionBar
from .tailorphon_panels import swappResultDialog
from .tailorphon_panels import swappResultTable
from .tailorphon_panels import swappCriteriaSection
from .tailorphon_panels import swappDictionaryFooter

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
        return ID_FORM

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
        self._htree.body_script.set_value(BODY_SCRIPT.format(js=swapp_settings.js, section=ID_FILES))

    # -----------------------------------------------------------------------
    # Update the tree -- for baking the page
    # -----------------------------------------------------------------------

    def populate_tree_content(self, record: swappTailorphonRecord) -> None:
        """Populate the main content of the page, as the record says it.

        The menu stands at the top, with why no dictionary can be opened when
        it is so, then the section of the files, which the
        action to import a dictionary uses, then the actions to import a
        dictionary, to open one and to create one; each is hidden until the
        user asks for it with the menu. The section of the criteria, hidden,
        follows, then the form of the action asked for, if it has one, and the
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
        for _said in ("error", "info"):
            if _said in _shown:
                _dialog = _main.get_child(_said + "_dialog")
                _dialog.append_child(HTMLNode(_dialog.identifier, None, "p", value=html.escape(_shown[_said])))
        if "written" in _shown:
            _dialog = _main.get_child("info_dialog")
            _dialog.append_child(swappWrittenFile(_dialog.identifier, _shown["written"]["filename"],
                                                  _shown["written"]["address"]))
        if "result" in _shown:
            _main.append_child(swappTailorphonView.__create_result(_main.identifier, _shown["result"]))

        _menu = swappTailorphonMenu(_main.identifier, _shown.get("relevant", list()), _shown.get("asked", ""),
                                    "why_not_open" in _shown)
        _main.append_child(_menu)
        if "why_not_open" in _shown:
            _main.append_child(HTMLNode(_main.identifier, None, "p", value=_shown["why_not_open"],
                                        attributes={"id": ID_OPEN_STATE}))
        # The name of the process stands with its progress.
        _carried = record.serialize()
        _carried.pop(PROCESS_FIELD, "")
        # What the task which asks a question carried stands with the question.
        for _name in (FIELD_ASKING_TASK, FIELD_CARRIED_LANGUAGE, FIELD_CARRIED_CODE):
            _carried.pop(_name, "")
        for _name in _carried:
            _menu.append_child(EmptyNode(_menu.identifier, None, "input",
                                         attributes={"type": "hidden", "name": _name,
                                                     "value": html.escape(_carried[_name], quote=True)}))

        if "question" in _shown:
            _main.append_child(swappTailorphonView.__create_question(_main.identifier, record))

        self.__files = TagNode(_main.identifier, ID_FILES, "section", attributes={"id": ID_FILES})
        if _shown.get("importing", False) is False or _shown.get("browsing", True) is True:
            self.__files.add_attribute("hidden", None)
        _main.append_child(self.__files)

        _main.append_child(swappImportDictionaryPanel(_main.identifier, _shown.get("languages", list()),
                                                      _shown.get("importing", False),
                                                      _shown.get("given", dict()), _shown.get("browsing", True)))
        _main.append_child(swappOpenDictionaryPanel(_main.identifier, _shown.get("languages", list()),
                                                    _shown.get("opening", False)))
        _main.append_child(swappCreateDictionaryPanel(_main.identifier, _shown.get("languages", list()),
                                                      _shown.get("creating", False)))
        _main.append_child(swappCriteriaSection(_main.identifier))
        if "proposed" in _shown:
            _main.append_child(swappActionForm(_main.identifier, _shown["asked"], _shown["proposed"]))
        _main.append_child(swappActionBar(_main.identifier, _shown.get("relevant", list()),
                                          _shown.get("domain", ""), _shown.get("open", False)))

        if "pronunciations" in _shown:
            _main.append_child(self.get_table(record))
        else:
            _main.append_child(HTMLNode(_main.identifier, None, "p", value=MSG_INTRO))

        if "progress" in _shown:
            _main.append_child(self.get_progress(record))

        self.__footer.set_state(_shown.get("filename", ""), _shown.get("saved", False))

    # -----------------------------------------------------------------------

    def get_table(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the table of the dictionary, alone, with the columns the record says to show.

        :param record: (swappTailorphonRecord) What is to be shown, among it "pronunciations"
        :return: (HTMLNode) The table, which is not appended to the page

        """
        _caption = MSG_PRONUNCIATIONS
        _columns = (MSG_TOKEN, MSG_PRONUNCIATION)
        if record.get_shown_task() == TASK_SYLLABIFY:
            _caption = MSG_SYLLABIFIED
            _columns = (MSG_TOKEN, MSG_PRONUNCIATION, MSG_SYLLABLES, MSG_SYLLABLE_CLASSES, MSG_SYLLABLE_STRUCTURES)
        _table = swappResultTable(self._htree.body_main.identifier, _caption, _columns,
                                  record.get_to_be_shown()["pronunciations"])
        _table.add_attribute("id", ID_DICTIONARY)

        return _table

    # -----------------------------------------------------------------------

    def get_progress(self, record: swappTailorphonRecord) -> swappProgressDialog:
        """Return the dialog of the progress of a long process, alone.

        It holds what the page sends once the process has ended: the task,
        under the name of the event which asks for what the process gave.

        :param record: (swappTailorphonRecord) What is to be shown, among it "progress"
        :raises: OSError: The file of the process exists, and it can't be read
        :return: (swappProgressDialog) The dialog, which is not appended to the page

        """
        _progress = record.get_to_be_shown()["progress"]
        _manager = swappProcessManager(self._htree.body_main.identifier, ID_FORM)
        _dialog = _manager.container(record.get_process(), _progress["label"])
        _place = _dialog.get_place()
        _place.append_child(EmptyNode(_place.identifier, None, "input",
                                      attributes={"type": "hidden", "form": ID_FORM, "name": _progress["event"],
                                                  "value": html.escape(record.get_task(), quote=True)}))

        return _dialog

    # -----------------------------------------------------------------------

    def get_dialog(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the dialog the record says to show, alone.

        It is the one of the question asked before something is replaced, the
        one of the information when a file was written for the user, or the
        one of what an action found, and the page stays the same.

        :param record: (swappTailorphonRecord) What is to be shown, among it "question", "written" or "result"
        :return: (HTMLNode) The dialog, which is not appended to the page

        """
        _shown = record.get_to_be_shown()
        if "question" in _shown:
            return swappTailorphonView.__create_question(self._htree.body_main.identifier, record)
        if "written" in _shown:
            return self.__create_information(_shown["written"]["filename"], _shown["written"]["address"])

        return swappTailorphonView.__create_result(self._htree.body_main.identifier, _shown["result"])

    # -----------------------------------------------------------------------

    def get_form(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the form the user asked for, alone.

        It is the one to open a dictionary, the one to create a dictionary, or
        the one of an action on the dictionary, and the page stays the same.

        :param record: (swappTailorphonRecord) What is to be shown, among it "asked"
        :return: (HTMLNode) The form, which is not appended to the page

        """
        _shown = record.get_to_be_shown()
        _parent = self._htree.body_main.identifier
        if _shown["asked"] == TASK_OPEN:
            return swappOpenDictionaryPanel(_parent, _shown["languages"], True)
        if _shown["asked"] == TASK_CREATE:
            return swappCreateDictionaryPanel(_parent, _shown["languages"], True)

        return swappActionForm(_parent, _shown["asked"], _shown["proposed"])

    # -----------------------------------------------------------------------

    def get_rows(self, record: swappTailorphonRecord) -> list:
        """Return the rows of the tokens which changed, alone.

        :param record: (swappTailorphonRecord) What is to be shown, among it "rows"
        :return: (list of tuple) A token, the one its rows come after, and its rows in HTML, empty if it was removed

        """
        _written = list()
        for _token, _after, _rows in record.get_to_be_shown()["rows"]:
            _written.append((_token, _after, swappResultTable.write_rows(_rows)))

        return _written

    # -----------------------------------------------------------------------

    def get_footer(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the footer of the dictionary, alone.

        :param record: (swappTailorphonRecord) What is to be shown, among it "filename" and "saved"
        :return: (HTMLNode) The footer

        """
        _shown = record.get_to_be_shown()
        self.__footer.set_state(_shown.get("filename", ""), _shown.get("saved", False))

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

    @staticmethod
    def __create_question(parent: str, record: swappTailorphonRecord) -> HTMLNode:
        """Return the dialog of the question, with the task which asks it and what this task carried.

        :param parent: (str) Identifier of the node the dialog is made for
        :param record: (swappTailorphonRecord) What is to be shown, among it "question"
        :return: (HTMLNode) The dialog, which is not appended to its parent

        """
        _transmitted = record.serialize()
        _carried = dict()
        for _name in (FIELD_CARRIED_LANGUAGE, FIELD_CARRIED_CODE):
            if _name in _transmitted:
                _carried[_name] = _transmitted[_name]

        return swappConfirmationDialog(parent, record.get_to_be_shown()["question"],
                                       _transmitted[FIELD_ASKING_TASK], _carried)

    # -----------------------------------------------------------------------

    @staticmethod
    def __create_result(parent: str, result: dict) -> HTMLNode:
        """Return the dialog of what an action found.

        :param parent: (str) Identifier of the node the dialog is made for
        :param result: (dict) The task which found it, what it was given, and what is shown of it
        :return: (HTMLNode) The dialog, which is not appended to its parent

        """
        return swappResultDialog(parent, result["task"], result["given"], result["columns"], result["rows"],
                                 result["found"], result["accepted"], result["local"])

    # -----------------------------------------------------------------------

    def __create_information(self, filename: str, address: str) -> HTMLNode:
        """Return the dialog of the information of the page, which says that a file was written.

        :param filename: (str) Name of the file, with its path
        :param address: (str) The address it is downloaded at, empty when the server is the local one
        :return: (HTMLNode) The dialog, which is not appended to the page

        """
        _dialogs = TagNode(self._htree.body_main.identifier, None, "div")
        self.append_alert_dialogs(_dialogs)
        _dialog = _dialogs.get_child("info_dialog")
        _dialog.append_child(swappWrittenFile(_dialog.identifier, filename, address))

        return _dialog
