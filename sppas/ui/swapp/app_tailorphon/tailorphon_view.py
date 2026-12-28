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

from sppas.ui.swapp.services.process import swappProcessManager
from sppas.ui.swapp.services.process import swappProgressDialog
from sppas.ui.swapp.swapp_base.swapp_view import swappBaseView
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from .tailorphon_exc import swappRefusal
from .tailorphon_msg import MSG_INTRO
from .tailorphon_msg import MSG_NO_DICTIONARY
from .tailorphon_msg import MSG_TITLE
from .tailorphon_record import swappTailorphonRecord
from .views.action_bar_view import swappActionBarView
from .views.criteria_view import swappCriteriaView
from .views.dialog_view import swappDialogView
from .views.dictionary_view import swappDictionaryView
from .views.form_view import swappFormView
from .views.loading_view import swappLoadingView
from .views.menu_view import swappMenuView
from .views.message_view import swappMessageView
from .views.nodes.tags import swappTailorphonTags
from .views.result_view import swappResultView

# ---------------------------------------------------------------------------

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
    """Create the page of Tailorphon.

    The parts of the page are created by the classes of the package views, and this class
    places them. From the top to the bottom:

        - the dialogs of the errors, of the information and of a result;
        - the menu, and the dialog of a question;
        - the section of the files, and the forms to load a dictionary;
        - the form of the criteria, and the one of the current action;
        - the actions on the dictionary;
        - the table of the dictionary, or an introduction if none is open;
        - the footer of the dictionary, in the footer of the page.

    The methods "get_" return a single part, when it is the only one to be updated in the
    page, or a text the main controller asks for.

    It decides nothing: everything it shows is in the record.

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
        super(swappTailorphonView, self).__init__(tree, f"SPPAS {sg.__release__} » " + MSG_TITLE)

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
        return "tailorphon_form"

    # -----------------------------------------------------------------------

    def _populate_body_footer(self, *args, **kwargs):
        """Override. Append the footer of the dictionary to the one of swapp."""
        super()._populate_body_footer(*args, **kwargs)
        _dictionary = swappDictionaryView(self._htree.body_footer.identifier, swappTailorphonRecord())
        self.__footer = _dictionary.create_footer()
        self._htree.body_footer.append_child(self.__footer)

    # -----------------------------------------------------------------------

    def populate_body_script(self):
        """Override. Populate the script body section."""
        self._htree.body_script.add_attribute("type", "module")
        self._htree.body_script.set_value(BODY_SCRIPT.format(js=swapp_settings.js, section="tailorphon_files_panel"))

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

        _shown = record.get_extras()
        _main = self._htree.body_main
        self.append_alert_dialogs(_main)
        self.__populate_messages(record)
        if "result" in _shown:
            _main.append_child(swappDialogView(_main.identifier, record).create_result())
        self.__populate_menu(record)
        if "question" in _shown:
            _main.append_child(swappDialogView(_main.identifier, record).create_question())
        self.__populate_panels(record)
        self.__populate_action(record)
        _main.append_child(swappActionBarView(_main.identifier, record).create())
        if "pronunciations" in _shown:
            _main.append_child(self.get_table(record))
        else:
            _main.append_child(HTMLNode(_main.identifier, None, "p", value=MSG_INTRO))
        if "progress" in _shown:
            _main.append_child(self.get_progress(record))
        # The footer of the dictionary is already in the page: only its text has to be updated.
        self.get_footer(record)

    # -----------------------------------------------------------------------

    def get_table(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the table of the dictionary, alone, with the columns the record says to show.

        :param record: (swappTailorphonRecord) What is to be shown, among it the rows of the table
        :return: (HTMLNode) The table, which is not appended to the page

        """
        return swappDictionaryView(self._htree.body_main.identifier, record).create_table()

    # -----------------------------------------------------------------------

    def get_progress(self, record: swappTailorphonRecord) -> swappProgressDialog:
        """Return the dialog of the progress of a long process, alone.

        It holds what the page sends once the process has ended: the task,
        under the name of the event which asks for what the process gave.

        :param record: (swappTailorphonRecord) What is to be shown, among it the progress
        :raises: OSError: The file of the process exists, and it can't be read
        :return: (swappProgressDialog) The dialog, which is not appended to the page

        """
        _running = record.get_extras()["progress"]
        _manager = swappProcessManager(self._htree.body_main.identifier, "tailorphon_form")
        _dialog = _manager.container(record.get_process(), _running["label"])
        _place = _dialog.get_place()
        # The script of the page sends this field once the process has ended.
        _place.append_child(swappTailorphonTags.create_hidden(_place.identifier, _running["event"],
                                                              record.get_sent_task()))
        return _dialog

    # -----------------------------------------------------------------------

    def get_dialog(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the dialog the record says to show, alone.

        It is the one of the question asked before something is replaced, the
        one of the information when a file was written for the user, or the
        one of what an action found, and the page stays the same.

        :param record: (swappTailorphonRecord) What is to be shown, among it a question, a written file or a result
        :return: (HTMLNode) The dialog, which is not appended to the page

        """
        _dialogs = swappDialogView(self._htree.body_main.identifier, record)
        if "question" in record.get_extras():
            return _dialogs.create_question()
        if "written" in record.get_extras():
            return self.__create_information(record)
        return _dialogs.create_result()

    # -----------------------------------------------------------------------

    def get_form(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the form the user asked for, alone.

        It is the one to open a dictionary, the one to create a dictionary, the
        section of the criteria, or the one of another action on the
        dictionary, and the page stays the same.

        :param record: (swappTailorphonRecord) What is to be shown, among it the form
        :return: (HTMLNode) The form, which is not appended to the page

        """
        _parent = self._htree.body_main.identifier
        _form = record.get_extras()["form"]
        if _form == "open":
            return swappLoadingView(_parent, record).create_open()
        if _form == "create":
            return swappLoadingView(_parent, record).create_creation()
        if _form == "extract":
            return swappCriteriaView(_parent, record).create()
        return swappFormView(_parent, record).create()

    # -----------------------------------------------------------------------

    def get_rows(self, record: swappTailorphonRecord) -> str:
        """Return the rows of the token which changed, alone.

        :param record: (swappTailorphonRecord) What is to be shown, among it the rows
        :return: (str) The rows in HTML, empty if the token was removed

        """
        return swappDictionaryView(self._htree.body_main.identifier, record).write_rows()

    # -----------------------------------------------------------------------

    def get_footer(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the footer of the dictionary, alone, with the state the record says to show, if any.

        :param record: (swappTailorphonRecord) What is to be shown
        :return: (HTMLNode) The footer

        """
        _dictionary = swappDictionaryView(self._htree.body_footer.identifier, record)
        self.__footer.set_value(_dictionary.write_state())
        return self.__footer

    # -----------------------------------------------------------------------

    def get_error(self, record: swappTailorphonRecord) -> str:
        """Return why the action is refused or failed, or what its process said when it failed.

        :param record: (swappTailorphonRecord) What is to be shown
        :return: (str) Empty if nothing is refused and nothing failed

        """
        _shown = record.get_extras()
        if "error" in _shown:
            return swappMessageView().write_error(_shown["error"])
        # The process wrote its reason in words when it failed, with write_error().
        return _shown.get("failure", "")

    # -----------------------------------------------------------------------

    def write_error(self, error: swappRefusal) -> str:
        """Return why a long process failed.

        :param error: (swappRefusal) The reason, with the values it bears on
        :return: (str)

        """
        return swappMessageView().write_error(error)

    # -----------------------------------------------------------------------

    def get_header(self, record: swappTailorphonRecord) -> str:
        """Return what the page says while the process of the action goes.

        :param record: (swappTailorphonRecord) What is to be shown, among it the process
        :return: (str)

        """
        _doing = record.get_extras()["process"]["doing"]
        return swappMessageView().write_progress(_doing["name"], _doing.get("filename", ""))

    # -----------------------------------------------------------------------

    def get_label(self, record: swappTailorphonRecord) -> str:
        """Return what the percent of the process of the action measures.

        :param record: (swappTailorphonRecord) What is to be shown, among it the process
        :return: (str) The summary of a search, or what the process does

        """
        _doing = record.get_extras()["process"]["doing"]
        # It is not a search: there is no summary.
        if "given" not in _doing:
            return self.get_header(record)
        _view = swappResultView(_doing["name"], _doing["given"])
        if _doing["name"] == "save_result":
            return _view.get_saving()
        return _view.get_text()

    # -----------------------------------------------------------------------

    def get_columns(self, task: str) -> tuple:
        """Return the names of the columns of the table of a result.

        :param task: (str) The task of the search
        :return: (tuple of str)

        """
        return swappResultView(task, dict()).get_columns()

    # -----------------------------------------------------------------------

    def get_result_table(self, record: swappTailorphonRecord) -> list:
        """Return the table of the result to save, as the dialog shows it.

        :param record: (swappTailorphonRecord) What is to be shown, among it the result to save
        :return: (list of tuple) The names of the columns, then the rows

        """
        _saving = record.get_extras()["saving"]
        _view = swappResultView(_saving["task"], _saving["given"], _saving["rows"])
        return [_view.get_columns()] + _view.get_rows()

    # -----------------------------------------------------------------------

    def get_info(self, record: swappTailorphonRecord) -> str:
        """Return what the user has to know of an action which is done.

        :param record: (swappTailorphonRecord) What is to be shown
        :return: (str) Empty if there is nothing to say

        """
        return swappMessageView().write_ignored(record.get_extras().get("ignored", list()))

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
        for _name, _text in (("error_dialog", self.get_error(record)), ("info_dialog", self.get_info(record))):
            if len(_text) > 0:
                _dialog = self._htree.body_main.get_child(_name)
                _dialog.append_child(HTMLNode(_dialog.identifier, None, "p", value=html.escape(_text)))
        if "written" in record.get_extras():
            _dialog = self._htree.body_main.get_child("info_dialog")
            _dialog.append_child(swappDialogView(_dialog.identifier, record).create_written())

    # -----------------------------------------------------------------------

    def __populate_menu(self, record: swappTailorphonRecord) -> None:
        """Append the menu, with what the page transmits, and why no dictionary can be opened, if so.

        :param record: (swappTailorphonRecord) What is to be shown

        """
        _shown = record.get_extras()
        _main = self._htree.body_main
        _main.append_child(swappMenuView(_main.identifier, record).create())
        if "open" not in _shown["relevant"]:
            _main.append_child(HTMLNode(_main.identifier, None, "p", value=MSG_NO_DICTIONARY,
                                        attributes={"id": "tailorphon_open_state"}))

    # -----------------------------------------------------------------------

    def __populate_panels(self, record: swappTailorphonRecord) -> None:
        """Append the section of the files, and the actions to import a dictionary, to open one and to create one.

        :param record: (swappTailorphonRecord) What is to be shown

        """
        _shown = record.get_extras()
        _main = self._htree.body_main
        self.__files = TagNode(_main.identifier, "tailorphon_files_panel", "section",
                               attributes={"id": "tailorphon_files_panel"})
        # The section of the files is only useful if the user can't choose a file in a window.
        if _shown["asked"] != "import" or _shown["resources"]["file_chooser"] is True:
            self.__files.add_attribute("hidden", None)
        _main.append_child(self.__files)
        _loading = swappLoadingView(_main.identifier, record)
        _main.append_child(_loading.create_import())
        _main.append_child(_loading.create_open())
        _main.append_child(_loading.create_creation())

    # -----------------------------------------------------------------------

    def __populate_action(self, record: swappTailorphonRecord) -> None:
        """Append the section of the criteria, and the form of the action asked for, if it has one.

        :param record: (swappTailorphonRecord) What is to be shown

        """
        _main = self._htree.body_main
        _form = record.get_extras().get("form", "")
        # The section of the criteria has to be in the page only once: if it is the current form, it is
        # appended below.
        if _form != "extract":
            _main.append_child(swappCriteriaView(_main.identifier, record).create())
        if len(_form) > 0:
            _main.append_child(self.get_form(record))

    # -----------------------------------------------------------------------

    def __create_information(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the dialog of the information of the page, which says that a file was written.

        :param record: (swappTailorphonRecord) What is to be shown
        :return: (HTMLNode) The dialog, which is not appended to the page

        """
        # The dialog is created by the base view, which appends it to a node: a temporary one is given.
        _dialogs = TagNode(self._htree.body_main.identifier, None, "div")
        self.append_alert_dialogs(_dialogs)
        _dialog = _dialogs.get_child("info_dialog")
        _dialog.append_child(swappDialogView(_dialog.identifier, record).create_written())

        return _dialog
