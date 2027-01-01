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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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
from sppas.core.coreutils import sppasTypeError

from sppas.ui.swapp.services.process import swappProcessManager
from sppas.ui.swapp.services.process import swappProgressDialog
from sppas.ui.swapp.swapp_base.swapp_view import swappBaseView
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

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
from .models.actions import tailorphon_actions
from .models.search import swappSearch
from .records.changed_token import swappChangedToken
from .tailorphon_exc import swappRefusal
from .tailorphon_msg import MSG_INTRO
from .tailorphon_msg import MSG_NO_DICTIONARY
from .tailorphon_msg import MSG_SAVE_RESULT
from .tailorphon_msg import MSG_TITLE
from .tailorphon_record import swappTailorphonRecord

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
        - the menu;
        - the section of the files, and the forms to load a dictionary;
        - the section of the criteria;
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
        :raises: sppasTypeError: tree is not an instance of HTMLTree

        """
        if isinstance(tree, HTMLTree) is False:
            raise sppasTypeError(tree, "HTMLTree")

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

        _script = BODY_SCRIPT.format(js=swapp_settings.js, section="tailorphon_files_panel")
        self._htree.body_script.set_value(_script)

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
        hidden until the user asks for an action which is given some, and the
        actions on the dictionary, hidden while there is none. Then stands the
        text that says what Tailorphon does, or the dictionary. The progress
        of a long process is over them. What was refused or failed is said
        in the dialog of the errors. A file which was written for the user is
        said in the dialog of the information, and the result it was written
        with stays in its dialog. The container of the provision of
        files is placed by populate_files().

        :param record: (swappTailorphonRecord) What is to be shown
        :raises: sppasTypeError: The given record is not a swappTailorphonRecord

        """
        if isinstance(record, swappTailorphonRecord) is False:
            raise sppasTypeError(record, "swappTailorphonRecord")

        _shown = record.shown
        _main = self._htree.body_main
        self.append_alert_dialogs(_main)
        self.__populate_messages(record)

        if _shown.result is not None:
            _dialogs = swappDialogView(_main.identifier, record)
            _main.append_child(_dialogs.create_result())

        self.__populate_menu(record)

        self.__populate_panels(record)

        # It is hidden: the script of the page puts the criteria in it when the user asks for them.
        _criteria = swappCriteriaView(_main.identifier, record)
        _main.append_child(_criteria.create())

        _action_bar = swappActionBarView(_main.identifier, record)
        _main.append_child(_action_bar.create())

        if _shown.rows is not None:
            _main.append_child(self.get_table(record))
        else:
            _p = HTMLNode(_main.identifier, None, "p", value=MSG_INTRO)
            _main.append_child(_p)

        if _shown.progress is not None:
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
        _running = record.shown.progress
        _manager = swappProcessManager(self._htree.body_main.identifier, "tailorphon_form")
        _dialog = _manager.container(record.process, _running.get_label())
        _place = _dialog.get_place()

        # The script of the page sends this field once the process has ended.
        _event = "event_name"

        if _running.is_whole_page() is True:
            _event = "event_bake"

        _task = record.get_sent_task()
        _hidden = swappTailorphonTags.create_hidden(_place.identifier, _event, _task)
        _place.append_child(_hidden)

        return _dialog

    # -----------------------------------------------------------------------

    def get_dialog(self, record: swappTailorphonRecord) -> HTMLNode:
        """Return the dialog the record says to show, alone.

        It is the one of the question asked before something is replaced or
        before tokens are removed, the one which asks what to do with the
        pronunciations of a token to restore, the one of the information when a file was written for the user, or the
        one of what an action found, and the page stays the same.

        :param record: (swappTailorphonRecord) What is to be shown, among it a question, a written file or a result
        :return: (HTMLNode) The dialog, which is not appended to the page

        """
        _dialogs = swappDialogView(self._htree.body_main.identifier, record)

        if record.shown.question is not None:
            return _dialogs.create_question()

        if record.shown.conflict is not None:
            return _dialogs.create_conflict()

        if record.shown.written is not None:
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
        _form = record.shown.form_task
        if _form == tailorphon_actions.open.get_name():
            return swappLoadingView(_parent, record).create_open()

        if _form == tailorphon_actions.create.get_name():
            return swappLoadingView(_parent, record).create_creation()

        if swappCriteriaView.has_criteria(_form) is True:
            return swappCriteriaView(_parent, record).create()

        return swappFormView(_parent, record).create()

    # -----------------------------------------------------------------------

    def get_rows(self, record: swappTailorphonRecord, changed: swappChangedToken) -> str:
        """Return the rows of a token which changed, alone.

        :param record: (swappTailorphonRecord) What is to be shown
        :param changed: (swappChangedToken) The token, with its rows
        :return: (str) The rows in HTML, empty if the token was removed

        """
        return swappDictionaryView(self._htree.body_main.identifier, record).write_rows(changed)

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
        if record.shown.error is not None:
            return swappMessageView().write_error(record.shown.error)

        # The process wrote its reason in words when it failed, with write_error().
        return record.shown.failure

    # -----------------------------------------------------------------------

    def write_error(self, error: swappRefusal) -> str:
        """Return why a long process failed.

        :param error: (swappRefusal) The reason, with the values it bears on
        :return: (str)

        """
        return swappMessageView().write_error(error)

    # -----------------------------------------------------------------------

    def get_header(self, name: str, filename: str = "") -> str:
        """Return what the page says while a long process goes.

        :param name: (str) What the process does: the task of its action, or "load"
        :param filename: (str) The file which is loaded, or the code of the language of a dictionary with no entry
        :return: (str)

        """
        return swappMessageView().write_progress(name, filename)

    # -----------------------------------------------------------------------

    def get_label(self, name: str, search: swappSearch) -> str:
        """Return what the percent of the process of a search measures, or of the saving of its result.

        :param name: (str) The task of the action
        :param search: (swappSearch) The search, with what it was given
        :return: (str) The summary of the search, or what is saved

        """
        if name == tailorphon_actions.save_result.get_name():
            return MSG_SAVE_RESULT

        _view = swappResultView(search)

        return _view.get_text()

    # -----------------------------------------------------------------------

    def get_columns(self, task: str) -> tuple:
        """Return the names of the columns of the table of a result.

        :param task: (str) The task of the search
        :return: (tuple of str)

        """
        _view = swappResultView(swappSearch(task))

        return _view.get_columns()

    # -----------------------------------------------------------------------

    def get_result_table(self, search: swappSearch, rows: list) -> list:
        """Return the table of the result to save, as the dialog shows it.

        :param search: (swappSearch) The search, with what it was given
        :param rows: (list of tuple) What it found
        :return: (list of tuple) The names of the columns, then the rows

        """
        _view = swappResultView(search, rows)
        return [_view.get_columns()] + _view.get_rows()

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
        _error = self.get_error(record)

        if len(_error) > 0:
            _dialog = self._htree.body_main.get_child("error_dialog")
            _p = HTMLNode(_dialog.identifier, None, "p", value=html.escape(_error))
            _dialog.append_child(_p)

        if record.shown.written is not None:
            _dialog = self._htree.body_main.get_child("info_dialog")
            _written = swappDialogView(_dialog.identifier, record)
            _dialog.append_child(_written.create_written())

    # -----------------------------------------------------------------------

    def __populate_menu(self, record: swappTailorphonRecord) -> None:
        """Append the menu, with what the page transmits, and why no dictionary can be opened, if so.

        :param record: (swappTailorphonRecord) What is to be shown

        """
        _main = self._htree.body_main

        _menu = swappMenuView(_main.identifier, record)
        _main.append_child(_menu.create())

        if tailorphon_actions.open.get_name() not in record.shown.relevant:
            _state = HTMLNode(_main.identifier, None, "p", value=MSG_NO_DICTIONARY,
                              attributes={"id": "tailorphon_open_state"})
            _main.append_child(_state)

    # -----------------------------------------------------------------------

    def __populate_panels(self, record: swappTailorphonRecord) -> None:
        """Append the section of the files, and the actions to import a dictionary, to open one and to create one.

        :param record: (swappTailorphonRecord) What is to be shown

        """
        _shown = record.shown
        _main = self._htree.body_main
        self.__files = TagNode(_main.identifier, "tailorphon_files_panel", "section",
                               attributes={"id": "tailorphon_files_panel"})

        # The section of the files is only useful if the user can't choose the file in a window, or gives a
        # corpus. The script of the page shows it when the user chooses to import a corpus.
        _import = tailorphon_actions.import_dictionary.get_name()
        _is_corpus = record.import_form.source.choice.is_corpus()
        _in_window = _shown.resources.has_file_chooser() is True and _is_corpus is False
        if _shown.asked != _import or _in_window is True:
            self.__files.add_attribute("hidden", None)

        _main.append_child(self.__files)

        _loading = swappLoadingView(_main.identifier, record)
        _main.append_child(_loading.create_import())
        _main.append_child(_loading.create_open())
        _main.append_child(_loading.create_creation())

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
        _written = swappDialogView(_dialog.identifier, record)
        _dialog.append_child(_written.create_written())

        return _dialog
