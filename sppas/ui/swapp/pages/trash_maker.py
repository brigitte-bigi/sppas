"""
:filename: sppas.ui.swapp.pages.trash_maker.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The web page "Trash" of SPPAS.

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
import logging

from whakerpy.htmlmaker import HTMLTree

from sppas.core.config import paths
from sppas.core.config import sg
from sppas.core.coreutils import sppasTrash
from sppas.ui import _

from ..swapp_core.swappsg import swapp_settings
from ..services.process import swappProcess
from ..services.process import swappProcessManager
from ..services.process import swappProcessProgress
from ..services.process import PROCESS_FIELD
from ..swapp_base.swapp_response import swappBaseResponse

from .trash_view import swappTrashView
from .trash_view import TASK_EMPTY
from .trash_view import TASK_EMPTIED
from .trash_view import MSG_EMPTYING

# ---------------------------------------------------------------------------


MSG_TITLE = f"SPPAS {sg.__release__} Trash"
MSG_TRASH = _("Trash")
MSG_FAILED = _("The trash could not be emptied.")
MSG_NOT_DELETED = _("Not deleted: {:d}. What remains in the trash is in the table.")

# ---------------------------------------------------------------------------


class swappTrashResponseRecipe(swappBaseResponse):
    """The trash.html HTTPD response bakery.

    Displays what the trash of SPPAS contains, and empties it. Emptying is a
    long process of swapp: the page shows its progress.
    Served by a web service, the page only says it is not available.

    """

    def __init__(self, name: str = "Trash",
                 tree: HTMLTree | None = None,
                 title: str = MSG_TITLE):
        """Create the ResponseRecipe for the "Trash" page.

        """
        self.__view = None
        # The process which is emptying the trash, displayed in the next bake.
        self.__process_name = ""
        # What went wrong when the trash was emptied, displayed in the next bake.
        self.__error = ""

        super(swappTrashResponseRecipe, self).__init__(name, tree, title)

    # -----------------------------------------------------------------------
    # OVERRIDE METHODS FROM Whakerpy -- Create the UI
    # -----------------------------------------------------------------------

    @classmethod
    def page(cls) -> str:
        """Override. Return the HTML page name."""
        return "trash.html"

    # -----------------------------------------------------------------------

    @classmethod
    def name(cls) -> str:
        """Return the short name of the page, displayed in link buttons."""
        return MSG_TRASH

    # -----------------------------------------------------------------------

    @classmethod
    def icon(cls) -> str:
        """Return the name of the image representing the page."""
        return "link_trash"

    # -----------------------------------------------------------------------

    def create(self) -> None:
        """Override. Create the fixed page content in HTML.

        The fixed content corresponds to the nodes that can't be invalidated
        by _bake(): head, body_header, body_nav, body_footer, body_script.

        """
        super().create()
        self.__view = swappTrashView(self._htree)

    # -----------------------------------------------------------------------
    # Callbacks
    # -----------------------------------------------------------------------

    def _process_events(self, events: dict, **kwargs) -> bool:
        """Override. Process the given events coming from the POST of any form.

        :param events (dict): key=event_name, value=event_value
        :return: (bool) True if the whole page must be re-created.

        """
        logging.debug(f" >>>>> Page Trash -- Process events: {events} <<<<<< ")
        self._data = dict()
        self._status.code = 200
        self.__process_name = ""
        self.__error = ""
        running = swappProcessManager.get_running_name(events)

        task = events.pop("event_bake", "")
        process_name = events.pop(PROCESS_FIELD, "")

        if swapp_settings.served_locally is False:
            # A disabled button is what a reader sees; this is what a request
            # cannot get past.
            if len(task) > 0:
                logging.warning("The trash was asked to change, and this is a web service.")
        elif len(running) > 0:
            # While the page follows a process, it is shown, and no other one is started.
            self.__process_name = running
        elif task == TASK_EMPTY:
            if sppasTrash().is_empty() is False:
                self.__process_name = swappProcess.start(swappTrashResponseRecipe.__empty_trash, ()).name
        elif task == TASK_EMPTIED:
            self.__error = swappTrashResponseRecipe.__read_error(process_name)
        elif len(task) > 0:
            logging.error(f"Unknown event_bake={task}")
            self._status.code = 205  # Reset Content

        if len(events) > 0:
            logging.error(f"Unknown events={events}")
            self._status.code = 205  # Reset Content

        return True

    # -----------------------------------------------------------------------

    def _bake(self) -> None:
        """Override. Create the dynamic page content in HTML.

        """
        self.comment("Body content")
        self.__view.update_accessibility()
        if swapp_settings.served_locally is True:
            self.__view.populate_tree_content(paths.trash, sppasTrash().get_content(),
                                              self.__process_name, self.__error)
        else:
            self.__view.populate_not_available()

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __empty_trash(progress: swappProcessProgress) -> None:
        """Empty the trash: it is what the process performs.

        The last text of the progress is what went wrong, empty if nothing
        did: the page reads it once the process has ended.

        :param progress: (swappProcessProgress) The progress of the process

        """
        progress.set_header(MSG_EMPTYING)
        error = MSG_FAILED
        try:
            remaining = sppasTrash().do_empty(progress)
            error = ""
            if len(remaining) > 0:
                error = MSG_NOT_DELETED.format(len(remaining))
        finally:
            progress.set_text(error)

    # -----------------------------------------------------------------------

    @staticmethod
    def __read_error(process_name: str) -> str:
        """Return what went wrong when the trash was emptied.

        :param process_name: (str) Name of the process which emptied it
        :return: (str) Empty if nothing went wrong

        """
        try:
            percent, header, text, finished = swappProcess(process_name).read()
        except ValueError as e:
            logging.error(str(e))
            return ""
        if finished is False:
            return ""

        return text
