"""
:filename: sppas.ui.swapp.app_convert.convert_maker.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The response recipe of the Convert application.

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

from sppas.core.config import sg
from sppas.ui import _

from ..swapp_base.swapp_response import swappBaseResponse
from ..nodes.feedback.hstatus_node import swappHTMLTreeError410
from ..swapp_base.swapp_help import BACK_TASK

from .convert_model import swappConvertModel
from .convert_view import swappConvertView
from .convert_controller import swappConvertController
from .nodes.convert_options import ID_FORM

# ---------------------------------------------------------------------------

MSG_TITLE = f"SPPAS {sg.__release__} " + _("Convert")

# The names of what is answered to a request asking for data, and not for a page.
DATA_CONVERT = "convert"
DATA_DESTINATION = "destination"
DATA_CONTAINER = "container"
DATA_PROGRESS = "progress"
DATA_INFO = "info"

# ---------------------------------------------------------------------------


class swappConvertResponseRecipe(swappBaseResponse):
    """The convert.html HTTPD response bakery.

    It holds the manager of the provision of files, which that service
    requires an app to hold between two requests. It answers the tasks of
    Convert first, and offers what it does not recognize to the manager. The
    operations on files are handed to the model, which gives them to the
    only class of Convert calling that service on files.

    """

    def __init__(self, name: str = "Convert",
                 tree: HTMLTree | None = None,
                 title: str = MSG_TITLE):
        """Create the ResponseRecipe for the Convert application.

        :param name: (str) Name of the body main content
        :param tree: (HTMLTree) The tree of the page, None for a new one
        :param title: (str) Title of the page

        """
        self.__manager = None
        self.__view = None
        self.__controller = None
        self.__refused = False
        super(swappConvertResponseRecipe, self).__init__(name, tree, title)

    # -----------------------------------------------------------------------

    @classmethod
    def help_document(cls) -> str:
        """Override. Return the path of the document of this app, relative to swapp."""
        return "app_convert/app_convert.htm"

    # -----------------------------------------------------------------------

    @classmethod
    def form_id(cls) -> str:
        """Override. Return the identifier of the form carrying the record of the app."""
        return ID_FORM

    # -----------------------------------------------------------------------

    @classmethod
    def page(cls) -> str:
        """Override. Return the HTML page name."""
        return "convert.html"

    # -----------------------------------------------------------------------

    def create(self) -> None:
        """Override. Create the fixed page content in HTML.

        The fixed content corresponds to the nodes that can't be invalidated
        by _bake(): head, body_header, body_nav, body_footer, body_script.

        """
        super().create()
        self.__view = swappConvertView(self._htree, swappConvertResponseRecipe.form_id())

        self.__manager = self._files_manager(self._htree.body_main.identifier)
        self.__controller = swappConvertController(swappConvertModel(self.__manager), self.__view)

    # -----------------------------------------------------------------------
    # Callbacks
    # -----------------------------------------------------------------------

    def _process_events(self, events: dict, **kwargs) -> bool:
        """Override. Process the given events coming from the POST of any form.

        The tasks of Convert are answered first; the other events are offered
        to the provision of files.

        :param events: (dict) key=event_name, value=event_value
        :return: (bool) True if the whole page must be re-created.

        """
        logging.debug(f" >>>>> Page Application Convert -- Process events: {events} <<<<<< ")
        self._data = dict()
        self._status.code = 200
        self.__refused = False

        # The page transmits the record of the provision of files at every
        # request: the copy the conversion works on is rebuilt from it,
        # before anything of Convert is answered.
        _consumed = self.__manager.consumes(events)

        # The record is rebuilt at every request from what was transmitted,
        # and the controller does the task it carries.
        self.__controller.handle(events)

        # Received events from an HTTP Post.
        if "event_bake" in events:
            e = events["event_bake"]

            # --- Action event to convert the files ---
            if e == "convert":
                # A conversion which did not start changed nothing of the
                # files: the page keeps the container it shows.
                self.__refused = self.__controller.is_converting() is False

            # --- Action events to start over ---
            elif e == "reset" or e == "restart":
                self.__manager.start_over()

            # --- Unknown event_bake ---
            # The progress event to complete, and the way back from the help,
            # ask nothing more than what the controller did.
            elif e != "complete" and e != BACK_TASK:
                logging.error(f"Unknown event_bake={e}")
                self._status.code = 205  # Reset Content

        # Received events from a request manager: Convert has none of its
        # own, the progress of a conversion being answered by the base
        # recipe, as the one of any process.
        elif "event_name" in events:
            logging.error(f"Unknown event_name={events['event_name']}")
            self._status.code = 205  # Reset Content
            return False

        # Received events of the provision of files.
        elif _consumed is False and len(events) > 0:
            logging.error(f"Unknown events={events}")
            self._status.code = 205  # Reset Content

        elif self.__manager.is_ready() is True:
            self.__controller.say_what_is_missing()

        return True

    # -----------------------------------------------------------------------

    def _bake(self) -> None:
        """Override. Create the dynamic page content in HTML.

        The section of the destination format is appended first, then the
        container of the provision of files, then the section of the
        conversion. The three are answered alone as well, to whoever asks
        for data rather than for a page. The container is not answered when
        a conversion was asked for and did not start: what the person
        selected and did not send yet is in the page only.

        """
        self.comment("Body content")
        self.__view.update_accessibility()

        if self._status.code == 410:
            self._htree = swappHTMLTreeError410()
            return

        self._htree.body_main.clear_children()
        self.__view.populate_introduction()
        self.__controller.populate_view()
        self.__view.populate_files_title()
        self.__manager.populate_view()
        _container = self.__manager.container()
        self._htree.body_main.append_child(_container)
        self.__view.populate_conversion()
        self.__view.populate_progress()

        if self.__refused is False:
            self._data[DATA_CONTAINER] = _container.serialize()
        self._data[DATA_DESTINATION] = self.__view.destination.serialize()
        self._data[DATA_CONVERT] = self.__view.section.serialize()
        if self.__view.progress is not None:
            self._data[DATA_PROGRESS] = self.__view.progress.serialize()
        if len(self.__view.info) > 0:
            self._data[DATA_INFO] = self.__view.info
